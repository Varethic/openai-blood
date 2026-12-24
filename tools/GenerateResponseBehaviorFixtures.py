import argparse
import ast,hashlib,json,re,tarfile,urllib.parse
from pathlib import Path
from collections import defaultdict
import sys
sys.path.insert(0,str(Path(__file__).parent/"Advanced"))
from PathDiagnosticSource import EmptyPathField,MissingMessage

Pin="3e432ed070623e8b2ea7e131d06b297ca0d36b73"
cli=argparse.ArgumentParser(description="Generate paired native Responses resource contract fixtures from the pinned Python AST")
cli.add_argument("--archive",type=Path,required=True)
cli.add_argument("--base",type=Path,required=True)
cli.add_argument("--request-catalog",type=Path,required=True)
cli.add_argument("--output",type=Path,required=True)
args=cli.parse_args()
if hashlib.sha256(args.archive.read_bytes()).hexdigest()!="8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949":
 raise ValueError("Expected SHA-verified pinned upstream source archive")
base=args.base
out=args.output
if out.exists() and any(out.iterdir()):
 raise ValueError("Use a new or empty output directory; generation never overwrites")
(out/"tests").mkdir(parents=True,exist_ok=True)
(out/"docs").mkdir(parents=True,exist_ok=True)
prefix=f"openai-python-{Pin}/"
archive=tarfile.open(args.archive)
members={m.name:m for m in archive.getmembers() if m.isfile() and m.name.startswith(prefix)}
if prefix+"tests/api_resources/test_responses.py" not in members:
 raise ValueError("Expected pinned public OpenAI Python archive")
models={}
for p in sorted((base/"docs").glob("ResponseTyped*.json"))+[args.request_catalog]:
 for d in json.loads(p.read_text())["models"]:models[d["blood"]]=d["sample"]
def q(v):return 'r##"'+json.dumps(v,ensure_ascii=False,separators=(',',':'))+'"##'
def txt(v):return json.dumps(v,ensure_ascii=False)
def pas(v):return ''.join(x[:1].upper()+x[1:] for x in re.split(r'[^A-Za-z0-9]+',v))
def sample(t):
 if t.startswith('NativeResponseCursorPage<'):
  item=t.removeprefix('NativeResponseCursorPage<').removesuffix('>')
  return dict(data=[models[item]],has_more=False,last_id='fixture',first_id='fixture',object='list')
 if t=='ResponseTypedConversationItemList':
  return dict(data=[models['ResponseTypedConversationItem']],has_more=False,last_id='fixture',first_id='fixture',object='list')
 return models[t]
