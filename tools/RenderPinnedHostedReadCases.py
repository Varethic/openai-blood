#!/usr/bin/env python3
"""Extract pinned literal test matrices and synthetic reply values, never execute upstream."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

SOURCE="tests/lib/test_responses_tool_runner.py"
SHA="92c58a9174e2eed0805e45e4ce946481e8254be464ddc2aa091991231d301953"
DEFINITIONS=[
 ("test_web_search_fields_refuse_before_sibling","action","web",False,9),
 ("test_web_search_valid_native_fields_replay","action","web",True,6),
 ("test_reviewed_file_search_rejects_before_effects","results","file",False,11),
 ("test_reviewed_file_search_preserves_optional_results","results","file",True,5),
 ("test_reviewed_automatic_compaction_rejects_invalid_output","item","compaction",False,4),
]


def Render(root):
    content=(root/SOURCE).read_bytes()
    assert hashlib.sha256(content).hexdigest()==SHA
    module=ast.parse(content)
    fn={node.name:node for node in module.body if isinstance(node,ast.AsyncFunctionDef)}
    params=ast.literal_eval(next(n.value for n in module.body if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id=="PARAMS"))
    final=next(n.value for n in module.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="FINAL")
    assert isinstance(final,ast.Call) and ast.unparse(final.func)=="resp"
    finalReply={"id":ast.literal_eval(final.args[1]),"object":"response","created_at":0,"model":"","status":"completed","output":ast.literal_eval(final.args[0])}
    function={"id":"fc_one","type":"function_call","call_id":"one","status":"completed","name":"record","arguments":json.dumps({"text":"effect"})}
    groups=[]
    for name,axis,kind,valid,count in DEFINITIONS:
        test=fn[name]
        rows=ast.literal_eval(next(d.args[1] for d in test.decorator_list if isinstance(d,ast.Call) and ast.unparse(d.func)=="pytest.mark.parametrize" and isinstance(d.args[0],ast.Constant) and d.args[0].value==axis))
        assert len(rows)==count
        cases=[]
        for row in rows:
            if kind=="web":
                body={**params,"tools":[{"type":"web_search"}]}
                item={"id":"web","type":"web_search_call","status":"completed","action":row}
            elif kind=="file":
                body={**params,"tools":[{"type":"file_search","vector_store_ids":["fixture"]}]}
                item={"id":"search","type":"file_search_call","status":"completed","queries":[],"results":row}
            else:
                body={**params,"context_management":[{"type":"compaction"}]}
                item=row
            response={"id":"r","object":"response","created_at":0,"model":"","status":"completed","output":[function,item]}
            cases.append({"request":body,"response":response,"item":item,"valid":valid,"final":finalReply,"restore":False})
        groups.append({"source":SOURCE+"::"+name,"cases":cases})
    compact={"type":"compaction","id":"compact","encrypted_content":"opaque fixture"}
    groups.append({"source":SOURCE+"::test_reviewed_automatic_compaction_replays_and_resumes","cases":[{"request":{**params,"context_management":[{"type":"compaction"}]},"response":{"id":"r","object":"response","created_at":0,"model":"","status":"completed","output":[compact,function]},"item":compact,"valid":True,"final":finalReply,"restore":True}]})
    names=ast.literal_eval(next(d.args[1] for d in fn["test_replay_reasoning_requires_native_fields"].decorator_list if isinstance(d,ast.Call) and ast.unparse(d.func)=="pytest.mark.parametrize" and isinstance(d.args[0],ast.Constant) and d.args[0].value=="field"))
    reasoning=[]
    for field in names:
        item={"type":"reasoning","id":"","summary":[],"encrypted_content":None}
        if field in ("id","summary"):
            del item[field]
        elif field=="summary-text":
            item["summary"]=[{"type":"summary_text","text":7}]
        elif field=="content-text":
            item["content"]=[{"type":"reasoning_text","text":7}]
        else:
            item[field]=7 if field=="encrypted_content" else None
        reasoning.append({**params,"input":[{"role":"user","content":"fixture"},item]})
    valid={"type":"reasoning","id":"","summary":[{"type":"summary_text","text":""}],"content":[{"type":"reasoning_text","text":"fixture"}],"encrypted_content":None,"status":"in_progress"}
    return groups,reasoning,{**params,"input":[{"role":"user","content":"fixture"},valid]},finalReply


def Blood(groups,reasoning,valid,final):
    lines=["namespace openai","","// Exact literal parameter groups; both direct and native-task lanes."]
    def Quote(value):
        text=json.dumps(value,separators=(",",":"),ensure_ascii=False)
        assert '"#' not in text
        return f'r#"{text}"#'
    for group in groups:
        name="PinnedHostedRead"+''.join(word.title() for word in group["source"].split("::")[-1].removeprefix("test_").split("_"))
        lines.extend([f'test "{name}" {{','    provide {http.Client.Stub(http.ClientStubConfig.empty()),std.tasks.Tasks=std.tasks.PoolTasks}{',f'        RunPinnedHostedRead({Quote(group["cases"])})?','    }',"}",""])
    lines.extend(['test "PinnedHostedReadReasoningHistoryRejectsMalformedAndPreservesNativeFields" {','    provide {http.Client.Stub(http.ClientStubConfig.empty()),std.tasks.Tasks=std.tasks.PoolTasks}{',f'        RunPinnedReasoningHistory({Quote(reasoning)},{Quote(valid)},{Quote(final)})?','    }',"}",""])
    return "\n".join(lines).encode()


def Main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--upstream",required=True,type=Path)
    ap.add_argument("--out",required=True,type=Path)
    ap.add_argument("--check",action="store_true")
    args=ap.parse_args()
    vectors=Render(args.upstream)
    result=Blood(*vectors)
    if args.check:
        assert args.out.read_bytes()==result
    else:
        args.out.write_bytes(result)
    print("Exact hosted read matrices:",len(vectors[0]),"groups",sum(len(g["cases"]) for g in vectors[0]),"response cases; reasoning",len(vectors[1]),"invalid plus one valid literal history")


if __name__=="__main__":
    Main()
