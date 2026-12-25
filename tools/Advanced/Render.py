import ast, collections, functools, hashlib, json, pathlib, re, sys, html, keyword
from DeprecationSource import RuntimeNotice
from PathDiagnosticSource import GuardOrder
from dataclasses import dataclass
from typing import Optional
# Internal renderer, invoked by Regenerate.py; reads upstream AST without importing it.
root=pathlib.Path(sys.argv[1]).resolve()
work=pathlib.Path(sys.argv[2]).resolve()
def pas(s):
    return ''.join(w[:1].upper()+w[1:] for w in s.replace('.','_').split('_') if w)
def camel(s):
    n=pas(s); n=n[:1].lower()+n[1:]
    # Core naming follows local PascalCase and explicit wire aliases.
    return n+'Value' if n in set('type object body method config headers query match self super static move mut view fail pub priv in as if else is for from return ref let str loop continue default package impl union enum struct namespace linear layer provide needs fails true false to with val fn test region fields result await async yield entry'.split()) else n
def quote(s): return json.dumps(s,ensure_ascii=True)
def wr(p,s):
    path=work/p; path.parent.mkdir(exist_ok=True,parents=True); path.write_text(s.rstrip()+'\n')
@functools.lru_cache(None)
def module(p):return ast.parse((root/p).read_text())
def classname(p):return pas(pathlib.Path(p).stem)
def basegroup(g):
    if g.startswith('beta.agents'):
        return {'environments':'AgentEnvironments','sessions':'AgentSessions','vaults':'AgentVaults','automations':'AgentAutomations','history_stores':'AgentHistory','memory_stores':'AgentMemory'}.get(g.split('.')[2] if len(g.split('.'))>2 else '', 'Agents')
    if g.startswith('admin.organization.'):
        sec=g.split('.')[2]
        if sec=='projects' and len(g.split('.'))>3: return 'Project'+pas(g.split('.')[3])
        return 'Organization'+pas(sec)
    return {'webhooks':'Webhooks','live':'Live','realtime':'Realtime','decisions':'Decisions','skills':'Skills','containers':'Containers','safety':'Safety','completions':'LegacyCompletions','beta':'Beta'+pas(g.split('.')[1])}.get(g.split('.')[0],'Administrative') if '.' in g else pas(g)
def stdn(n):
    return ast.unparse(n) if n else ''
def args_of(n): return list(n.slice.elts) if isinstance(n.slice,ast.Tuple) else [n.slice]
def is_none(n): return isinstance(n, ast.Constant) and n.value is None or (isinstance(n,ast.Name) and n.id in ['None','NoneType'])
def narrow(n):
    if isinstance(n,ast.BinOp) and isinstance(n.op,ast.BitOr):
        return narrow(n.left)+narrow(n.right)
    if isinstance(n,ast.Subscript) and stdn(n.value).rsplit('.',1)[-1]=='Union':
        return [i for arg in args_of(n) for i in narrow(arg)]
    return [n]
def simplify(n,nullable=False):
    if not n: return 'std.json.Value'
    if isinstance(n,ast.Subscript):
        bs=stdn(n.value).split('.')[-1]; ss=args_of(n)
        if bs in ['Required','NotRequired','Annotated','Optional']: return simplify(ss[0])
        if bs=='Literal':
            if all(isinstance(v,ast.Constant) and isinstance(v.value,str) for v in ss):return 'str'
            if all(isinstance(v,ast.Constant) and type(v.value)==int for v in ss):return 'i64'
            if all(isinstance(v,ast.Constant) and type(v.value)==bool for v in ss):return 'bool'
            return 'std.json.Value'
        if bs in ['List','list','Iterable','Sequence','SequenceNotStr','Collection','Tuple','Set']:
            return 'Vec<'+simplify(ss[0])+'>'
        if bs in ['Dict','dict','Mapping'] and len(ss)==2 and stdn(ss[0])=='str':
            return 'Map<str, '+simplify(ss[1])+'>'
    if isinstance(n,ast.BinOp) or (isinstance(n,ast.Subscript) and stdn(n.value).rsplit('.',1)[-1]=='Union'):
        alts=[v for v in narrow(n) if not is_none(v) and stdn(v) not in ['Omit','NotGiven']]
        if not alts:return 'std.json.Value'
        options=set(simplify(x) for x in alts)
        return next(iter(options)) if len(options)==1 else 'std.json.Value'
    if isinstance(n,ast.Name):return {'str':'str','int':'i64','float':'f64','bool':'bool','ChatModel':'str','Model':'str','ResponsesModel':'str','AllModels':'str','Metadata':'Map<str, str>'}.get(n.id,'std.json.Value')
    return 'std.json.Value'
