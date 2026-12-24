"""Extract exact recorded Chat completion fixtures from the pinned public source.
No upstream Python code is imported or executed. Caller schemas are explicit
native test representations of the small source-declared toy models.
"""
from __future__ import annotations
import argparse, ast, hashlib, json, re, tarfile
from pathlib import Path

PIN='3e432ed070623e8b2ea7e131d06b297ca0d36b73'
SHA='8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'
FILE='tests/lib/chat/test_completions.py'
def Compact(o):return json.dumps(o,ensure_ascii=True,separators=(',',':'))
def Literal(s):
    for n in range(1,15):
        q='#'*n
        if '"'+q not in s:return f'r{q}"{s}"{q}'
    raise ValueError('Blood raw string delimiter')
def Body(o):return Literal(Compact(o))
def Obj(props,required=None):
    return {'type':'object','properties':props,'required':list(props) if required is None else required,'additionalProperties':False}
def Enum(*values):return {'type':'string','enum':list(values)}
def Arr(items):return {'type':'array','items':items}
STR={'type':'string'};NUM={'type':'number'};INT={'type':'integer'}
UNITS=Enum('c','f');LOCATION=Obj({'city':STR,'temperature':NUM,'units':UNITS})
OPTIONALLOCATION=Obj({'city':STR,'temperature':NUM,'units':{'anyOf':[UNITS,{'type':'null'}]}})
COLOR=Obj({'color':Enum('red','blue','green'),'hex_color_code':{'type':'string','description':'The hex color code of the detected color'}})
CALENDAR=Obj({'name':STR,'date':STR,'participants':Arr(STR)})
WEATHER=Obj({'city':STR,'country':STR,'units':{**UNITS,'default':'c'}})
STOCK=Obj({'ticker':STR,'exchange':STR})
DYNAMIC=Obj({'column_name':STR})
CONDITION=Obj({'column':STR,'operator':Enum('=','>','<','<=','>=','!='),'value':{'anyOf':[STR,INT,DYNAMIC]}})
QUERY=Obj({'name':{'anyOf':[STR,{'type':'null'}]},'table_name':Enum('orders','customers','products'),
           'columns':Arr(Enum('id','status','expected_delivery_date','delivered_at','shipped_at','ordered_at','canceled_at')),
           'conditions':Arr(CONDITION),'order_by':Enum('asc','desc')})
SHAPES={
 'test_parse_nothing':('std.json.Value',None,None,[]),
 'test_parse_pydantic_model':('PinnedSnapshotLocation','Location',LOCATION,[]),
 'test_parse_pydantic_model_optional_default':('PinnedSnapshotOptionalLocation','Location',OPTIONALLOCATION,[]),
 'test_parse_pydantic_model_enum':('PinnedSnapshotColorDetection','ColorDetection',COLOR,[]),
 'test_parse_pydantic_model_multiple_choices':('PinnedSnapshotLocation','Location',LOCATION,[]),
 'test_parse_pydantic_dataclass':('PinnedSnapshotCalendarEvent','CalendarEvent',CALENDAR,[]),
 'test_pydantic_tool_model_all_types':('PinnedSnapshotQuery','Query',QUERY,[('Query',QUERY,None,'PinnedSnapshotQuery')]),
 'test_parse_pydantic_model_refusal':('PinnedSnapshotLocation','Location',LOCATION,[]),
 'test_parse_pydantic_tool':('std.json.Value',None,None,[('GetWeatherArgs',WEATHER,None,'PinnedSnapshotWeather')]),
 'test_parse_multiple_pydantic_tools':('std.json.Value',None,None,[('GetWeatherArgs',WEATHER,'Get the temperature for the given country/city combo','PinnedSnapshotWeather'),('get_stock_price',STOCK,'Fetch the latest price for a given ticker','PinnedSnapshotStock')]),
 'test_parse_strict_tools':('std.json.Value',None,None,[]),
}


