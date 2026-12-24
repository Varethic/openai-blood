"""Offline extraction of public source-pinned Chat SSE snapshots.
The small independent accumulator below computes expected portable fields and
checks the source's literal event list. It never imports or executes openai-python.
"""
from __future__ import annotations
import argparse, ast, hashlib, json, tarfile
from pathlib import Path
from GeneratePinnedChatCompletionSnapshots import PIN,SHA,Literal,Body,Compact,LOCATION,WEATHER,STOCK,RecordedRepr,ValidateToolCalls

FILE='tests/lib/chat/test_completions_streaming.py'
SHAPES={
 'test_parse_nothing':('std.json.Value',None,None,[]),
 'test_parse_pydantic_model':('PinnedSnapshotLocation','Location',LOCATION,[]),
 'test_parse_pydantic_model_multiple_choices':('PinnedSnapshotLocation','Location',LOCATION,[]),
 'test_parse_pydantic_model_refusal':('PinnedSnapshotLocation','Location',LOCATION,[]),
 'test_content_logprobs_events':('std.json.Value',None,None,[]),
 'test_refusal_logprobs_events':('PinnedSnapshotLocation','Location',LOCATION,[]),
 'test_parse_pydantic_tool':('std.json.Value',None,None,[('GetWeatherArgs',WEATHER,None,'PinnedSnapshotWeather')]),
 'test_parse_multiple_pydantic_tools':('std.json.Value',None,None,[('GetWeatherArgs',WEATHER,'Get the temperature for the given country/city combo','PinnedSnapshotWeather'),('get_stock_price',STOCK,'Fetch the latest price for a given ticker','PinnedSnapshotStock')]),
 'test_parse_strict_tools':('std.json.Value',None,None,[]),
 'test_non_pydantic_response_format':('std.json.Value',None,None,[]),
 'test_allows_non_strict_tools_but_no_parsing':('std.json.Value',None,None,[]),
}

def Compute(wire,strict,parseContent):
    lines=wire.splitlines(); payloads=[x.removeprefix('data: ') for x in lines if x.startswith('data: ')]
    assert payloads[-1]=='[DONE]' and not any(x=='[DONE]' for x in payloads[:-1])
    chunks=[json.loads(x) for x in payloads[:-1]]
    choices={};completed=set();active={};events=[]
    def Add(kind,idx,**kwargs):events.append(dict(kind=kind,choice=idx,**kwargs))
    def Done(choice,idx,tool=None):
        msg=choice['message']; finish=choice['finish_reason']
        for field in ['content','refusal']:
            key=(idx,field)
            if key not in completed and (msg[field] if field=='content' else msg[field] is not None):
                Add(field+'.done',idx,text=msg[field],**({'parsed':json.loads(msg[field]) if parseContent and msg['refusal'] is None else None} if field=='content' else {}));completed.add(key)
        for field in ['content','refusal']:
            key=(idx,'logprobs.'+field)
            probs=choice['logprobs']
            if key not in completed and probs and probs[field] is not None:
                Add('logprobs.'+field+'.done',idx,values=probs[field].copy());completed.add(key)
        if tool is not None and (idx,'tool',tool) not in completed:
            f=msg['tool_calls'][tool]['function']; Add('tool_calls.function.arguments.done',idx,tool=tool,name=f['name'],arguments=f['arguments'],parsed=json.loads(f['arguments']) if f['name'] in strict else None);completed.add((idx,'tool',tool))
    for c in chunks:
        events.append({'kind':'chunk','raw':c})
        for ch in c['choices']:
            idx=ch['index'];d=ch['delta']
            dst=choices.setdefault(idx,{'index':idx,'finish_reason':None,'logprobs':None,'message':{'role':'assistant','content':None,'refusal':None}})
            msg=dst['message']
            if ch['finish_reason'] is not None:dst['finish_reason']=ch['finish_reason']
            for f in ['content','refusal']:
                if d.get(f) is not None:
                    msg[f]=(msg[f] or '')+d[f];Add(f+'.delta',idx,delta=d[f],snapshot=msg[f])
            for f in d.get('tool_calls') or []:
                tools=msg.setdefault('tool_calls',[]);tid=f['index']
                while len(tools)<=tid:tools.append({'function':{}})
                t=tools[tid]
                for key in ['id','type']:
                    if f.get(key) is not None:t[key]=f[key]
                args=f.get('function') or {}; fn=t['function']
                for key in ['name','arguments']:
                    if args.get(key) is not None:fn[key]=fn.get(key,'')+args[key]
                Add('tool_calls.function.arguments.delta',idx,tool=tid,name=fn['name'],arguments=fn.get('arguments',''),delta=args.get('arguments',''))
            for f in ['content','refusal']:
                probs=(ch.get('logprobs') or {}).get(f)
                if probs is not None:
                    if dst['logprobs'] is None:dst['logprobs']={'content':None,'refusal':None}
                    if dst['logprobs'][f] is None:dst['logprobs'][f]=[]
                    dst['logprobs'][f].extend(probs)
                    if probs:Add('logprobs.'+f+'.delta',idx,values=probs,snapshot=dst['logprobs'][f].copy())
            # Match the pinned source's end-before-tool-transition event order.
            if dst['finish_reason']:Done(dst,idx,active.get(idx))
            for t in d.get('tool_calls') or []:
                if active.get(idx)!=t['index']:Done(dst,idx,active.get(idx))
                active[idx]=t['index']
    tail=chunks[-1];result={k:tail[k] for k in ['id','model','created','usage','system_fingerprint'] if k in tail}; result['object']='chat.completion';result['choices']=[v for _,v in sorted(choices.items())]
    assert all(c['finish_reason'] is not None for c in result['choices'])
    return chunks,result,events

