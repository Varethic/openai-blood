#!/usr/bin/env python3
"""Exact literal generated multipart and SDP/optional attachment calls (offline fixtures only)."""
import argparse,ast,json,sys,hashlib
from pathlib import Path
from urllib.parse import quote
from RenderPathBehaviorFixtures import Pin,VerifiedArchive,TestFunctions,Calls,Chain,ExistingPlans
from RenderPositiveBehaviorFixtures import Q,J,R

def Media(value):
    assert isinstance(value,bytes)
    # Explicit native representation for Python raw bytes; filename/MIME are caller-visible choices.
    return 'MediaFile {filename:"upload",data:['+','.join(str(b)+'u8' for b in value)+'],contentType:"application/octet-stream"}'

def Build(sdk,source):
    sys.path.insert(0,str(sdk/'tools/Advanced'))
    from RenderOperationWires import Subset
    from RenderWireSchemas import Sample
    rows=json.loads((sdk/'docs/AdvancedOperations.json').read_text());by={r['operation']:r['binding'] for r in rows};info={r['binding']:r for r in rows}
    graph=json.loads((sdk/'docs/AdvancedOperationWires.json').read_text());contracts=graph['operations'];plans=ExistingPlans(sdk,contracts);cases={}
    for path,tree in VerifiedArchive(source):
        for key,test in TestFunctions(tree,path):
            if test.name.startswith('test_path_params_'):continue
            (call,name),=Calls(test,by);c=contracts[name]
            if c['bodyMode'] not in ('json_or_multipart','sdp_or_multipart'):continue
            args=[ast.literal_eval(a) for a in call.args];kw={k.arg:ast.literal_eval(k.value) for k in call.keywords}
            paths=c['pathFields'];pathArgs=dict(zip(paths,args));assert len(args)<=len(paths)
            for k in paths:
                if k in kw:assert k not in pathArgs;pathArgs[k]=kw.pop(k)
            assert set(pathArgs)==set(paths)
            common=['cfg',*[Q(pathArgs[k]) for k in paths]];expectedBody=None;expectedParts=[];bodyMode='Json';accept='application/json';responseType=info[name]['response'];responseMode='Json'
            if name in ('SkillsCreate','SkillsVersionsCreate'):
                files=kw.pop('files',None);default=kw.pop('default',None);assert default is None or type(default) is bool
                if files is None:filesArg='.Omitted'
                elif isinstance(files,list):filesArg='.Files {files:['+','.join(Media(v) for v in files)+']}';assert files
                else:filesArg='.File {file:'+Media(files)+'}'
                common.append(filesArg)
                actualName='SkillsVersionsCreateWithDefault' if name=='SkillsVersionsCreate' else name
                if name=='SkillsVersionsCreate':common.append('.None' if default is None else '.Some('+str(default).lower()+')')
                if files is None:expectedBody={} if default is None else {'default':default}
                else:
                    bodyMode='Multipart'
                    if default is not None:expectedParts.append({'name':'default','kind':'Text','text':str(default).lower()})
                    for v in files if isinstance(files,list) else [files]:expectedParts.append({'name':'files[]' if isinstance(files,list) else 'files','kind':'File','text':v.decode('utf-8')})
            elif name=='ContainersFilesCreate':
                file=kw.pop('file',None);fid=kw.pop('file_id',None);actualName='ContainersFilesCreateOptional'
                common+=['.None' if file is None else '.Some('+Media(file)+')','.None' if fid is None else '.Some('+Q(fid)+')']
                if file is None:expectedBody={} if fid is None else {'file_id':fid}
                else:
                    bodyMode='Multipart'
                    if fid is not None:expectedParts.append({'name':'file_id','kind':'Text','text':fid})
                    expectedParts.append({'name':'file','kind':'File','text':file.decode('utf-8')})
            elif name=='RealtimeCallsCreate':
                sdp=kw.pop('sdp');session=kw.pop('session',None);actualName=name;accept='application/sdp';responseType='std.json.Value';responseMode='Raw'
                common += [Q(sdp),'.None' if session is None else '.Some(std.json.Value.parse('+R(J(session))+')?)']
                if session is None:expectedBody=sdp;bodyMode='Sdp'
                else:bodyMode='Multipart';expectedParts=[{'name':'sdp','kind':'Sdp','text':sdp},{'name':'session','kind':'Json','text':J(session)}]
            else:raise AssertionError(name)
            assert not kw,kw
            sig=name+'_'+hashlib.sha256(J([pathArgs,expectedBody,expectedParts]).encode()).hexdigest()[:12];target='/v1'+c['path']
            for k in paths:target=target.replace('{'+k+'}',quote(pathArgs[k],safe='-._~'))
            mode='Raw' if 'with_raw_response' in Chain(call.func) else 'Open' if 'with_streaming_response' in Chain(call.func) else 'Method'
            sample={'foo':'bar'} if responseMode=='Raw' else Sample(graph['nodes'],graph['roots'][c['responseSchema']])
            value=cases.setdefault(sig,{'binding':name,'source':c['source'],'cfg':plans[name]['cfg'],'plan':'Prepare'+actualName+'('+', '.join(common)+')?','direct':actualName+'('+', '.join(common)+')?','target':target,'responseType':responseType,'responseMode':responseMode,'responseSample':sample,'expectedBody':expectedBody,'expectedParts':expectedParts,'bodyMode':bodyMode,'accept':accept,'modes':set(),'upstream':[]})
            value['modes'].add(mode);value['upstream'].append({'key':key,'mode':mode,'async':isinstance(test,ast.AsyncFunctionDef)})
    for ident,c in cases.items():c['modes']=sorted(c['modes']);c['testName']='Advanced pinned special wire '+ident
    return cases,Subset(graph,sorted({c['binding'] for c in cases.values()}))