def UnformatRepr(text):
    # Undo rich's physical string wrapping and enum display syntax, not actual
    # escaped newlines or strings that merely contain enum-like characters.
    out=[];quote=None;escaped=False;pos=0
    enumToken=re.compile(r"<[A-Za-z_][A-Za-z_0-9]*\.[A-Za-z_][A-Za-z_0-9]*: ('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")>")
    while pos<len(text):
        char=text[pos];pos+=1
        if quote:
            if char=='\n':continue
            out.append(char)
            if escaped:escaped=False
            elif char=='\\':escaped=True
            elif char==quote:quote=None
        else:
            if char=='<':
                token=enumToken.match(text,pos-1)
                if token:
                    out.append(token.group(1));pos=token.end();continue
            out.append(char)
            if char in "\"'":quote=char
    assert quote is None and not escaped
    return ''.join(out)

def ReprValue(node):
    if isinstance(node,ast.Constant):
        assert isinstance(node.value,(str,int,float,bool,type(None))),ast.dump(node)
        return node.value
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.USub,ast.UAdd)):
        value=ReprValue(node.operand);assert isinstance(value,(int,float))
        return -value if isinstance(node.op,ast.USub) else value
    if isinstance(node,(ast.List,ast.Tuple)):return [ReprValue(x) for x in node.elts]
    if isinstance(node,ast.Dict):return {ReprValue(k):ReprValue(v) for k,v in zip(node.keys,node.values)}
    if isinstance(node,ast.Call):
        assert isinstance(node.func,ast.Name) and not node.args and all(k.arg is not None for k in node.keywords),ast.dump(node)
        return {k.arg:ReprValue(k.value) for k in node.keywords}
    raise ValueError(ast.dump(node))

def RecordedRepr(n):
    # Source-pinned print_obj snapshots are data only. Raw strings are checked
    # byte-for-byte against the wire independently of rich display wrapping.
    projections={}; events=[]; selectors=[]
    for test in (x.test for x in ast.walk(n) if isinstance(x,ast.Assert)):
        if not (isinstance(test,ast.Compare) and isinstance(test.left,ast.Call) and isinstance(test.left.func,ast.Name) and test.left.func.id=='print_obj'):continue
        assert len(test.comparators)==1
        snapshot=test.comparators[0]
        assert isinstance(snapshot,ast.Call) and isinstance(snapshot.func,ast.Name) and snapshot.func.id=='snapshot'
        assert isinstance(snapshot.args[0],ast.Constant) and isinstance(snapshot.args[0].value,str)
        raw=snapshot.args[0].value
        parsed=ast.parse(UnformatRepr(raw),mode='eval')
        selector=ast.unparse(test.left.args[0]);selectors.append({'selector':selector,'reprSha256':hashlib.sha256(raw.encode()).hexdigest()})
        for item in ast.walk(parsed):
            if not isinstance(item,ast.Call) or not isinstance(item.func,ast.Name):continue
            if item.func.id=='ParsedChoice':
                choice=ReprValue(item);msg=choice['message']; calls=msg.get('tool_calls') or []
                projection={'index':choice['index'],'parsed':msg['parsed'],'tools':[{'name':x['function']['name'],'parsed':x['function']['parsed_arguments']} for x in calls],
                    'absentMessageFields':sorted(k for k,v in msg.items() if v is None and k!='parsed')}
                if choice['index'] in projections:assert projections[choice['index']]==projection
                projections[choice['index']]=projection
            if item.func.id.endswith('Event'):
                event=ReprValue(item)
                # All event content/arguments are independently compared with wire.
                if item.func.id=='ContentDoneEvent':events.append({'kind':event['type'],'parsed':event['parsed']})
                elif item.func.id=='RefusalDoneEvent':events.append({'kind':event['type'],'text':event['refusal']})
                elif item.func.id=='FunctionToolCallArgumentsDoneEvent':events.append({'kind':event['type'],'tool':event['index'],'name':event['name'],'arguments':event['arguments'],'parsed':event['parsed_arguments']})
                elif item.func.id in ('LogprobsContentDeltaEvent','LogprobsContentDoneEvent'):
                    v={'kind':event['type'],'values':event['content']}
                    if 'snapshot' in event:v['snapshot']=event['snapshot']
                    events.append(v)
        if isinstance(parsed.body,ast.List) and parsed.body.elts and all(isinstance(x,ast.Constant) and isinstance(x.value,str) for x in parsed.body.elts):
            events.append({'kind':'sourceEventTypes','types':ReprValue(parsed.body)})
    assert projections, n.name
    return [v for _,v in sorted(projections.items())],events,selectors