def nullable(n):
    return any((isinstance(i,ast.Subscript) and stdn(i.value) in ['Optional','typing.Optional']) or is_none(i) for i in narrow(n))
def fixture(t):
    if t=='str': return ('"fixture"','fixture')
    if t=='i64': return ('2',2)
    if t=='f64': return ('2.5',2.5)
    if t=='bool': return ('true',True)
    if t.startswith('Vec<'): return ('[]',[])
    if t.startswith('Map<'): return ('Map.new()',{})
    return ('std.json.Value.Null',None)
@dataclass
class Field:
    key:str; name:str; t:str; optional:bool; nullable:bool=False; default:Optional[str]=None
    def decl(self):
        attrs=[]
        if self.key!=self.name:attrs.append('rename: '+quote(self.key))
        if self.optional:attrs.append('omit_empty')
        line=('    @std.Json('+', '.join(attrs)+')\n') if attrs else ''
        return line+'    pub '+self.name+': '+('Option<'+self.t+'> = .None' if self.optional or self.nullable else self.t + (' = '+self.default if self.default is not None else ''))
def getclass(p,name):
    return next((v for v in module(p).body if isinstance(v,ast.ClassDef) and v.name==name),None)
def getfields(p,cls):
    out=[]
    for v in cls.body:
        if not isinstance(v,ast.AnnAssign) or not isinstance(v.target,ast.Name):continue
        k=v.target.id
        if k.startswith('_') or k=='model_config':continue
        nk=k
        for node in ast.walk(v.annotation):
            if isinstance(node,ast.keyword) and node.arg=='alias' and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str): nk=node.value.value
        if v.value and isinstance(v.value,ast.Call):
            for kw in v.value.keywords:
                if kw.arg=='alias' and isinstance(kw.value,ast.Constant):nk=kw.value.value
        opt=v.value is not None or nullable(v.annotation)
        out.append(Field(nk,camel(k),simplify(v.annotation),opt))
    return out
def struct(name,fields):
    copy = ', Copy' if fields and all(f.t in {'i64','u64','f64','bool'} for f in fields) else ''
    return '@derive(std.Json'+copy+')\npub struct '+name+' {\n'+'\n'.join(f.decl() for f in fields)+'\n}'
def origin(g,op):
    s=g.split('.')
    if s[:2]==['admin','organization']:s=['org']+s[2:]
    return pas('.'.join(s))+pas(op)
rx=re.compile(r'<code title="([^"]+)">client\.([\w.]+)\.<a href="([^"]+)">([^<]+)</a>(.*?) -> (.*?)</code>')
groups='admin beta containers skills webhooks realtime live safety decisions completions'.split()
wrappers=collections.defaultdict(list); schemas=collections.defaultdict(list); tests=collections.defaultdict(list); rows=[]; notes=[]
ops=[]
for f in [root/'api.md', *sorted((root/'src/openai/resources').rglob('api.md'))]:
    for m in rx.finditer(f.read_text()):
        route,g,src,op,params,resp=m.groups()
        if g.split('.')[0] in groups and not g.startswith('beta.responses'):ops.append([route,g,src,op,params,resp])
# These deprecated REST methods are exported by the pinned source but absent from its generated API index.
for typ,stem,uri in [('sessions','session','sessions'),('transcription_sessions','transcription_session','transcription_sessions')]:
    lname=pas(stem)+'CreateResponse'
    ops.append(['post /realtime/'+uri,'beta.realtime.'+typ,'./src/openai/resources/beta/realtime/'+typ+'.py','create','',f'<a href="./src/openai/types/beta/realtime/{stem}_create_response.py">{lname}</a>'])
from NestedModels import Nested
nested=Nested(root,work,Field,pas,camel,quote,fixture)
primitive_fixture=fixture
def fixture(t):
    return nested.fixture(t)