def ReadRows(t):
    root='openai-python-'+PIN+'/'
    tree=ast.parse(t.extractfile(root+FILE).read()); names=t.getnames(); rows=[]
    for n in tree.body:
        if not isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) or n.name not in SHAPES:continue
        typ,schemaName,schema,tools=SHAPES[n.name]
        calls=[c for c in ast.walk(n) if isinstance(c,ast.Call) and isinstance(c.func,ast.Attribute) and ast.unparse(c.func).endswith('.chat.completions.stream')]
        ext=[c.args[0].value for c in ast.walk(n) if isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id=='external']
        assert len(calls)==len(ext)==1,(n.name,calls,ext)
        prefix=ext[0].split('*')[0]; path=[s for s in names if s.startswith(root+'.inline-snapshot/external/'+prefix) and s.endswith('.bin')];assert len(path)==1
        raw=t.extractfile(path[0]).read(); digest=hashlib.sha256(raw).hexdigest();assert Path(path[0]).stem==digest
        params={'stream':True}
        for kw in calls[0].keywords:
            if kw.arg=='response_format' and schemaName:assert ast.unparse(kw.value)==schemaName;continue
            if kw.arg=='tools' and tools:ValidateToolCalls(n,kw.value,tools);continue
            params[kw.arg]=ast.literal_eval(kw.value)
        strict={x[0] for x in tools} | {x['function']['name'] for x in params.get('tools',[]) if x.get('type')=='function' and x['function'].get('strict')}
        chunks,result,events=Compute(raw.decode(),strict,bool(schemaName))
        projections,sourceEvents,selectors=RecordedRepr(n)
        assert [x['index'] for x in projections]==[x['index'] for x in result['choices']]
        # Compare actual repr-derived event fields independently with the wire accumulator.
        for event in sourceEvents:
            if event['kind']=='sourceEventTypes':
                assert [x['kind'] for x in events if x['kind'].startswith('logprobs.')]==event['types'],n.name
            else:
                assert any(all(x.get(k)==v for k,v in event.items()) for x in events),(n.name,event)
        # A literal list of event types is an independent source expectation.
        for x in ast.walk(n):
            if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='snapshot' and x.args and isinstance(x.args[0],ast.List):
                v=ast.literal_eval(x.args[0]);assert [e['kind'] for e in events]==v,(n.name,'source event list disagrees')
        rows.append({'upstream':FILE+'::'+n.name,'line':n.lineno,'label':'PinnedChatStreamSnapshot'+''.join(x.capitalize() for x in n.name.removeprefix('test_').split('_')),'snapshot':path[0].removeprefix(root),'snapshotSha256':digest,'wire':raw.decode(),'nativeType':typ,'request':params,'responseFormatName':schemaName,'responseSchema':schema,'tools':[dict(name=a,schema=b,description=c,nativeType=d) for a,b,c,d in tools],'strictNames':sorted(strict),'expectedCompletion':result,'expectedEvents':events,'chunkCount':len(chunks),'parsedProjections':projections,'reprSources':selectors,'reprEventExpectations':sourceEvents})
    assert len(rows)==len(SHAPES)
    return rows