def ValidateToolCalls(node,expression,tools):
    assert isinstance(expression,ast.List) and len(expression.elts)==len(tools)
    classes={x.name:x for x in ast.walk(node) if isinstance(x,ast.ClassDef)}
    for call,tool in zip(expression.elts,tools):
        assert isinstance(call,ast.Call) and ast.unparse(call.func)=='openai.pydantic_function_tool' and len(call.args)==1
        className=ast.unparse(call.args[0]);assert className in ('Query','GetWeatherArgs','GetStockPrice')
        kwargs={keyword.arg:ast.literal_eval(keyword.value) for keyword in call.keywords}
        assert set(kwargs)<= {'name','description'}
        description=kwargs.get('description',ast.get_docstring(classes[className]) if className in classes else None)
        assert kwargs.get('name',className)==tool[0] and description==tool[2]


def Parse(file):
    t=ast.parse(file,filename=FILE);rows=[]
    for n in t.body:
        if not isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) or n.name not in SHAPES:continue
        typ,name,schema,tools=SHAPES[n.name]
        sourceCalls=[]
        raw=[]
        for c in ast.walk(n):
            if not isinstance(c,ast.Call):continue
            if isinstance(c.func,ast.Attribute) and ast.unparse(c.func).endswith('.chat.completions.parse'):
                sourceCalls.append(c)
            if isinstance(c.func,ast.Name) and c.func.id=='snapshot' and c.args and isinstance(c.args[0],ast.Constant) and isinstance(c.args[0].value,str) and c.args[0].value.startswith('{"id"'):
                raw.append(c.args[0].value)
        assert len(sourceCalls)==len(raw)==1,n.name
        call=sourceCalls[0];params={}
        for k in call.keywords:
            if k.arg=='response_format':assert name and ast.unparse(k.value)==name;continue
            if k.arg=='tools' and tools:ValidateToolCalls(n,k.value,tools);continue
            params[k.arg]=ast.literal_eval(k.value)
        expected=json.loads(raw[0])
        projections,events,selectors=RecordedRepr(n)
        assert not events and [x['index'] for x in projections]==[x['index'] for x in expected['choices']]
        strict=sorted({x[0] for x in tools} | {x['function']['name'] for x in params.get('tools',[]) if x.get('type')=='function' and x['function'].get('strict')})
        rows.append({'upstream':f'{FILE}::{n.name}','sourceLine':n.lineno,'label':'PinnedChatSnapshot'+''.join(x.capitalize() for x in n.name.removeprefix('test_').split('_')),
              'nativeType':typ,'request':params,'response':raw[0],'responseFormatName':name,'responseSchema':schema,
              'tools':[dict(name=a,schema=b,description=c,nativeType=d) for a,b,c,d in tools],
              'portableChoices':len(expected['choices']),'strictNames':strict,'parsedProjections':projections,'reprSources':selectors})
    assert len(rows)==len(SHAPES)
    return rows