source_classes=[]
notice_rows=[]
path_checked=[]
for spec,g,src,op,params,resp in ops:
    verb,path=spec.split(' ',1); src=src.removeprefix('./'); bg=basegroup(g)
    fn=origin(g,op); fields=[]; bodyfields=[]; qkeys=[]; pkeys=re.findall(r'\{(\w+)\}',path)
    original=[v for c in module(src).body if isinstance(c,ast.ClassDef) and 'SyncAPIResource' in [stdn(b) for b in c.bases] for v in c.body if isinstance(v,ast.FunctionDef) and v.name==op][-1]
    notice=RuntimeNotice((root/src).read_text(),op)
    if notice is not None:notice_rows.append((fn,"client."+g+"."+op,notice))
    text=ast.unparse(original)
    a=original.args; allargs={v.arg:v for v in a.args+a.kwonlyargs}
    optional={v.arg:bool(d) for v,d in zip(a.kwonlyargs,a.kw_defaults)}
    def callarg(k):
        return next((kw.value for kw in ast.walk(original) if isinstance(kw,ast.keyword) and kw.arg==k),None)
    def dictkeys(v):
        if not v: return []
        if isinstance(v,ast.Call) and v.args: v=v.args[0]
        if not isinstance(v,ast.Dict):return []
        return [(k.value,v.id) for k,v in zip(v.keys,v.values) if isinstance(k,ast.Constant) and isinstance(k.value,str) and isinstance(v,ast.Name)]
    bodyval=callarg('body'); queryval=callarg('query')
    bodyfields=dictkeys(bodyval); qkeys=dictkeys(queryval)
    if g=='beta.agents.sessions' and op=='create':
        # The Python convenience layer normalizes an extra runtime-context object before posting.
        helper=next(x for x in ast.walk(original) if isinstance(x,ast.Call) and stdn(x.func)=='prepare_session_create')
        bodyfields=dictkeys(helper.args[1])
    bodyfields=[(k,v) for k,v in bodyfields if v in allargs]
    def fields_for(source):
        result=[]
        for k,v in source:
            anno=allargs[v].annotation
            t="bool" if v=="stream" else nested.type(src,anno)
            if optional.get(v,False) and nullable(anno): t='Option<'+t+'>'
            result.append(Field(k,camel(v),t,optional.get(v,False),nullable(anno) and not optional.get(v,False)))
        return result
    headers={}
    for obj in ast.walk(original):
        if not isinstance(obj,ast.Dict):continue
        for key,val in zip(obj.keys,obj.values):
            if isinstance(key,ast.Constant) and key.value in ('OpenAI-Beta','Accept') and isinstance(val,ast.Constant) and isinstance(val.value,str):headers[key.value]=val.value
    pathstr=path; before=[]; admin="'admin_api_key_auth': True" in text; args=['config: '+('AdminConfig' if admin else 'SdkConfig')]; callargs=['config']; testargs=['cfg']; docargs=[]
    for key in pkeys:
        arg=camel(key); args.append(arg+': str'); testargs.append('"x"'); before.append('    let '+arg+'Path = EncodePathSegment('+arg+')?'); pathstr=pathstr.replace('{'+key+'}','${'+arg+'Path}')
    testpath=re.sub(r'\{\w+\}','x',path)
    singular=''; testreq=None
    multipart='multipart/form-data' in text
    streaming='text/event-stream' in headers.get('Accept','')
    binary='HttpxBinaryResponseContent' in resp
    nodata=resp=='None'
    supportsStream=any(v=='stream' for k,v in bodyfields)
    # Preserve explicit false and pinned nullable stream values. Native streaming wrappers own SSE handles.
    body=fields_for(bodyfields)
    reqtype=fn+'Request'
    if multipart:
        if g=='containers.files':
            args.append('source: ContainerFileSource'); testargs.append('ContainerFileSource.Existing { id: "file123" }')
            bb='    let wireBody: http.ClientBody = .Empty\n    let mediaType: Option<str> = .None\n    match source {\n        .Existing { id } => {\n            if id.is_empty() { fail .InvalidRequest }\n            wireBody = .Json { data: std.json.encode(ContainerFileReference { fileId: id.clone() }) }\n        }\n        .Upload { file } => {\n            let form = EncodeMediaMultipart([MediaPart.File { name: "file", file: file.clone() }])?\n            wireBody = .Bytes { data: form.data }\n            mediaType = .Some(form.contentType)\n        }\n    }'
        elif g.startswith('skills'):
            args.append('files: SkillUpload'); testargs.append('SkillUpload.Files { files: [MediaFile { filename: "fixture.txt", data: [65] }] }')
            bb='    let encoded = EncodeSkillUpload(files)?\n    let wireBody = encoded.wireBody\n    let mediaType = encoded.mediaType'
        else:
            args+=['sdp: str','session: Option<std.json.Value>']; testargs+=['"v=0"','.None']
            bb='    let encoded = EncodeRealtimeOffer(sdp, session)?\n    let wireBody = encoded.wireBody\n    let mediaType = encoded.mediaType'
        before.append(bb)
    elif body:
        args+=['request: '+reqtype]; schemas[bg].append(struct(reqtype,body))
        tr=[f.name+': '+fixture(f.t)[0] for f in body if not f.optional and not f.nullable]
        testargs.append(reqtype+' { '+', '.join(tr)+' }'); testreq=reqtype
    q='[]'
    if queryval or qkeys:
        q='query';args+=['query: Vec<QueryParam>'];testargs+=['[]']
    if qkeys:
        qname=fn+'Query'
        query_encode='    EncodeAdvancedQuery(std.json.encode(value))?'
        if qname=='OrgUsageCostsQuery':
            # The exact pinned Python operation refuses an empty model_families iterable.
            assert 'model_families must contain at least 1 item(s)' in text
            query_encode='    try {value.ToQueryChecked()?} catch {_=>fail SdkError.InvalidRequest}'
        schemas[bg].append(struct(qname,fields_for(qkeys))+'\n\npub fn '+qname+'.ToQuery(value: '+qname+') -> Vec<QueryParam> fails { SdkError } {\n'+query_encode+'\n}')
    if not multipart:
        if body: wirebody='.Some(std.json.encode(request))'
        elif bodyval: wirebody='.Some("{}")'
        else: wirebody='.None'
    headerexpr='['+', '.join(f'QueryParam {{ name: {quote(k)}, value: {quote(v)} }}' for k,v in headers.items())+']'
    callargs=['config.AsSdkConfig()' if admin else 'config','.'+verb.title(),quote(pathstr),q]
    if binary or multipart or streaming:
        b='wireBody' if multipart else ('.Json { data: std.json.encode(request) }' if body else '.Empty')
        sig=', '.join(callargs+[b,'mediaType' if multipart else '.None',headerexpr])
        if streaming:
            ret='http.OpenedResponse'; finish='OpenRawWithHeaders('+sig+')?'
        elif binary:ret='http.ClientResponse'; finish='RequestRawWithHeaders('+sig+')?'
        else:finish='RequestRawWithHeaders('+sig+')?'
    else:
        sig=', '.join(callargs+[wirebody,headerexpr]);finish='RequestJsonWithHeaders('+sig+')?'
    rtype='std.json.Value'; response_fields=[]; retpath=''; item=None
    sp=re.search(r'href="([^"]+)">([^<]+)</a>',resp)
    if sp:
        retpath=sp[1].removeprefix('./'); item=re.sub(r'^Sync\w*?Page\[(.*?)\]$',r'\1',sp[2]); typ=getclass(retpath,item) if (root/retpath).is_file() else None
        if typ:
            response_fields=nested.field_rows(retpath,typ)
            rtype=fn+'Result' if response_fields else 'std.json.Value'
            if response_fields:schemas[bg].append(struct(rtype,response_fields))
    ispage='Page[' in re.sub('<[^>]*>','',resp)
    if ispage:rtype='AdvancedPage<'+rtype+'>'
    ret=('http.OpenedResponse' if streaming else 'http.ClientResponse' if binary else '()' if nodata else rtype)
    # The prepared call is the single wire definition used by typed, raw and streaming paths.
    prepare='Prepare'+fn; sourceNames=[x.split(':',1)[0].strip() for x in args]
    b='wireBody' if multipart else ('.Json { data: std.json.encode(request) }' if body else '.Json { data: "{}" }' if bodyval else '.Empty')
    cv='config.AsSdkConfig()' if admin else 'config.clone()'
    mk='    AdvancedCall { config: '+cv+', verb: .'+verb.title()+', relativePath: '+quote(pathstr)+', query: '+('query.clone()' if q=='query' else '[]')+', payload: '+b+', mediaType: '+('mediaType' if multipart else '.None')+', headers: '+headerexpr+(', deprecatedOperation: .Some(.'+fn+')' if notice is not None else '')+' }'
    wrappers[bg].append('pub fn '+prepare+'('+', '.join(args)+') -> AdvancedCall fails { SdkError } {\n'+'\n'.join(before+[mk])+'\n}')
    if pkeys:
        guard=GuardOrder((root/src).read_text(),op,tuple(pkeys))
        checks=['    RequireSdkPathParameter('+quote(key)+','+camel(key)+')?' for key in guard]
        checks.append('    try {'+prepare+'('+', '.join(sourceNames)+')?} catch {error=>fail SdkPathPlanFailure.Plan {error}}')
        path_checked.append('pub fn '+prepare+'PathChecked('+', '.join(args)+') -> AdvancedCall fails {SdkPathPlanFailure} {\n'+'\n'.join(checks)+'\n}')
    flow=[]
    if supportsStream and body:
        assert optional["stream"] and any(f.key=="stream" for f in body)
        if ret not in ("http.OpenedResponse","http.ClientResponse","()"):
            true_value=".Some(.Some(true))" if nullable(allargs["stream"].annotation) else ".Some(true)"
            flow+=["    if request.stream == "+true_value+" { fail .InvalidRequest }"]
    flow+=['    let call = '+prepare+'('+', '.join(sourceNames)+')?']
    if ret=='http.OpenedResponse': flow+=['    call.Open()?']
    elif ret=='http.ClientResponse': flow+=['    call.Raw()?']
    elif ret=='()': flow+=['    let _ = call.Raw()?']
    else: flow+=['    call.Decode<'+rtype+'>()?']
    wrappers[bg].append('pub fn '+fn+'('+', '.join(args)+')'+(' -> '+ret if ret!='()' else '')+' needs { http.Client } fails { SdkError } {\n'+'\n'.join(flow)+'\n}')
    if supportsStream:
        wrappers[bg].append('pub fn '+fn+'Stream('+', '.join(args+['onEvent: |AdvancedStreamEvent| -> bool'])+') -> AdvancedStreamOutcome needs { http.Client } fails { SdkError } {\n    let call = '+prepare+'('+', '.join(sourceNames)+')?\n    call.StreamEvents(onEvent)?\n}')
    if ispage:
        name=re.sub(r'\[.*','',sp[2]) if sp else ''
        policy={'SyncCursorPage':'ItemId','SyncConversationCursorPage':'LastId','SyncNextCursorPage':'Next','SyncTokenPage':'PageToken'}.get(name,'None')
        if policy!='None' and q=='query':
            nt=sourceNames.copy();nt[nt.index('query')]='nextQuery'
            wrappers[bg].append('pub fn '+fn+'Next('+', '.join(args+['previous: '+ret])+') -> Option<'+ret+'> needs { http.Client } fails { SdkError } {\n    let next = AdvancedNextQuery(previous, .'+policy+', query)?\n    let .Some(nextQuery) = next else { return .None }\n    .Some('+fn+'('+', '.join(nt)+')?)\n}')
    # One spec-derived HTTP stub for every public wrapper. Typed responses get required fixture fields.
    obj={f.key:fixture(f.t)[1] for f in response_fields if not f.optional}
    payload=('data' if binary else '' if nodata else json.dumps({'data':[obj],'has_more':False} if ispage else obj,separators=(',',':')))
    tests[bg].append(dict(fn=fn,args=testargs,verb=verb.title(),path=testpath,ret=ret,admin=admin,body=payload,binary=binary,stream=streaming,notice=notice,operation="client."+g+"."+op))
    rows.append(dict(operation='client.'+g+'.'+op,binding=fn,method=verb.upper(),path=path,request=reqtype if body and not multipart else 'multipart' if multipart else None,response=ret,group=bg,prepared=prepare,streamEvents=fn+'Stream' if supportsStream else None,nextPage=fn+'Next' if ispage and q=='query' and policy!='None' else None,fixture='route fixture',note='Uses JSON values for nested or variant schema fields; no native async wrapper.'))
        # Canonical top-level (where one exists), including the original module provenance.
    if sp and retpath and (root/retpath).is_file():
        ref=nested.bound(retpath,item)
        if ref:
            canonical=nested.declare(ref)
            if canonical not in ('str','bool','i64','f64','std.json.Value'):
                rows[-1]['canonicalResult']=canonical
    paramlink=re.search(r'href="([^"]+)"',params)
    if paramlink:
        f=paramlink[1].removeprefix('./')
        if (root/f).is_file():
            name=pas(pathlib.Path(f).stem)
            r=nested.bound(f,name)
            if r and r[2]=='class': rows[-1]['canonicalParams']=nested.declare(r)