def Render(rows):
    lines=['namespace openai','','// Exact source-recorded SSE byte streams and independent expected portable events.','']
    for r in rows:
        typ=r['nativeType']; fmt='.None'
        lines += [f'test "{r["label"]}" {{',f'    let params=std.json.decode<CommonTypedCompletionCreateParamsStreaming>({Body(r["request"])})?']
        if r['tools']:
            ts=[]
            for x in r['tools']:
                d='.None' if x['description'] is None else f'.Some({Literal(x["description"])})'
                ts.append(f'BuildStrictTypedChatTool({Literal(x["name"])},std.json.decode<std.json.Value>({Body(x["schema"])})?,{d})?')
            lines.append('    params.tools=.Some(['+','.join(ts)+'])')
        if r['responseFormatName']:
            fmt=f'.Some(ChatStrictResponseSchema {{name:{Literal(r["responseFormatName"])},schema:std.json.decode<std.json.Value>({Body(r["responseSchema"])})?}})'
        lines += [f'    let plan=PrepareParsedTypedChatStream<{typ}>(params,{fmt})?',
                  f'    let wire={Literal(r["wire"])}',f'    let expected={Body(r["expectedCompletion"])}',f'    let events={Body(r["expectedEvents"])}',
                  f'    let strict=std.json.decode<Vec<str>>({Body(r["strictNames"])})?',
                  '    provide {http.Client.Stub(CommonPinnedStub(.Post,"https://example.test/v1/chat/completions",wire,"text/event-stream")?)} {',
                  f'        let projections=std.json.decode<Vec<PinnedParsedChoiceExpected>>({Body(r["parsedProjections"])})?',
                  f'        assert PinnedStreamSnapshotScenario(plan,expected,events,strict,{str(r["responseFormatName"] is not None).lower()},projections)?',
                  '        assert http.ClientStubCtrl.request_count()==1 && http.ClientStubCtrl.open_body_count()==0',
                  '        let request=http.ClientStubCtrl.requests()[0]',
                  '        assert request.headers.get("X-Stainless-Helper-Method")==.Some("chat.completions.stream")',
                  '        let .Json {data}=request.body else{assert false;return}',
                  '        let observed=std.json.decode<std.json.Value>(data)?',
                  '        assert PinnedSnapshotContains(observed,std.json.decode<std.json.Value>(std.json.encode(params))?)']
        if r['responseFormatName']:
            lines += ['        let format=observed.get("response_format")?.get("json_schema")?',f'        assert format.get("name")? is .Str {{value:{Literal(r["responseFormatName"])}}}', '        assert format.get("strict")? is .Bool {value:true}',f'        assert CommonPinnedValueEqual(format.get("schema")?,std.json.decode<std.json.Value>({Body(r["responseSchema"])})?)']
        lines += ['    }','}','']
    return '\n'.join(lines)

def Main():
    p=argparse.ArgumentParser();p.add_argument('--upstream-archive',type=Path,required=True);p.add_argument('--repo',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args()
    if hashlib.sha256(a.upstream_archive.read_bytes()).hexdigest()!=SHA:raise ValueError('Wrong pinned archive')
    with tarfile.open(a.upstream_archive,'r:gz') as t:rows=ReadRows(t)
    outputs={'tests/PinnedChatStreamingSnapshots.blood':Render(rows),'docs/PinnedChatStreamingSnapshotInventory.json':json.dumps({'reference':PIN,'archiveSha256':SHA,'rows':[{k:v for k,v in r.items() if k not in ('wire','expectedEvents')}|{'eventTypes':[e['kind'] for e in r['expectedEvents']]} for r in rows]},indent=2,sort_keys=True,ensure_ascii=True)+'\n'}
    for rel,content in outputs.items():
        q=a.repo/rel
        if a.check:assert q.read_bytes()==content.encode(),rel
        else:q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(content.encode())
    print('Exact SSE snapshots',len(rows),'chunks',sum(r['chunkCount'] for r in rows),'events',sum(len(r['expectedEvents']) for r in rows))
if __name__=='__main__':Main()