def Render(rows):
    lines=['namespace openai','','// Exact pinned recorded responses; no live provider calls.','']
    for r in rows:
        name=r['label'];t=r['nativeType'];params=Body(r['request']);response=Literal(r['response'])
        lines += [f'test "{name}" {{', f'    let params=std.json.decode<CommonTypedCompletionCreateParamsNonStreaming>({params})?']
        if r['tools']:
            ts=[]
            for x in r['tools']:
                description='.None' if x['description'] is None else f'.Some({Literal(x["description"])})'
                ts.append(f'BuildStrictTypedChatTool({Literal(x["name"])},std.json.decode<std.json.Value>({Body(x["schema"])})?,{description})?')
            lines.append('    params.tools=.Some(['+','.join(ts)+'])')
        fmt='.None'
        if r['responseFormatName']:
            fmt=f'.Some(ChatStrictResponseSchema {{name:{Literal(r["responseFormatName"])},schema:std.json.decode<std.json.Value>({Body(r["responseSchema"])})?}})'
        lines += [f'    let schema:Option<ChatStrictResponseSchema>={fmt}',
                  f'    let body={response}',
                  f'    let stub=http.ClientStubConfig.empty().with_route(http.StubRoute.text(.Post,.Url {{url:"https://example.test/v1/chat/completions"}},200,body))',
                  '    provide {http.Client.Stub(move stub)} {',
                  f'        let actual=CreateParsedTypedChatCompletion<{t}>(PinnedSnapshotConfig(),params,schema)?',
                  f'        let strict=std.json.decode<Vec<str>>({Body(r["strictNames"])})?',
                  f'        let projections=std.json.decode<Vec<PinnedParsedChoiceExpected>>({Body(r["parsedProjections"])})?',
                  f'        assert PinnedSnapshotPortableResultWithTools(actual,body,{str(r["responseFormatName"] is not None).lower()},strict)?',
                  '        assert PinnedSnapshotParsedProjection(actual,projections)?',
                  '        assert http.ClientStubCtrl.request_count()==1 && http.ClientStubCtrl.open_body_count()==0',
                  '        let request=http.ClientStubCtrl.requests()[0]',
                  '        assert request.headers.get("X-Stainless-Helper-Method")==.Some("chat.completions.parse")',
                  '        let .Json {data}=request.body else{assert false;return}',
                  '        let observed=std.json.decode<std.json.Value>(data)?',
                  '        assert PinnedSnapshotContains(observed,std.json.decode<std.json.Value>(std.json.encode(params))?)']
        if r['responseFormatName']:
            lines += [f'        let format=observed.get("response_format")?.get("json_schema")?',
                      f'        assert format.get("name")? is .Str {{value:{Literal(r["responseFormatName"])}}}',
                      '        assert format.get("strict")? is .Bool {value:true}',
                      f'        assert CommonPinnedValueEqual(format.get("schema")?,std.json.decode<std.json.Value>({Body(r["responseSchema"])})?)']
        else:
            lines += ['        assert observed.get_view("response_format").is_none()']
        if r['tools']:
            lines += ['        let .Some(tools)=params.tools else{assert false;return}','        assert tools.len()=='+str(len(r['tools'])),
                      '        let parsed=actual.choices[0].functionCalls','        assert parsed.len()=='+str(len(r['tools'])), '        let observedTools=observed.get("tools")?']
            for i,x in enumerate(r['tools']):
                tt=x['nativeType'];nm=x['name']
                lines += [f'        assert parsed[{i}].call.function.name=={Literal(nm)}',
                          f'        let function{i}=observedTools.at({i})?.get("function")?',
                          f'        assert function{i}.get("strict")? is .Bool {{value:true}}',
                          f'        assert CommonPinnedValueEqual(function{i}.get("parameters")?,std.json.decode<std.json.Value>({Body(x["schema"])})?)',
                          f'        let .Some(tool{i})=parsed[{i}].DecodeArguments<{tt}>(0)? else{{assert false;return}}',
                          f'        let expected{i}=std.json.decode<std.json.Value>(parsed[{i}].call.function.arguments)?',
                          f'        assert PinnedSnapshotContains(std.json.decode<std.json.Value>(std.json.encode(tool{i}))?,expected{i})']
        lines += ['    }','}','']
    return '\n'.join(lines)

def Main():
    p=argparse.ArgumentParser();p.add_argument('--upstream-archive',type=Path,required=True);p.add_argument('--repo',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args()
    if hashlib.sha256(a.upstream_archive.read_bytes()).hexdigest()!=SHA:raise ValueError('Wrong pinned archive')
    with tarfile.open(a.upstream_archive,'r:gz') as t: rows=Parse(t.extractfile('openai-python-'+PIN+'/'+FILE).read())
    outputs={'tests/PinnedChatCompletionSnapshots.blood':Render(rows),'docs/PinnedChatCompletionSnapshotInventory.json':json.dumps({'reference':PIN,'archiveSha256':SHA,'rows':rows},indent=2,sort_keys=True,ensure_ascii=True)+'\n'}
    for rel,content in outputs.items():
        q=a.repo/rel
        if a.check:assert q.read_bytes()==content.encode(),rel
        else:q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(content.encode())
    print('Exact recorded completion fixtures',len(rows))

if __name__=='__main__':Main()