def Render(sdk,source):
    cases,graph=Build(sdk,source);lines=['namespace openai','',f'priv fn PinnedAdvancedSpecialGraph()->str {{ {R(J(graph))} }}','']
    for ident,c in sorted(cases.items()):
        target=Q('https://example.test'+c['target']);jsonBody=R(J(c['expectedBody'])) if c['bodyMode']=='Json' else Q(c['expectedBody']) if c['bodyMode']=='Sdp' else '""';parts='['+', '.join('PinnedSpecialPart {name:'+Q(p['name'])+',kind:.'+p['kind']+',text:'+Q(p['text'])+'}' for p in c['expectedParts'])+']';modes='['+', '.join('.'+m for m in c['modes'])+']';response=R(J(c['responseSample']));kind='.'+c['responseMode'];bodyKind='.'+c['bodyMode'];accept=Q(c['accept'])
        lines += [f'priv fn RunPinnedAdvancedSpecial{ident}()->bool needs {{http.Client,http.ClientStubCtrl,std.sys.Clock}} fails {{PinnedAdvancedFixtureFailure}} {{','    try {',f'        let cfg={c["cfg"]}',f'        let call={c["plan"]}',
                  f'        assert PinnedAdvancedSpecialCheck<{c["responseType"]}>(call,PinnedAdvancedSpecialGraph(),{Q(c["binding"])},{target},{bodyKind},{jsonBody},{parts},{accept},{response},{kind},{modes})?']
        if 'Method' in c['modes']:
            lines += ['        let before=http.ClientStubCtrl.request_count()',f'        let direct={c["direct"]}']
            if c['responseMode']=='Raw':lines += [f'        assert direct.status==200 && direct.body==std.bytes.of_str({response})']
            else:lines += [f'        assert PinnedAdvancedPositiveEqual(std.json.Value.parse({response})?,std.json.Value.parse(std.json.encode(direct))?,true)']
            lines += ['        assert http.ClientStubCtrl.request_count()==before+1 && http.ClientStubCtrl.open_body_count()==0', f'        assert PinnedAdvancedSpecialRequest(http.ClientStubCtrl.requests()[before],{target},{bodyKind},{jsonBody},{parts},{accept},false)?']
        lines += ['        true','    } catch {_=>fail PinnedAdvancedFixtureFailure.Build}','}','',f'test "{c["testName"]}" {{','    provide {http.Client.Stub(http.ClientStubConfig.empty()),std.tasks.Tasks=std.tasks.PoolTasks,std.sys.Clock.Live} {',f'        assert RunPinnedAdvancedSpecial{ident}()?',f'        let results=std.tasks.for_n_bounded<Result<bool,PinnedAdvancedFixtureFailure>>(1,1,|_i:u64|->Result<bool,PinnedAdvancedFixtureFailure> {{try RunPinnedAdvancedSpecial{ident}()}})','        assert results.len()==1 && results[0] is .Ok(true) && http.ClientStubCtrl.open_body_count()==0','    }','}','']
    return cases,'\n'.join(lines).rstrip()+'\n'

def Main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sdk',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();cases,fixture=Render(a.sdk,a.source)
    for rel,text in {'tests/Advanced/PinnedAdvancedSpecialSourceTests.blood':fixture,'docs/AdvancedPinnedSpecialCases.json':json.dumps({'pin':Pin,'cases':cases},indent=2,ensure_ascii=False)+'\n'}.items():
        f=a.output/rel;f.parent.mkdir(parents=True,exist_ok=True);assert not f.exists();f.write_text(text,encoding='utf-8',newline='\n')
    print('Special groups',len(cases),'upstream declarations',sum(len(c['upstream']) for c in cases.values()))
if __name__=='__main__':Main()