def info(rel,c):
 beta='/beta/' in rel
 conv='conversation' in rel
 qual='Beta' if beta else ''
 b='true' if beta else 'false'
 fn=ast.unparse(c.func).split('.')[-1]
 args=[ast.literal_eval(x) for x in c.args]
 kw={x.arg:ast.literal_eval(x.value) for x in c.keywords}
 ids={}
 for k in ['response_id','conversation_id','item_id']:
  if k in kw:ids[k]=kw.pop(k)
 if args:
  assert len(args)==1
  ids['conversation_id' if conv else 'response_id']=args[0]
 orig=kw.copy()
 betas=kw.pop('betas',None)
 param=kw.copy()
 if betas is not None:param['openai-beta']=betas
 query=[]
 if beta:query.append(('beta','true'))
 rs='ResponseTyped'+qual+'Response'
 isstream=kw.get('stream') is True and fn in ('create','retrieve')
 suffix='Stream' if isstream else ''
 subtype='Streaming' if isstream else 'NonStreaming'
 def decode(t,obj):return f'(std.json.decode<{t}>({q(obj)}) ?? fail SdkError.InvalidRequest)'
 def querys(fields):
  for k in fields:
   if k not in kw or kw[k] is None:continue
   v=kw[k]
   if isinstance(v,list):query.extend((k+'[]',str(i)) for i in v)
   else:query.append((k,str(v).lower() if isinstance(v,bool) else str(v)))
 path=''
 body=None
 method='Get'
 if conv:
  cid=ids.get('conversation_id','')
  iid=ids.get('item_id','')
  path='/conversations'
  ret='ResponseTypedConversation'
  if '/conversations/' in rel:
   path+=f'/{cid}/items'
   if fn=='create':
    method='Post';querys(['include']);body={'items':kw['items']}
    plan=f'PrepareNativeConversationCreateItems({txt(cid)},{decode("ResponseTypedItemCreateParams",param)})'
    ret='ResponseTypedConversationItemList'
   elif fn=='retrieve':
    path+='/'+iid;querys(['include']);param['conversation_id']=cid
    plan=f'PrepareNativeConversationRetrieveItem({txt(iid)},{decode("ResponseTypedItemRetrieveParams",param)})'
    ret='ResponseTypedConversationItem'
   elif fn=='list':
    querys(['include','after','limit','order'])
    plan=f'PrepareNativeConversationListItems({txt(cid)},{decode("ResponseTypedItemListParams",param)})'
    ret='NativeResponseCursorPage<ResponseTypedConversationItem>'
   elif fn=='delete':
    path+='/'+iid;method='Delete'
    plan=f'PrepareNativeConversationDeleteItem({txt(cid)},{txt(iid)})'
   else:raise ValueError((rel,fn))
  else:
   if fn=='create':
    method='Post';body=kw
    plan=f'PrepareNativeConversationCreate({decode("ResponseTypedConversationCreateParams",param)})'
   else:
    path+='/'+cid
    if fn=='update':
     method='Post';body=kw
     plan=f'PrepareNativeConversationUpdate({txt(cid)},{decode("ResponseTypedConversationUpdateParams",param)})'
    elif fn=='retrieve':plan=f'PrepareNativeConversationRetrieve({txt(cid)})'
    elif fn=='delete':
     method='Delete';plan=f'PrepareNativeConversationDelete({txt(cid)})';ret="ResponseTypedConversationDeletedResource"
    else:raise ValueError((rel,fn))
 else:
  rid=ids.get('response_id','')
  path='/responses'
  ret=rs+'StreamEvent' if isstream else rs
  if fn=='create':
   method='Post';body=kw
   plan=f'PrepareNative{qual}ResponseCreate{suffix}({decode(rs+"CreateParams"+subtype,param)})'
  elif fn=='retrieve':
   path+='/'+rid;querys(['include','include_obfuscation','starting_after','stream'])
   plan=f'PrepareNative{qual}ResponseRetrieve{suffix}({txt(rid)},{decode(rs+"RetrieveParams"+subtype,param)})'
  elif fn=='compact':
   method='Post';path+='/compact';body=kw;ret='ResponseTyped'+qual+'CompactedResponse'
   plan=f'PrepareNative{qual}ResponseCompact({decode(rs+"CompactParams",param)})'
  elif fn=='count':
   method='Post';path+='/input_tokens';body=kw;ret='ResponseTypedInputTokenCountResponseA2C802A1' if beta else 'ResponseTypedInputTokenCountResponse'
   plan=f'PrepareNative{qual}ResponseCountTokens({decode("ResponseTyped"+qual+"InputTokenCountParams",param)})'
  elif fn=='list':
   path+='/'+rid+'/input_items';querys(['include','after','limit','order'])
   ret='NativeResponseCursorPage<ResponseTyped'+qual+'ResponseItem>'
   plan=f'PrepareNative{qual}ResponseListItems({txt(rid)},{decode("ResponseTyped"+qual+"InputItemListParams",param)})'
  elif fn=='cancel':
   method='Post';path+='/'+rid+'/cancel'
   more=', '+txt(betas or []) if beta else ''
   plan=f'PrepareNative{qual}ResponseCancel({txt(rid)}{more})'
  elif fn=='delete':
   method='Delete';path+='/'+rid;ret='std.json.Value'
   more=',ResponsePreparedOptions {dialect:.Beta,betas:'+txt(betas or [])+'}' if beta else ''
   plan=f'PrepareNativeResponseDelete({txt(rid)}{more})'
  else:raise ValueError((rel,fn))
 path='/v1'+path+('?' + urllib.parse.urlencode(query) if query else '')
 return dict(plan=plan,method=method,path=path,body=body,ret=ret,stream=isstream,delete=(ret=='std.json.Value'),betas=betas)
cases=defaultdict(list)
for path in sorted(members):
 rel=path.removeprefix(prefix)
 if not rel.startswith("tests/api_resources/") or not Path(rel).name.startswith("test_") or not rel.endswith(".py"):continue
 if "responses" not in rel and "conversation" not in rel:continue
 source=archive.extractfile(members[path]).read()
 for cls in ast.parse(source,filename=rel).body:
  if not isinstance(cls,ast.ClassDef):continue
  for n in cls.body:
   if not isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) or not n.name.startswith('test_'):continue
   calls=[x for x in ast.walk(n) if isinstance(x,ast.Call) and ast.unparse(x.func).startswith(('client.','async_client.'))]
   assert calls and (len(calls)==1 or 'path_params' in n.name), (rel,n.name,len(calls))
   d=info(rel,calls[0])
   if len(calls)>1:d['pathAlternatives']=[info(rel,c) for c in calls[1:]]
   if 'path_params' in n.name:
    for call,case in zip(calls,[d]+d.get('pathAlternatives',[])):
     field=EmptyPathField(n,call);case['pathDiagnostic']={'parameter':field,'message':MissingMessage(field)}
   cases[(rel,n.name)].append((cls.name,n,d))
