#!/usr/bin/env python3
"""Render exact pinned generated Advanced stream overload fixtures; no provider network or upstream execution."""
import argparse,ast,hashlib,json,re,sys,tarfile
from collections import Counter
from pathlib import Path
from urllib.parse import quote
from RenderPathBehaviorFixtures import Pin,ArchiveDigest,VerifiedArchive,TestFunctions,Calls,Chain,ExistingPlans
from RenderPositiveBehaviorFixtures import Q,J,R,Option,RawOption,Normalize,Flatten,SourceQueryJson,Aliases,SourceInfo

from DeprecationSource import NoticesFromArchive,NoticeAssertions

def Build(sdk,source):
    sys.path.insert(0,str(sdk/'tools/Advanced'))
    from RenderOperationWires import Subset
    rows=json.loads((sdk/'docs/AdvancedOperations.json').read_text());by={r['operation']:r['binding'] for r in rows};info={r['binding']:r for r in rows}
    graph=json.loads((sdk/'docs/AdvancedOperationWires.json').read_text());contracts=graph['operations'];nodes=graph['nodes'];roots=graph['roots']
    plans=ExistingPlans(sdk,contracts);cases={};notices=NoticesFromArchive(source,rows,contracts)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==ArchiveDigest
    with tarfile.open(source,'r:gz') as archive:aliases=Aliases(archive)
    wanted={f'openai-python-{Pin}/{v["source"]}' for v in contracts.values()}
    with tarfile.open(source,'r:gz') as archive:srcs={item.name.removeprefix(f'openai-python-{Pin}/'):archive.extractfile(item).read().decode('utf-8') for item in archive if item.isfile() and item.name in wanted}
    for path,tree in VerifiedArchive(source):
        for key,test in TestFunctions(tree,path):
            if test.name.startswith('test_path_params_'):continue
            (call,name),=Calls(test,by);c=contracts[name];r=info[name]
            args=[ast.literal_eval(a) for a in call.args];kw={k.arg:ast.literal_eval(k.value) for k in call.keywords}
            if c['responseMode']!='sse' and kw.get('stream') is not True:continue
            assert c['bodyMode'] in ('json','none') and (r['streamEvents'] or c['responseMode']=='sse'),name
            headers=SourceInfo(srcs[c['source']],c);paths=c['pathFields'];pathArgs={k:v for k,v in zip(paths,args)};assert len(args)<=len(paths)
            for k in paths:
                if k in kw:assert k not in pathArgs;pathArgs[k]=kw.pop(k)
            assert set(pathArgs)==set(paths)
            query={k:kw.pop(k) for k in c['queryFields'] if k in kw};body={k:kw.pop(k) for k in c['bodyFields'] if k in kw};assert not kw,kw
            part=['cfg',*[Q(pathArgs[k]) for k in paths]]
            if c['bodyMode']=='json':
                body=Normalize(nodes,roots[c['requestSchema']],body,aliases)
                part.append(f'std.json.decode<{r["request"]}>({R(J(body))})?')
            else:assert not body;body=None
            # Verify query signature from actual route fixture and generated model declaration, not name guess alone.
            if c['queryFields']:
                qt=name+'Query';assert any(f'pub struct {qt} ' in p.read_text() for p in (sdk/'src/Models/Advanced').glob('*.blood'))
                part.append(f'std.json.decode<{qt}>({R(J(SourceQueryJson(query)))})?.ToQuery()?')
            expected=c['path']
            for k in paths:expected=expected.replace('{'+k+'}',quote(pathArgs[k],safe='-._~'))
            pairs=Flatten('',query);target='/v1'+expected+('?'+'&'.join(quote(k,safe='-._~')+'='+quote(v,safe='-._~') for k,v in pairs) if pairs else '')
            ident=name+'_'+hashlib.sha256(J([pathArgs,body,query]).encode()).hexdigest()[:12]
            modes='Raw' if 'with_raw_response' in Chain(call.func) else 'Open' if 'with_streaming_response' in Chain(call.func) else 'Method'
            warning=any(isinstance(n,ast.Call) and ast.unparse(n.func)=='pytest.warns' for n in ast.walk(test))
            value=cases.setdefault(ident,{'binding':name,'source':c['source'],'cfg':plans[name]['cfg'],'plan':f'Prepare{name}('+', '.join(part)+')?','direct':(r['streamEvents'] or name)+'('+', '.join(part),'alreadySse':c['responseMode']=='sse','method':c['method'].title(),'target':target,'expectedBody':body,'beta':headers.get('openai-beta'),'modes':set(),'upstream':[]})
            if name in notices:value['deprecationNotice']=notices[name]
            value['modes'].add(modes);value['upstream'].append({'key':key,'mode':modes,'async':isinstance(test,ast.AsyncFunctionDef),'pythonWarnings':warning});
    for ident,c in cases.items():c['modes']=sorted(c['modes']);c['testName']='Advanced pinned stream '+ident
    return cases,Subset(graph,sorted({c['binding'] for c in cases.values()}))