# Pinned per-operation notices are explicit metadata rather than ambient warning side effects.
notice_rows.sort()
assert len(notice_rows)==24 and len({r[0] for r in notice_rows})==24
notice_lines=['namespace openai','','// Source-pinned runtime decorators. The caller controls notice presentation.',
    '@derive(Copy,std.Eq)','pub enum AdvancedDeprecatedOperation {']
notice_lines += ['    '+binding+',' for binding,_,_ in notice_rows]
notice_lines += ['}','','@derive(std.Json,std.Eq)','pub struct AdvancedDeprecationNotice {','    pub operation:str','    pub message:str','}','','pub fn AdvancedDeprecatedOperation.Notice(operation:AdvancedDeprecatedOperation)->AdvancedDeprecationNotice {','    match operation {']
notice_lines += ['        .'+b+'=>AdvancedDeprecationNotice {operation:'+quote(op)+',message:'+quote(m)+'},' for b,op,m in notice_rows]
notice_lines += ['    }','}','','/// Explicit preflight lookup; works even when arguments will be rejected.','pub fn AdvancedRouteDeprecation(operation:str)->Option<AdvancedDeprecationNotice> {','    let binding:Option<AdvancedDeprecatedOperation>=match operation {']
notice_lines += ['        '+quote(op)+'=>.Some(.'+b+'),' for b,op,_ in notice_rows]
notice_lines += ['        _=>.None,','    }','    if binding is .Some(value){return .Some(value.Notice())}','    .None','}','','pub fn AdvancedCall.DeprecationNotice(call:AdvancedCall)->Option<AdvancedDeprecationNotice> {','    if call.deprecatedOperation is .Some(operation){return .Some(operation.Notice())}','    .None','}']
wr(pathlib.Path('src/Resources/Advanced/Deprecations.blood'),'\n'.join(notice_lines))
assert len(path_checked)==233
wr(pathlib.Path('src/Resources/Advanced/PathDiagnostics.blood'),'namespace openai\n\n'+'\n\n'.join(path_checked))
# A single package provides root namespace symbols from every resource.
for bg in wrappers:
    if schemas[bg]:wr(pathlib.Path('src/Models/Advanced')/(bg+'.blood'),'namespace openai\n\n'+'\n\n'.join(schemas[bg]))
    wr(pathlib.Path('src/Resources/Advanced')/(bg+'.blood'),'namespace openai\n\n'+'\n\n'.join(wrappers[bg]))
    templates=[]
    for i,t in enumerate(tests[bg]):
        # Each test verifies real endpoint and method; a wrong method or path has no matching stub.
        lines=['    let cfg = '+('AdminConfig { adminApiKey:' if t['admin'] else 'SdkConfig { apiKey:')+' "fixture", baseUrl: "https://example.test/v1" }','    let route = http.StubRoute.text(.'+t['verb']+', .Url { url: '+quote('https://example.test/v1'+t['path'])+' }, '+('204' if t['ret']=='()' else '200')+', '+quote(t['body'])+')','    let stub = http.ClientStubConfig.empty().with_route(move route)','    provide { http.Client.Stub(move stub) } {']
        use=t['fn']+'('+', '.join(t['args'])+')?'
        if t['stream']: lines+=['        let response = '+use,'        http.OpenedResponse.close(move response)?']
        elif t['ret']=='()': lines+=['        '+use]
        elif t['binary']:lines+=['        let response = '+use,'        assert response.text()? == "data"']
        else:lines+=['        let value = '+use,'        assert std.json.Value.parse(std.json.encode(value))? == std.json.Value.parse('+quote(t['body'])+')?']
        lines+=['        let plan = Prepare'+use]
        if t['notice'] is not None:
            expected='AdvancedDeprecationNotice {operation:'+quote(t['operation'])+',message:'+quote(t['notice'])+'}'
            lines+=['        assert plan.DeprecationNotice()==.Some('+expected+')', '        assert AdvancedRouteDeprecation('+quote(t['operation'])+')==.Some('+expected+')']
        lines+=['        let raw = plan.Raw()?',
                '        assert raw.status == '+('204' if t['ret']=='()' else '200'),
                '        let opened = plan.Open()?',
                '        http.OpenedResponse.close(move opened)?']
        lines+=['    }']
        templates+=['test "Advanced '+t['fn']+' dispatches its pinned route" {\n'+'\n'.join(lines)+'\n}']
    wr(pathlib.Path('tests/Advanced')/(bg+'Tests.blood'),'namespace openai\n\n'+'\n\n'.join(templates))