header='namespace openai\n\n@derive(Copy)\npriv enum PinnedResponseFixtureMode {Method,Raw,Open}\n\npriv fn PinnedResponseFixtureConfig() -> SdkConfig {SdkConfig {baseUrl:"https://example.test/v1",apiKey:"fixture"}}\n\n// Python fixture integer literals may be serialized by native f64 fields\n// as 1.0 rather than 1. Compare logical numbers exactly without tolerance.\npriv fn PinnedResponseRequestEqual(left:std.json.Value,right:std.json.Value,depth:u64=0) -> bool {\n    if depth>=128 {return false}\n    if left is .Object {keys,values} {\n        if !right.is_object() || right.len()!=keys.len() {return false}\n        for i in 0..keys.len() {\n            let .Some(value)=right.get_view(keys[i]) else {return false}\n            if !PinnedResponseRequestEqual(values[i],value.to_owned(),depth+1) {return false}\n        }\n        return true\n    }\n    if left is .List {items} {\n        if !right.is_array() || right.len()!=items.len() {return false}\n        for i in 0..items.len() {\n            let .Some(value)=right.at_view(i) else {return false}\n            if !PinnedResponseRequestEqual(items.get(i),value.to_owned(),depth+1) {return false}\n        }\n        return true\n    }\n    if left is .Number {..} && right is .Number {..} {\n        if std.json.encode(left)==std.json.encode(right) {return true}\n        if left.as_f64() is .Some(l) && right.as_f64() is .Some(r) {return l==r && l>=-9007199254740991.0 && l<=9007199254740991.0}\n    }\n    std.json.encode(left)==std.json.encode(right)\n}\npriv fn PinnedResponseFixtureCheck<T:std.Json>(op:PreparedRequest<T>,method:http.Method,target:str,body:Option<str>,responseBody:str,streaming:bool,empty:bool,betas:Option<str>,mode:PinnedResponseFixtureMode) -> bool needs {http.Client,http.ClientStubCtrl,std.sys.Clock} fails {SdkError} {\n    try {\n        let client=NewSdkClient(PinnedResponseFixtureConfig())?\n        let headers=http.ClientHeaders.new()\n        headers.set("Content-Type",if streaming {"text/event-stream"} else {"application/json"})?\n        let content=if streaming {"data: $responseBody\\n\\n"} else {responseBody.clone()}\n        http.ClientStubCtrl.clear_routes()\n        http.ClientStubCtrl.add_route(http.StubRoute.ok(method,.Target {target:target.clone()},if empty {204u16} else {200u16},move headers,std.bytes.of_str(content)))\n        let before=http.ClientStubCtrl.request_count()\n        if streaming || mode is .Open {\n            let opened=client.Open(op)?\n            assert http.ClientStubCtrl.open_body_count()==1\n            {\n                let (status,_,handle)=http.OpenedResponse.into_parts(move opened)\n                defer http.Client.close_body_quiet(move handle)\n                assert status==(if empty {204u16} else {200u16})\n                let chunk=http.Client.read_body(mut handle,65536)?\n                assert chunk.done && chunk.data==std.bytes.of_str(content)\n                if streaming {\n                    let parser=http.SseParser.new()\n                    let offset:u64=0\n                    let frame=parser.step(chunk.data.view_of(),mut offset)? ?? fail SdkError.InvalidResponse\n                    let value=std.json.decode<T>(frame.data)?\n                    assert ResponseTypedWireExact(std.json.decode<std.json.Value>(responseBody)?,value)\n                } else if !empty {\n                    let value=std.json.decode_bytes<T>(chunk.data.view_of())?\n                    assert ResponseTypedWireExact(std.json.decode<std.json.Value>(responseBody)?,value)\n                }\n            }\n        } else if empty && mode is .Method {\n            // The pinned ordinary DELETE returns None even when bytes are present. Native unit is explicit.\n            client.SendDiscard(op)?\n        } else if empty || mode is .Raw {\n            let raw=client.SendRaw(op)?\n            assert http.ClientStubCtrl.open_body_count()==0 && raw.status==(if empty {204u16} else {200u16})\n            if empty {assert raw.body.is_empty()} else {\n                let value=std.json.decode_bytes<T>(raw.body.view_of())?\n                assert ResponseTypedWireExact(std.json.decode<std.json.Value>(responseBody)?,value)\n            }\n        } else {\n            let value=client.Send(op)?\n            assert ResponseTypedWireExact(std.json.decode<std.json.Value>(responseBody)?,value)\n        }\n        assert http.ClientStubCtrl.request_count()==before+1 && http.ClientStubCtrl.open_body_count()==0\n        let request=http.ClientStubCtrl.requests()[before]\n        assert request.method==method && request.url=="https://example.test$target"\n        assert request.headers.get("X-Stainless-Lang")==.Some("blood") && request.headers.get("OpenAI-Beta")==betas\n        if empty {assert request.headers.get("Accept")==.Some("*/*")}\n        if body is .Some(expected) {\n            if request.body is .Json {data} {\n                let actual=std.json.decode<std.json.Value>(data)?\n                assert PinnedResponseRequestEqual(std.json.decode<std.json.Value>(expected)?,actual)\n            } else {assert false}\n        } else {assert request.body.is_empty()}\n        true\n    } catch {_=>fail SdkError.InvalidResponse}\n}\n'
(out/'tests/PinnedResponseFixtureHelpers.blood').write_text(header,newline='\n')
catalog=[]
parts=[]
for idx,((rel,name),pair) in enumerate(cases.items(),1):
 assert len(pair)==2, (rel,name,len(pair))
 (cls,n,d),(acls,an,ad)=pair
 assert d==ad,(rel,name,d,ad)
 token=pas(rel.replace('tests/api_resources/','').replace('.py',''))+pas(name)
 test='Pinned'+token
 func='Run'+test
 mode='Raw' if 'raw_response' in name else 'Open' if 'streaming_response' in name else 'Method'
 expected='path_params' in name
 if expected:
  lines=[]
  failing=False
  for index,case in enumerate([d]+d.get('pathAlternatives',[])):
   plan=case['plan']
   decoded=re.search(r'\(std\.json\.decode<[^>]+>\(r##".*?"##\) \?\? fail SdkError\.InvalidRequest\)',plan,re.DOTALL)
   if decoded:
    failing=True
    expression=decoded.group(0)[1:-1]
    param=f'params{index}'
    lines.append(f'let {param}={expression}')
    plan=plan[:decoded.start()]+param+plan[decoded.end():]
   detail=re.sub(r'^(Prepare\w+)\(',r'\1PathChecked(',plan,count=1)
   diag=case['pathDiagnostic'];lines.append(f'let detailed{index}=try {detail}')
   lines.append(f'if detailed{index} is .Err(.Missing {{diagnostic:issue{index}}}) {{if issue{index}.parameter!={txt(diag["parameter"])} || issue{index}.message!={txt(diag["message"])} {{return false}}}} else {{return false}}')
   lines.append(f'let plan{index}=try {plan}')
   lines.append(f'if !(plan{index} is .Err(SdkError.InvalidRequest)) {{return false}}')
  lines.append('http.ClientStubCtrl.request_count()==0')
  code='\n    '.join(lines)
  needs='http.ClientStubCtrl'
 else:
  failing=True
  needs='http.Client,http.ClientStubCtrl,std.sys.Clock'
  body='.None' if d['body'] is None else f'.Some({q(d["body"])})'
  betas='.None' if d['betas'] is None or not d['betas'] else f'.Some({txt(",".join(d["betas"]))})'
  resp=txt('') if d['delete'] else q(sample(d['ret']))
  code=f'let plan={d["plan"]}?\n    PinnedResponseFixtureCheck<{d["ret"]}>(plan,.{d["method"]},{txt(d["path"])},{body},{resp},{str(d["stream"]).lower()},{str(d["delete"]).lower()},{betas},.{mode})?'
 failureRow=' fails {SdkError}' if failing else ''
 direct=f'{func}()?' if failing else f'{func}()'
 task=f'(try {func}()) is .Ok(true)' if failing else f'{func}()'
 s=f'''
priv fn {func}() -> bool needs {{{needs}}}{failureRow} {{
    {code}
}}

test "{test}" {{
    provide {{http.Client.Stub(http.ClientStubConfig.empty()),std.tasks.Tasks=std.tasks.PoolTasks,std.sys.Clock.Live}} {{
        assert {direct}
        let result=std.tasks.for_n_bounded<bool>(1,1,|_i:u64|->bool {{{task}}})
        assert result==[true] && http.ClientStubCtrl.open_body_count()==0
    }}
}}
'''
 parts.append(s)
 catalog.append(dict(test=test,upstream=[rel+'::'+cls+'::'+name,rel+'::'+acls+'::'+name],**d))
 if len(parts)>=12 or idx==len(cases):
  number=(idx-1)//12+1
  (out/f'tests/PinnedResponseResource{number}Tests.blood').write_text('namespace openai\n'+''.join(parts),newline='\n')
  parts=[]
(out/'docs/PinnedResponseResourceCases.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
print(len(catalog),'native fixtures,',sum(len(x['upstream']) for x in catalog),'exact pinned sync/async declarations; no execution yet')
