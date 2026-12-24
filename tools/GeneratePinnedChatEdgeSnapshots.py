# Source-pinned recorded max-token and raw state-helper cases; no upstream execution.
from __future__ import annotations
import argparse, ast, hashlib, json, tarfile
from pathlib import Path
from GeneratePinnedChatCompletionSnapshots import PIN,SHA,Literal,Body,LOCATION,RecordedRepr
from GeneratePinnedChatStreamingSnapshots import Compute

FILE='tests/lib/chat/test_completions_streaming.py'
COMPLETIONS='tests/lib/chat/test_completions.py'

def ReadCall(node,suffix):
    calls=[x for x in ast.walk(node) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and ast.unparse(x.func).endswith(suffix)]
    assert len(calls)==1,(node.name,suffix)
    return calls[0]

def ReadParameters(call):
    params={}
    for keyword in call.keywords:
        if keyword.arg=='response_format':assert ast.unparse(keyword.value)=='Location';continue
        params[keyword.arg]=ast.literal_eval(keyword.value)
    return params

def ReadRows(archive):
    root='openai-python-'+PIN+'/'
    streamTree=ast.parse(archive.extractfile(root+FILE).read())
    completionTree=ast.parse(archive.extractfile(root+COMPLETIONS).read())
    rows=[]
    for node in streamTree.body:
        if not isinstance(node,ast.FunctionDef) or node.name not in ('test_parse_max_tokens_reached','test_chat_completion_state_helper'):continue
        isLength=node.name=='test_parse_max_tokens_reached'
        params=ReadParameters(ReadCall(node,'.chat.completions.stream' if isLength else '.chat.completions.create'))
        params['stream']=True
        external=[x.args[0].value for x in ast.walk(node) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='external']
        assert len(external)==1
        paths=[p for p in archive.getnames() if p.startswith(root+'.inline-snapshot/external/'+external[0].split('*')[0]) and p.endswith('.bin')]
        assert len(paths)==1
        wire=archive.extractfile(paths[0]).read();digest=hashlib.sha256(wire).hexdigest();assert Path(paths[0]).stem==digest
        payloads=[x.removeprefix('data: ') for x in wire.decode().splitlines() if x.startswith('data: ')]
        assert payloads[-1]=='[DONE]'
        chunks=[json.loads(x) for x in payloads[:-1]]
        row={'upstream':FILE+'::'+node.name,'sourceLine':node.lineno,'snapshot':paths[0].removeprefix(root),'snapshotSha256':digest,'request':params,'wire':wire.decode(),'chunks':chunks,'length':isLength}
        if isLength:
            assert any(c['finish_reason']=='length' for chunk in chunks for c in chunk['choices'])
            assert any(isinstance(x,ast.Call) and ast.unparse(x.func)=='pytest.raises' and ast.unparse(x.args[0])=='openai.LengthFinishReasonError' for x in ast.walk(node))
            row['label']='PinnedChatExactStreamLengthError'
        else:
            _,final,_=Compute(wire.decode(),set(),False)
            projection,events,selectors=RecordedRepr(node);assert not events
            row.update(label='PinnedChatExactRawStateHelper',expected=final,parsedProjections=projection,reprSources=selectors)
        rows.append(row)
    node=next(x for x in completionTree.body if isinstance(x,ast.FunctionDef) and x.name=='test_parse_non_strict_tools')
    params=ReadParameters(ReadCall(node,'.chat.completions.parse'))
    assert params['tools'][0]['function']['name']=='get_weather' and 'strict' not in params['tools'][0]['function']
    rows.append(dict(upstream=COMPLETIONS+'::'+node.name,sourceLine=node.lineno,label='PinnedChatExactNonStrictPreflight',request=params))
    assert len(rows)==3
    return rows