(work/'docs/AdvancedOperations.json').write_text(json.dumps(rows,indent=2)+'\n')
from SocketBindings import socketBindings
wireCommands=socketBindings(root,work,rows,nested,wr,struct,pas,camel,quote,fixture)
(work/'docs/AdvancedSocketMethods.json').write_text(json.dumps(wireCommands,indent=2)+'\n')
print('websocket commands',len(wireCommands))
# Additional public models: live/WS server variants, webhook events, agent runtime models, etc.
typeRoot=root/'src/openai/types'
for source in sorted(typeRoot.rglob('*.py')):
    rel=source.relative_to(typeRoot); first=rel.parts[0]
    if source.name=='__init__.py' or (rel.parts[0]=='beta' and source.stem.startswith('beta_')):continue
    if not (first in ('admin','live','realtime','webhooks','safety','containers','skills') or
            (first=='beta' and len(rel.parts)>1 and rel.parts[1]!='responses') or
            len(rel.parts)==1 and source.stem.startswith(('completion','decision','safety','container','skill'))):
        continue
    source=str(source.relative_to(root))
    for name,(kind,desc) in nested.info(source).items():
        if name.startswith('_') or name[:1].islower() or kind not in ('class','alias'):continue
        ref=nested.bound(source,name)
        if ref: nested.declare(ref)
