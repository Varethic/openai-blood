"""Generate detailed path-checked native Response/Media plans from exact source test calls and resource guards."""
from __future__ import annotations
import argparse,ast,json,hashlib,re,sys,tarfile
from pathlib import Path
from collections import defaultdict
from GenerateMediaBehaviorTests import SOURCEHASHES,PlanFor,CallKey
sys.path.insert(0,str(Path(__file__).parent/'Advanced'))
from PathDiagnosticSource import Pin,ArchiveDigest,GuardOrder,EmptyPathField,MissingMessage

def Methods(tree):
    for cls in tree.body:
        if isinstance(cls,ast.ClassDef):
            for test in cls.body:
                if isinstance(test,(ast.FunctionDef,ast.AsyncFunctionDef)) and test.name.startswith('test_path_params_'):
                    yield cls.name,test

def Calls(test):
    return [n for n in ast.walk(test) if isinstance(n,ast.Call) and ast.unparse(n.func).startswith(('client.','async_client.')) and '.mock' not in ast.unparse(n.func)]

def ResourceSource(call,files):
    chain=ast.unparse(call.func).split('.')
    name=chain[-1];group=[x for x in chain[1:-1] if x not in ('with_raw_response','with_streaming_response')]
    base='src/openai/resources/'+'/'.join(group)
    candidates=[f for f in (base+'.py',base+'/'+group[-1]+'.py') if f in files]
    assert len(candidates)==1,(chain,candidates)
    return candidates[0],name

def SplitArgs(text):
    result=[];start=0;stack=[];pairs={')':'(',']':'[','}':'{','>':'<'}
    for i,c in enumerate(text):
        if c in '([{<':stack.append(c)
        elif c in ')]}>':assert stack and stack.pop()==pairs[c],text
        elif c==',' and not stack:result.append(text[start:i].strip());start=i+1
    assert not stack,text
    if text[start:].strip():result.append(text[start:].strip())
    return result

def Signature(sdk,name):
    matches=[]
    for p in (sdk/'src/Resources').glob('*.blood'):
        for m in re.finditer(r'^pub fn '+re.escape(name)+r'\(([^\n]*)\)\s*->\s*([^\n]+?)\s*fails\s*\{\s*SdkError\s*\}\s*\{',p.read_text(),re.M):matches.append(m.groups())
    assert len(matches)==1,(name,matches)
    return matches[0]

def RenderWrapper(sdk,name,order):
    args,ret=Signature(sdk,name);parts=SplitArgs(args);params={};forward=[]
    for p in parts:
        m=re.match(r'(?:(move)\s+)?(\w+)\s*:',p);assert m,(name,p);mode,var=m.groups();params[var]=p;forward.append(('move ' if mode else '')+var)
    lines=[]
    for field in order:
        camel=field.split('_')[0]+''.join(x.title() for x in field.split('_')[1:])
        if camel in params:access=camel
        else:
            assert name=='PrepareNativeConversationRetrieveItem' and camel=='conversationId' and 'ResponseTypedItemRetrieveParams' in params['params']
            assert any(re.search(r'pub struct ResponseTypedItemRetrieveParams\s*\{[^}]*pub conversationId:\s*str',p.read_text(),re.S) for p in (sdk/'src/Models').rglob('*.blood'))
            access='params.conversationId'
        lines.append('    RequireSdkPathParameter('+json.dumps(field)+','+access+')?')
    lines.append('    try {'+name+'('+', '.join(forward)+')?} catch {error=>fail SdkPathPlanFailure.Plan {error}}')
    return 'pub fn '+name+'PathChecked('+args+') -> '+ret+' fails {SdkPathPlanFailure} {\n'+'\n'.join(lines)+'\n}'

def Main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--archive',type=Path,required=True);a.add_argument('--sdk',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args();assert hashlib.sha256(args.archive.read_bytes()).hexdigest()==ArchiveDigest
    assert not args.output.exists() or not any(args.output.iterdir())
    prefix='openai-python-'+Pin+'/'
    with tarfile.open(args.archive,'r:gz') as t:
        files={m.name.removeprefix(prefix):t.extractfile(m).read() for m in t if m.isfile() and m.name.startswith(prefix) and (m.name.startswith(prefix+'src/openai/resources/') or m.name.startswith(prefix+'tests/api_resources/')) and m.name.endswith('.py')}
    grouped=defaultdict(list);cases=[]
    resp=json.loads((args.sdk/'docs/PinnedResponseResourceCases.json').read_text());respCount=0;mediaCount=0
    for row in resp:
        if 'PathParams' not in row['test']:continue
        plans=[row['plan']]+[c['plan'] for c in row.get('pathAlternatives',[])]
        for key in row['upstream']:
            file,cls,name=key.split('::');test=next(n for c,n in Methods(ast.parse(files[file])) if c==cls and n.name==name);calls=Calls(test);assert len(calls)==len(plans)
            for call,plan in zip(calls,plans):
                field=EmptyPathField(test,call);native=re.match(r'(Prepare\w+)\(',plan)[1];src,method=ResourceSource(call,files);grouped['response',native,src,method].append(field);cases.append({'upstream':key,'test':row['test'],'field':field,'message':MissingMessage(field),'plan':native,'source':src})
        respCount+=1
    for file,digest in SOURCEHASHES.items():
        assert hashlib.sha256(files[file]).hexdigest()==digest,file
        for cls,test in Methods(ast.parse(files[file])):
            calls=Calls(test);assert len(calls)==1;call=calls[0];field=EmptyPathField(test,call);src,method=ResourceSource(call,files);kernel=Path(file).stem;_,argv,kw=CallKey(call);op=test.name.removeprefix('test_path_params_');op=re.sub(r'_overload_\d+$','',op)
            plan,*_=PlanFor(kernel,op,argv,kw);native=re.match(r'(Prepare\w+)\(',plan)[1];grouped['media',native,src,method].append(field);label='MediaPinnedGenerated'+''.join(x.capitalize() for x in (kernel.removeprefix('test_')+'_'+test.name.removeprefix('test_')).split('_'));cases.append({'upstream':file+'::'+cls+'::'+test.name,'test':label,'field':field,'message':MissingMessage(field),'plan':native,'source':src})
            if isinstance(test,ast.FunctionDef):mediaCount+=1
    assert respCount==17 and mediaCount==16,(respCount,mediaCount)
    outputs=defaultdict(dict)
    for (group,native,src,method),fields in sorted(grouped.items()):
        order=GuardOrder(files[src].decode(),method,tuple(sorted(set(fields))))
        existing=outputs[group].get(native)
        assert existing is None or existing==order,(native,existing,order)
        outputs[group][native]=order
    for group,name in [('response','ResponsePathDiagnostics.blood'),('media','MediaPathDiagnostics.blood')]:
        target=args.output/'src/Resources'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text('namespace openai\n\n'+'\n\n'.join(RenderWrapper(args.sdk,native,order) for native,order in sorted(outputs[group].items()))+'\n')
    target=args.output/'docs/SpecializedPathDiagnosticCases.json';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps({'pin':Pin,'sourceDefinitions':len({c['upstream'] for c in cases}),'individualAssertions':len(cases),'pairedResponseGroups':respCount,'pairedMediaGroups':mediaCount,'cases':cases,'order':{g:{k:list(v) for k,v in d.items()} for g,d in outputs.items()}},indent=2)+'\n')
    print('Exact source groups',respCount,mediaCount,'individual source assertions',len(cases),'detailed wrappers',sum(len(v) for v in outputs.values()))
if __name__=='__main__':Main()
