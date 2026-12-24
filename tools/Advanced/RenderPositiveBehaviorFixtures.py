#!/usr/bin/env python3
"""Generate actual native Advanced REST request/parse/owned-body fixtures from the pinned test AST.

All requests are public literal fixtures and all responses are synthetic pinned schema
samples; no upstream module execution, provider network, runtime credential or file upload.
Exclusions remain explicit and are never silently replaced by other input values.
"""
import argparse,ast,hashlib,json,re,sys,tarfile
from collections import Counter,defaultdict
from pathlib import Path
from urllib.parse import quote
from RenderPathBehaviorFixtures import Pin,ArchiveDigest,VerifiedArchive,TestFunctions,Calls,Chain,ExistingPlans

Target='tests/Advanced/PinnedPositiveBehavior'

from DeprecationSource import NoticesFromArchive,NoticeAssertions

def Q(s):return json.dumps(s,ensure_ascii=False)
def J(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def R(s):
    assert '"##' not in s
    return 'r##"'+s+'"##'
def Option(s):return '.None' if s is None else '.Some('+Q(s)+')'
def RawOption(v):return '.None' if v is None else '.Some('+R(J(v))+')'

# An independent schema walk checks whether each actual source literal can be represented
# by the current exact graph. Do not fabricate a compliant alternate request if it cannot.
def Normalize(nodes, i, value, aliases, depth=0):
    if depth>64:raise ValueError('nested input exceeds bound')
    n=nodes[i];kind=n['kind'];d=depth+1
    if kind=='ref':return Normalize(nodes,n['items'][0],value,aliases,d)
    if kind=='any':return value
    if kind=='union':
        for arm in n['items']:
            try:return Normalize(nodes,arm,value,aliases,d)
            except ValueError:continue
        raise ValueError('no source union arm')
    if kind=='object':
        if not isinstance(value,dict):raise ValueError('object expected')
        fields={f['name']:f for f in n['fields']};out={}
        for k,v in value.items():
            wire=k if k in fields else aliases.get(k)
            if wire not in fields:raise ValueError('unknown source record field:'+k)
            if wire in out:raise ValueError('duplicate mapped field:'+wire)
            out[wire]=Normalize(nodes,fields[wire]['schema'],v,aliases,d)
        if any(f['required'] and f['name'] not in out for f in n['fields']):raise ValueError('missing required source field')
        return out
    if kind=='map':
        if not isinstance(value,dict) or any(not isinstance(k,str) for k in value):raise ValueError('map expected')
        return {k:Normalize(nodes,n['items'][0],v,aliases,d) for k,v in value.items()}
    if kind=='array':
        if not isinstance(value,(tuple,list)):raise ValueError('array expected')
        return [Normalize(nodes,n['items'][0],v,aliases,d) for v in value]
    if kind=='tuple':
        if not isinstance(value,(tuple,list)) or len(value)!=len(n['items']):raise ValueError('tuple expected')
        return [Normalize(nodes,i,v,aliases,d) for i,v in zip(n['items'],value)]
    valid=(kind=='null' and value is None) or (kind=='string' and isinstance(value,str)) or (kind=='boolean' and type(value) is bool) or (kind=='number' and type(value) in (int,float)) or (kind=='integer' and type(value) is int) or (kind=='literal' and any(type(v) is type(value) and v==value for v in n['literals']))
    if not valid:raise ValueError('source scalar mismatch:'+kind)
    return value

def Flatten(key,value):
    if value is None:return []
    if isinstance(value,dict):return [item for k,v in value.items() for item in Flatten(f'{key}[{k}]' if key else k,v)]
    if isinstance(value,(list,tuple)):return [item for v in value for item in Flatten(key+'[]',v)]
    return [(key,'true' if value is True else 'false' if value is False else str(value))]

def SourceInfo(source,contract):
    tree=ast.parse(source);name=contract['operation'].rsplit('.',1)[1]
    methods=[]
    for cls in tree.body:
        if not isinstance(cls,ast.ClassDef) or not any(ast.unparse(b).endswith('SyncAPIResource') for b in cls.bases):continue
        for n in cls.body:
            if not isinstance(n,ast.FunctionDef) or n.name!=name:continue
            if any(isinstance(x,ast.Call) and ast.unparse(x.func) in ('self._get','self._post','self._put','self._delete','self._patch','self._get_api_list') for x in ast.walk(n)):methods.append(n)
    if len(methods)!=1:raise ValueError('unresolved pinned synchronous dispatch')
    m=methods[0]
    headers=defaultdict(set)
    for node in ast.walk(m):
        if isinstance(node,ast.Dict):
            for key,value in zip(node.keys,node.values):
                if isinstance(key,ast.Constant) and isinstance(key.value,str) and key.value.lower() in ('accept','openai-beta','idempotency-key') and isinstance(value,ast.Constant) and isinstance(value.value,str):headers[key.value.lower()].add(value.value)
    if any(len(v)>1 for v in headers.values()):raise ValueError('dynamic source headers')
    return {k:next(iter(v)) for k,v in headers.items()}

def Aliases(archive):
    candidates=defaultdict(set)
    for item in archive:
        if not item.isfile() or not item.name.startswith(f'openai-python-{Pin}/src/openai/types/') or not item.name.endswith('.py'):continue
        tree=ast.parse(archive.extractfile(item).read().decode('utf-8'))
        for n in ast.walk(tree):
            if not isinstance(n,ast.AnnAssign) or not isinstance(n.target,ast.Name):continue
            for x in ast.walk(n.annotation):
                if isinstance(x,ast.Call) and ast.unparse(x.func)=='PropertyInfo':
                    for key in x.keywords:
                        if key.arg=='alias' and isinstance(key.value,ast.Constant) and isinstance(key.value.value,str):candidates[n.target.id].add(key.value.value)
    return {k:next(iter(v)) for k,v in candidates.items() if len(v)==1}

def SourceQueryJson(value):
    return {k:v for k,v in value.items() if v is not None}

def Build(sdk,source):
    sys.path.insert(0,str(sdk/'tools/Advanced'))
    from RenderWireSchemas import Sample,Resolve
    from RenderOperationWires import Subset,OperationCatalogText
    rows=json.loads((sdk/'docs/AdvancedOperations.json').read_text());info={r['binding']:r for r in rows};by={r['operation']:r['binding'] for r in rows}
    catalog=json.loads((sdk/'docs/AdvancedOperationWires.json').read_text());contracts=catalog['operations'];nodes=catalog['nodes'];roots=catalog['roots']
    plans=ExistingPlans(sdk,contracts)
    srcs={p.relative_to(sdk).as_posix():p.read_text() for p in (sdk/'src/Resources/Advanced').glob('*.blood')}
    modelText='\n'.join(p.read_text() for p in (sdk/'src/Models/Advanced').glob('*.blood'))
    sourceInfo={};excluded=[];cases={};responseCache={}
    assert hashlib.sha256(source.read_bytes()).hexdigest()==ArchiveDigest
    with tarfile.open(source,'r:gz') as archive:aliases=Aliases(archive)
    wanted={f'openai-python-{Pin}/{v["source"]}' for v in contracts.values()}
    with tarfile.open(source,'r:gz') as archive:
        sourceTexts={item.name.removeprefix(f'openai-python-{Pin}/'):archive.extractfile(item).read().decode('utf-8') for item in archive if item.isfile() and item.name in wanted}
    assert len(sourceTexts)==len(wanted)
    notices=NoticesFromArchive(source,rows,contracts)
    for file,tree in VerifiedArchive(source):
        for key,test in TestFunctions(tree,file):
            if test.name.startswith('test_path_params_'):continue
            dispatch=Calls(test,by)
            assert len(dispatch)==1,key
            call,name=dispatch[0];c=contracts[name];r=info[name];asyncTest=isinstance(test,ast.AsyncFunctionDef)
            mode='Raw' if 'with_raw_response' in Chain(call.func) else 'Open' if 'with_streaming_response' in Chain(call.func) else 'Method'
            try:
                args=[ast.literal_eval(a) for a in call.args];kwargs={k.arg:ast.literal_eval(k.value) for k in call.keywords};assert None not in kwargs
                if c['bodyMode'] not in ('json','none') or c['responseMode']=='sse' or kwargs.get('stream') is True:raise ValueError('special multipart/SDP/SSE path requires separate typed lifecycle fixture')
                if name not in sourceInfo:sourceInfo[name]=SourceInfo(sourceTexts[c["source"]],c)
                headers=sourceInfo[name];paths=c['pathFields'];pathArgs={k:v for k,v in zip(paths,args)}
                if len(args)>len(paths):raise ValueError('unmapped positional argument')
                for k in paths:
                    if k in kwargs:
                        if k in pathArgs:raise ValueError('duplicate path argument')
                        pathArgs[k]=kwargs.pop(k)
                if set(pathArgs)!=set(paths) or any(not isinstance(v,str) or not v.strip() for v in pathArgs.values()):raise ValueError('unmapped nonempty path')
                body={k:kwargs.pop(k) for k in c['bodyFields'] if k in kwargs};query={k:kwargs.pop(k) for k in c['queryFields'] if k in kwargs}
                idempotency=kwargs.pop('idempotency_key',None)
                if kwargs:raise ValueError('unmapped source argument:'+','.join(kwargs))
                if c['bodyMode']=='json':body=Normalize(nodes,roots[c['requestSchema']],body,aliases)
                else:
                    assert not body;body=None
                sigs=[(f,m.group(1)) for f,s in srcs.items() if (m:=re.search(r'pub fn Prepare'+re.escape(name)+r'\(([^\n]*)\) -> AdvancedCall',s))]
                assert len(sigs)==1,(name,sigs)
                prepSource,sig=sigs[0]
                parts=['cfg',*[Q(pathArgs[k]) for k in paths]]
                if c['bodyMode']=='json':
                    if not r['request'] or f'request: {r["request"]}' not in sig:raise ValueError('nonstandard typed request signature')
                    parts.append(f'std.json.decode<{r["request"]}>({R(J(body))})?')
                if 'query: Vec<QueryParam>' in sig:
                    qt=name+'Query'
                    if f'pub struct {qt} ' not in modelText:raise ValueError('missing typed query model')
                    parts.append(f'std.json.decode<{qt}>({R(J(SourceQueryJson(query)))})?.ToQuery()?')
                elif query:raise ValueError('unmapped typed query signature')
                plan=f'Prepare{name}('+', '.join(parts)+')?'
                directCall=f'{name}('+', '.join(parts)+')?'
                if idempotency is not None:plan='('+plan+').WithHeaders([QueryParam {name:"Idempotency-Key",value:'+Q(idempotency)+'}])'
                path=c['path']
                for k in paths:path=path.replace('{'+k+'}',quote(pathArgs[k],safe='-._~'))
                pairs=Flatten('',query);target='/v1'+path+('?'+'&'.join(quote(k,safe='-._~')+'='+quote(v,safe='-._~') for k,v in pairs) if pairs else '')
                if name not in responseCache:
                    if c['responseMode']=='empty':sample=None;responseType='std.json.Value'
                    elif c['responseMode']=='raw':sample={'foo':'bar'};responseType='std.json.Value'
                    else:
                        sample=Sample(nodes,roots[c['responseSchema']]);responseType=r['response']
                        if c['responseMode']=='page':
                            responseType=(f'AdvancedPage<{r["canonicalResult"]}>' if responseType=='AdvancedPage<std.json.Value>' and r.get('canonicalResult') else responseType if responseType.startswith('AdvancedPage<') else f'AdvancedPage<{responseType}>')
                            node=Resolve(nodes,roots[c['responseSchema']]);field=next(f for f in node['fields'] if f['name']=='data');item=Resolve(nodes,field['schema']);assert item['kind']=='array'
                            sample['data']=[Sample(nodes,item['items'][0])]
                    responseCache[name]=(sample,responseType)
                sample,responseType=responseCache[name]
                combined=J([name,pathArgs,body,query,idempotency]);fingerprint=hashlib.sha256(combined.encode()).hexdigest()[:12]
                caseName=name+'_'+fingerprint
                case=cases.setdefault(caseName,{'binding':name,'source':c['source'],'preparedSource':prepSource,'cfg':plans[name]['cfg'],'plan':plan,'directCall':directCall if idempotency is None else None,'expectedBody':body,'expectedQuery':query,'expectedTarget':target,'expectedBeta':headers.get('openai-beta'),'expectedAccept':headers.get('accept','application/json'),'expectedIdempotency':idempotency,'responseMode':c['responseMode'],'responseSample':sample,'responseType':responseType,'method':c['method'],'upstream':[],'modes':set()})
                if name in notices:case['deprecationNotice']=notices[name]
                case['modes'].add(mode);case['upstream'].append({'key':key,'mode':mode,'async':asyncTest,'decorators':[ast.unparse(x) for x in test.decorator_list]})
            except (ValueError,TypeError) as e:
                excluded.append({'upstream':key,'binding':name,'reason':str(e),'source':c['source']})
    for name,case in cases.items():case['modes']=sorted(case['modes']);case['testName']='Advanced pinned positive '+name
    return cases,excluded,catalog,Subset,OperationCatalogText

def Render(sdk,source,chunk,selected=None):
    cases,excluded,catalog,Subset,CatalogText=Build(sdk,source);outputs={};names=sorted(cases);included=set();selected=selected or set(range(1,1+(len(names)+chunk-1)//chunk))
    if any(i<1 or i>(len(names)+chunk-1)//chunk for i in selected):raise ValueError("Unknown bounded fixture shard")
    for offset in range(0,len(names),chunk):
        shard=names[offset:offset+chunk];n=1+offset//chunk
        if n not in selected:continue
        included.update(shard)
        bindings=sorted({cases[k]['binding'] for k in shard});graph=Subset(catalog,bindings);text=J(graph)
        lines=['namespace openai','',f'priv fn PinnedAdvancedPositiveGraph{n}() -> str {{ {R(text)} }}','']
        for key in shard:
            c=cases[key];c['testFile']=f'{Target}{n}Tests.blood'
            method=c['method'].title();modes='['+', '.join('.'+m for m in c['modes'])+']';response=J(c['responseSample']) if c['responseSample'] is not None else ''
            kind={'json':'.Json','page':'.Json','raw':'.Raw','empty':'.Empty'}[c['responseMode']]
            lines += [f'priv fn RunPinnedAdvancedPositive{key}() -> bool needs {{http.Client,http.ClientStubCtrl,std.sys.Clock}} fails {{PinnedAdvancedFixtureFailure}} {{',
                      '    try {',f'        let cfg={c["cfg"]}',f'        let call={c["plan"]}',f'        let graph=PinnedAdvancedPositiveGraph{n}()',
                      f'        assert PinnedAdvancedPositiveCheck<{c["responseType"]}>(call,graph,{Q(c["binding"])},.{method},{Q(c["expectedTarget"])},{RawOption(c["expectedBody"])},{Option(c["expectedBeta"])},{Q(c["expectedAccept"])},{Option(c["expectedIdempotency"])},{R(response)},{kind},{modes})?']
            # Explicit notice assertion is executed in both the direct and native task lanes.
            # Insert after typed plan creation, before actual dispatch checks.
            if c.get('deprecationNotice') is not None:lines[-1:-1]=NoticeAssertions(c['deprecationNotice'],'call')
            if 'Method' in c['modes'] and c['directCall']:
                lines += ['        let before=http.ClientStubCtrl.request_count()']
                if c['responseMode']=='empty':lines += [f'        {c["directCall"]}']
                elif c['responseMode']=='raw':lines += [f'        let direct={c["directCall"]}',f'        assert direct.status==200 && direct.body==std.bytes.of_str({R(response)})']
                else:lines += [f'        let direct={c["directCall"]}',f'        assert PinnedAdvancedPositiveEqual(std.json.Value.parse({R(response)})?,std.json.Value.parse(std.json.encode(direct))?,true)']
                lines += ['        assert http.ClientStubCtrl.request_count()==before+1 && http.ClientStubCtrl.open_body_count()==0',
                          f'        assert PinnedAdvancedPositiveRequest(http.ClientStubCtrl.requests()[before],.{method},{Q("https://example.test"+c["expectedTarget"])},{RawOption(c["expectedBody"])},{Option(c["expectedBeta"])},{Q(c["expectedAccept"])},.None,false)?']
            lines += ['        true','    } catch {_=>fail PinnedAdvancedFixtureFailure.Build}','}', '',f'test "{c["testName"]}" {{',
                      '    provide {http.Client.Stub(http.ClientStubConfig.empty()),std.tasks.Tasks=std.tasks.PoolTasks,std.sys.Clock.Live} {',
                      f'        assert RunPinnedAdvancedPositive{key}()?',f'        let results=std.tasks.for_n_bounded<Result<bool,PinnedAdvancedFixtureFailure>>(1,1,|_i:u64|->Result<bool,PinnedAdvancedFixtureFailure> {{try RunPinnedAdvancedPositive{key}()}})',
                      '        assert results.len()==1 && results[0] is .Ok(true) && http.ClientStubCtrl.open_body_count()==0','    }','}','']
        outputs[f'{Target}{n}Tests.blood']='\n'.join(lines).rstrip()+'\n'
    totalSourceTests=sum(len(c['upstream']) for c in cases.values())
    emitted={k:cases[k] for k in names if k in included}
    outputs['docs/AdvancedPositiveBehaviorCases.json']=json.dumps({'pin':Pin,'selectedShards':sorted(selected),'chunkSize':chunk,'caseCount':len(emitted),'sourceTestCount':sum(len(c['upstream']) for c in emitted.values()),'allRenderableCaseCount':len(cases),'allRenderableSourceTestCount':totalSourceTests,'notRenderedCaseCount':len(cases)-len(emitted),'excluded':excluded,'cases':emitted},indent=2,ensure_ascii=False)+'\n'
    return outputs,emitted,excluded

def Main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--sdk',type=Path,required=True);p.add_argument('--chunk',type=int,default=12);p.add_argument('--shard',type=int,action='append',help='Only emit selected bounded source shards; others remain unverified')
    g=p.add_mutually_exclusive_group(required=True);g.add_argument('--output',type=Path);g.add_argument('--check',action='store_true');a=p.parse_args();outputs,cases,excluded=Render(a.sdk,a.source,a.chunk,set(a.shard) if a.shard else None)
    if a.check:
        for rel,data in outputs.items():assert (a.sdk/rel).read_text()==data,rel
    else:
        for rel,data in outputs.items():
            f=a.output/rel;f.parent.mkdir(parents=True,exist_ok=True)
            if f.exists():raise ValueError('Refusing overwrite '+str(f))
            f.write_text(data,encoding='utf-8',newline='\n')
    print('Distinct pinned positive cases:',len(cases),'upstream declarations:',sum(len(c['upstream']) for c in cases.values()),'exclusions:',len(excluded),Counter(e['reason'] for e in excluded))
if __name__=='__main__':Main()