from EnrichModels import writeExtras
def schemaGroup(p):
    sf=pathlib.Path(p.removeprefix('src/openai/types/')).parts
    return pas(sf[0])+(pas(sf[1]) if len(sf)>2 and sf[0] in ('beta','admin') else '') if len(sf)>1 else 'Shared'
variantRows=writeExtras(nested,wr,schemaGroup,struct)
from ChoiceBindings import write_choices
choiceRows=write_choices(nested,wr,schemaGroup)
(work/'docs/AdvancedChoices.json').write_text(json.dumps(choiceRows,indent=2)+'\n')
print('untagged unions',len(choiceRows),'explicit typed alternatives',sum(len(row['choices']) for row in choiceRows))
typeRows=nested.write(wr,struct)
# Every canonical type must actually serialize and decode, even if the top-level REST
# fixtures intentionally omit an optional property or use an empty collection.
roundtrips=collections.defaultdict(list)
for row in typeRows:
    name=row['blood']; loc,_=nested.entries[name]
    _,sample=nested.fixture(name)
    wire=quote(json.dumps(sample,ensure_ascii=True,separators=(',',':')))
    roundtrips[schemaGroup(loc)].append('    VerifyCanonicalModel<'+name+'>('+wire+')?')
wr(pathlib.Path('tests/Advanced/Schema')/'CommonTests.blood','namespace openai\n\npriv fn VerifyCanonicalModel<T: std.Json>(text: str) fails { SdkError } {\n    let model = DecodeAdvancedJson<T>(text)?\n    let expected = DecodeAdvancedJson<std.json.Value>(text)?\n    let actual = DecodeAdvancedJson<std.json.Value>(std.json.encode(model))?\n    if expected != actual { fail .InvalidResponse }\n}')
for key,items in roundtrips.items():
    fn=[]
    for i in range(0,len(items),12):
        fn.append('test "Canonical '+key+' schemas '+str(i+1)+' to '+str(min(i+12,len(items)))+' roundtrip their wire fixture" {\n'+'\n'.join(items[i:i+12])+'\n}')
    wr(pathlib.Path('tests/Advanced/Schema')/(key+'Tests.blood'),'namespace openai\n\n'+'\n\n'.join(fn))
(work/'docs/AdvancedVariants.json').write_text(json.dumps(variantRows,indent=2)+'\n')
print('tagged unions/literals',len(variantRows),'known variants',sum(row['variants'] for row in variantRows))
(work/'docs/AdvancedModels.json').write_text(json.dumps(typeRows,indent=2)+'\n')

print('canonical',len(typeRows),'unmapped type refs',len(nested.diagnostics))
print(len(rows),'operations',len(wrappers),'groups,',sum(map(len,schemas.values())),'top-level DTOs')