def Render(sdk,source):
    cases,catalog=Build(sdk,source);graph=J(catalog)
    lines=['namespace openai','',f'priv fn PinnedAdvancedStreamGraph()->str {{ {R(graph)} }}','']
    for ident,c in sorted(cases.items()):
        method=c['method'];beta=Option(c['beta']);target=Q(c['target']);body=RawOption(c['expectedBody']);modes='['+', '.join('.'+x for x in c['modes'])+']'
        # The callback exact check is in a named helper so error/ownership semantics stay readable.
        direct=c['direct']+')?' if c['alreadySse'] else c['direct']+',PinnedAdvancedStreamEvent)?'
        lines += [f'priv fn RunPinnedAdvancedStream{ident}()->bool needs {{http.Client,http.ClientStubCtrl,std.sys.Clock}} fails {{PinnedAdvancedFixtureFailure}} {{','    try {',f'        let cfg={c["cfg"]}',f'        let call={c["plan"]}',
                  f'        assert PinnedAdvancedStreamCheck(call,PinnedAdvancedStreamGraph(),{Q(c["binding"])},.{method},{target},{body},{beta},{modes})?']
        if c.get('deprecationNotice') is not None:lines[-1:-1]=NoticeAssertions(c['deprecationNotice'],'call')
        if 'Method' in c['modes']:
            lines += ['        let before=http.ClientStubCtrl.request_count()']
            if c['alreadySse']:lines += [f'        let opened={direct}','        assert http.ClientStubCtrl.open_body_count()==1','        assert ReadAdvancedStream(move opened,PinnedAdvancedStreamEvent)? is .Done']
            else:lines += [f'        assert {direct} is .Done']
            lines += ['        assert http.ClientStubCtrl.request_count()==before+1 && http.ClientStubCtrl.open_body_count()==0',f'        assert PinnedAdvancedPositiveRequest(http.ClientStubCtrl.requests()[before],.{method},{Q("https://example.test"+c["target"])},{body},{beta},"text/event-stream",.None,false)?']
        lines += ['        true','    } catch {_=>fail PinnedAdvancedFixtureFailure.Build}','}','',f'test "{c["testName"]}" {{','    provide {http.Client.Stub(http.ClientStubConfig.empty()),std.tasks.Tasks=std.tasks.PoolTasks,std.sys.Clock.Live} {',f'        assert RunPinnedAdvancedStream{ident}()?',f'        let results=std.tasks.for_n_bounded<Result<bool,PinnedAdvancedFixtureFailure>>(1,1,|_i:u64|->Result<bool,PinnedAdvancedFixtureFailure> {{try RunPinnedAdvancedStream{ident}()}})','        assert results.len()==1 && results[0] is .Ok(true) && http.ClientStubCtrl.open_body_count()==0','    }','}','']
    return cases,'\n'.join(lines).rstrip()+'\n'

def Main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sdk',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();cases,fixture=Render(a.sdk,a.source)
    out={'tests/Advanced/PinnedAdvancedStreamSourceTests.blood':fixture,'docs/AdvancedPinnedStreamCases.json':json.dumps({'pin':Pin,'cases':cases},indent=2,ensure_ascii=False)+'\n'}
    for rel,data in out.items():
        f=a.output/rel;f.parent.mkdir(parents=True,exist_ok=True);assert not f.exists();f.write_text(data,encoding='utf-8',newline='\n')
    print(len(cases),sum(len(c['upstream']) for c in cases.values()))
if __name__=='__main__':Main()