def Render(rows):
    lines=['namespace openai','','// Exact source-recorded error and standalone typed state scenarios.','']
    for row in rows:
        lines.append(f'test "{row["label"]}" {{')
        if 'wire' not in row:
            lines += [f'    let params=std.json.decode<CommonTypedCompletionCreateParamsNonStreaming>({Body(row["request"])})?',
                      '    provide {http.Client.Stub(http.ClientStubConfig.empty())} {',
                      '        assert (try {let _=CreateParsedTypedChatCompletion<std.json.Value>(PinnedSnapshotConfig(),params)?;false} catch {TypedChatParseError.InvalidTools=>true,_=>?})',
                      '        assert http.ClientStubCtrl.request_count()==0 && http.ClientStubCtrl.open_body_count()==0','    }','}','']
            continue
        lines += [f'    let params=std.json.decode<CommonTypedCompletionCreateParamsStreaming>({Body(row["request"])})?',f'    let wire={Literal(row["wire"])}']
        if row['length']:
            lines += [f'    let format=ChatStrictResponseSchema {{name:"Location",schema:std.json.decode<std.json.Value>({Body(LOCATION)})?}}',
                      '    let plan=PrepareParsedTypedChatStream<PinnedSnapshotLocation>(params,.Some(format))?',
                      '    provide {http.Client.Stub(CommonPinnedStub(.Post,"https://example.test/v1/chat/completions",wire,"text/event-stream")?)} {',
                      '        {','            let reader=plan.OpenPull(PinnedSnapshotConfig())?','            defer reader.Close()',
                      '            assert (try {let _=reader.GetFinalCompletion()?;false} catch {TypedChatParseError.Length {choiceIndex:0,..}=>true,_=>?})',
                      '            assert reader.State()==.Failed','        }','        assert http.ClientStubCtrl.request_count()==1 && http.ClientStubCtrl.open_body_count()==0',
                      '        let request=http.ClientStubCtrl.requests()[0]','        assert request.headers.get("X-Stainless-Helper-Method")==.Some("chat.completions.stream")',
                      '        let .Json {data}=request.body else{assert false;return}',
                      '        assert CommonPinnedValueEqual(std.json.decode<std.json.Value>(data)?.get("max_tokens")?,std.json.decode<std.json.Value>("1")?)','    }','}','']
        else:
            lines += [f'    let chunks=std.json.decode<Vec<std.json.Value>>({Body(row["chunks"])})?',f'    let expected={Body(row["expected"])}',
                      f'    let projections=std.json.decode<Vec<PinnedParsedChoiceExpected>>({Body(row["parsedProjections"])})?',
                      '    let plan=PrepareTypedChatStream(params)',
                      '    provide {http.Client.Stub(CommonPinnedStub(.Post,"https://example.test/v1/chat/completions",wire,"text/event-stream")?)} {',
                      '        {','            let reader=OpenPreparedTypedChatPullStream(plan,PinnedSnapshotConfig())?','            defer reader.Close()',
                      '            let collector=NewTypedChatParsedStream<std.json.Value>(TypedChatParsePolicy {})?','            let offset:u64=0',
                      '            loop {','                let .Some(chunk)=reader.NextEnvelope()? else{break}',
                      '                assert offset<chunks.len() && CommonPinnedValueEqual(chunk.raw,chunks[offset])',
                      '                let events=collector.Accept(chunk.chunk)?','                assert !events.is_empty() && events[0] is .Chunk {..}','                offset+=1','            }',
                      '            assert reader.State()==.Done && offset==chunks.len()','            let final=collector.Finish()?',
                      '            assert PinnedSnapshotPortableResultWithTools(final,expected,false,[])?','            assert PinnedSnapshotParsedProjection(final,projections)?','        }',
                      '        assert http.ClientStubCtrl.request_count()==1 && http.ClientStubCtrl.open_body_count()==0',
                      '        let request=http.ClientStubCtrl.requests()[0]','        assert request.headers.get("X-Stainless-Helper-Method").is_none()',
                      '        let .Json {data}=request.body else{assert false;return}','        assert CommonPinnedValueEqual(std.json.decode<std.json.Value>(data)?,std.json.decode<std.json.Value>(std.json.encode(params))?)','    }','}','']
    return '\n'.join(lines)

def Main():
    parser=argparse.ArgumentParser();parser.add_argument('--upstream-archive',type=Path,required=True);parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    if hashlib.sha256(args.upstream_archive.read_bytes()).hexdigest()!=SHA:raise ValueError('Wrong pinned archive')
    with tarfile.open(args.upstream_archive,'r:gz') as archive:rows=ReadRows(archive)
    files={'tests/PinnedChatEdgeSnapshots.blood':Render(rows),'docs/PinnedChatEdgeSnapshotInventory.json':json.dumps({'reference':PIN,'archiveSha256':SHA,'rows':[{k:v for k,v in row.items() if k not in ('wire','chunks')} for row in rows]},indent=2,sort_keys=True,ensure_ascii=True)+'\n'}
    for relative,content in files.items():
        path=args.repo/relative
        if args.check:assert path.read_bytes()==content.encode(),relative
        else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(content.encode())
    print('Exact pinned Chat edge cases',len(rows))
if __name__=='__main__':Main()
