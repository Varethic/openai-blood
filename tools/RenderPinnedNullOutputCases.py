#!/usr/bin/env python3
"""Extract literal pinned response-null-output fixture inputs. Never execute Python SDK/tests."""
import argparse
import ast
import hashlib
import itertools
import json
from pathlib import Path

SOURCE = "tests/lib/responses/test_null_output_items.py"
SHA = "3367d3551971838cc6365aa89049a7426575f6ed79b28bbf8b642e6472078250"
NAMES = (
    "test_lifecycle_response_cannot_change_identity",
    "test_stream_preserves_output_after_empty_item",
    "test_stream_reports_content_without_an_output_item",
    "test_stream_keeps_initial_output_after_empty_item",
    "test_stream_completes_with_only_empty_items",
    "test_final_output_rejects_unfinished_real_item",
    "test_unfinished_item_remains_tracked_after_nonterminal_snapshot",
    "test_completed_items_survive_intermediate_omission_for_null_fallback",
    "test_typed_lifecycle_output_and_sparse_reintroduction",
    "test_failed_stream_retains_partial_output",
    "test_low_level_stream_retains_raw_lifecycle_placeholders",
    "test_omitted_sparse_output_can_continue_directly",
    "test_unfinished_sparse_index_cannot_be_reused_after_omission",
    "test_captured_output_item_events_preserve_unknown_api_fields",
    "test_native_done_event_keeps_captured_call_after_await",
)


def ReadValue(node, env):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, (ast.List, ast.Tuple)):
        result = []
        for member in node.elts:
            if isinstance(member, ast.Starred):
                result.extend(ReadValue(member.value, env))
            else:
                result.append(ReadValue(member, env))
        return result
    if isinstance(node, ast.Dict):
        result = {}
        for key, member in zip(node.keys, node.values):
            if key is None:
                result.update(ReadValue(member, env))
            else:
                result[ReadValue(key, env)] = ReadValue(member, env)
        return result
    if isinstance(node, ast.IfExp):
        return ReadValue(node.body if ReadValue(node.test, env) else node.orelse, env)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return ReadValue(node.left, env) + ReadValue(node.right, env)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not ReadValue(node.operand, env)
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        lhs, rhs = ReadValue(node.left, env), ReadValue(node.comparators[0], env)
        if isinstance(node.ops[0], ast.Eq):
            return lhs == rhs
        if isinstance(node.ops[0], ast.NotEq):
            return lhs != rhs
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id == "construct_type_unchecked":
            return ReadValue(next(kw.value for kw in node.keywords if kw.arg == "value"), env)
        if isinstance(node.func, ast.Subscript) and isinstance(node.func.value, ast.Name) and node.func.value.id == "dict":
            assert not node.args
            return {kw.arg: ReadValue(kw.value, env) for kw in node.keywords}
        if isinstance(node.func, ast.Attribute) and node.func.attr == "removeprefix":
            assert len(node.args) == 1 and not node.keywords
            return ReadValue(node.func.value, env).removeprefix(ReadValue(node.args[0], env))
    raise ValueError(f"unsupported literal expression {ast.dump(node)}")


def Assign(target, obj, env):
    if isinstance(target, ast.Name):
        env[target.id] = obj
    elif isinstance(target, ast.Subscript) and isinstance(target.value, ast.Name):
        env[target.value.id][ReadValue(target.slice, env)] = obj
    else:
        raise ValueError(f"unsupported assignment {ast.dump(target)}")


class Captured(Exception):
    def __init__(self, events):
        self.events = events


def ConsumeCall(node, env):
    if isinstance(node, ast.Await):
        node = node.value
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "_consume":
        raise Captured(ReadValue(node.args[1], env))


def Statements(nodes, env):
    for node in nodes:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            ConsumeCall(node.value, env)
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            assert len(targets) == 1
            target = targets[0]
            if isinstance(target, ast.Name) and target.id == "body":
                raise Captured(env["events"])
            Assign(target, ReadValue(node.value, env), env)
            if isinstance(target, ast.Name) and target.id == "wire":
                raise Captured(env["wire"])
        elif isinstance(node, ast.If):
            Statements(node.body if ReadValue(node.test, env) else node.orelse, env)
        elif isinstance(node, ast.For):
            for member in ReadValue(node.iter, env):
                Assign(node.target, member, env)
                Statements(node.body, env)
        elif isinstance(node, ast.With):
            assert len(node.items) == 1
            context = node.items[0].context_expr
            assert isinstance(context, ast.Call) and ast.unparse(context.func) == "pytest.raises"
            Statements(node.body, env)
        elif isinstance(node, ast.Delete):
            assert len(node.targets) == 1
            target = node.targets[0]
            assert isinstance(target, ast.Subscript) and isinstance(target.value, ast.Name)
            del env[target.value.id][ReadValue(target.slice, env)]
        elif isinstance(node, ast.Expr):
            ConsumeCall(node.value, env)
            call = node.value
            assert isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
            assert isinstance(call.func.value, ast.Name) and call.func.attr in ("append", "extend")
            assert len(call.args) == 1 and not call.keywords
            target = env[call.func.value.id]
            member = ReadValue(call.args[0], env)
            if call.func.attr == "append":
                target.append(member)
            else:
                target.extend(member)
        elif isinstance(node, ast.ClassDef) and node.name == "MutableDoneEvent":
            continue  # Only the literal wire constructor values are extracted.
        else:
            raise ValueError(f"unsupported statement {ast.dump(node)}")


def ExtractCases(function):
    axes = []
    for dec in function.decorator_list:
        assert isinstance(dec, ast.Call) and ast.unparse(dec.func) == "pytest.mark.parametrize"
        names = ast.literal_eval(dec.args[0])
        names = names.split(",") if isinstance(names, str) else names
        names = [name.strip() for name in names]
        if names == ["sync"]:
            assert ast.literal_eval(dec.args[1]) == [True, False]
            continue
        axis = []
        for entry in ast.literal_eval(dec.args[1]):
            entry = (entry,) if len(names) == 1 else entry
            axis.append(dict(zip(names, entry, strict=True)))
        axes.append(axis)
    for combination in itertools.product(*axes):
        params = {key: item for row in combination for key, item in row.items()}
        env = dict(params)
        try:
            Statements(function.body, env)
        except Captured as result:
            frames = [{**event, "sequence_number": index} for index, event in enumerate(result.events)]
            yield params, frames
        else:
            raise ValueError(f"{function.name}: did not capture source events")


def Render(root):
    source = (root / SOURCE).read_bytes()
    assert hashlib.sha256(source).hexdigest() == SHA
    functions = {node.name: node for node in ast.parse(source).body if isinstance(node, ast.AsyncFunctionDef)}
    assert set(functions) - {"_consume"} == set(NAMES)
    output = []
    for name in NAMES:
        rows = [{"parameters": params, "frames": frames} for params, frames in ExtractCases(functions[name])]
        output.append({"source": SOURCE + "::" + name, "line": functions[name].lineno, "cases": rows})
    assert [len(item["cases"]) for item in output] == [8,12,4,1,6,4,4,3,2,8,1,2,1,1,1]
    return output


# The expectations below are independently transcribed from assertions in the pinned test definitions.
# They do not derive expected behavior from the SDK or from the observed response.
def ExpectedCase(name, params, frames):
    result = dict(frames=frames, invalid="", index=0, count=len(frames), text=[], args=[], kinds=[], ids=[], outputText="", outputArgs="", lifecycle=[], end="completed", mode="visible")
    if name == "test_lifecycle_response_cannot_change_identity":
        result.update(invalid="identity", count=3)
    elif name == "test_stream_preserves_output_after_empty_item":
        result.update(count=len(frames)-2, text=['{"answer":', '{"answer":4}'], args=['{"answer":', '{"answer":4}'], kinds=["message","function_call"], ids=["msg_test","fc_test"], outputText='{"answer":4}', outputArgs='{"answer":4}', index=params["index"])
    elif name == "test_stream_reports_content_without_an_output_item":
        result.update(invalid="missing", count=1)
    elif name == "test_stream_keeps_initial_output_after_empty_item":
        # The source asserts the delta snapshot "hello"; the later done item authoritatively has empty text.
        result.update(count=4, text=["hello"], kinds=["message"], ids=["msg_test"], outputText="")
    elif name == "test_stream_completes_with_only_empty_items":
        result.update(count=len(frames)-int(params["empty_added_event"]))
    elif name == "test_final_output_rejects_unfinished_real_item":
        result.update(invalid="unfinished", index=params["index"], count=4)
    elif name == "test_unfinished_item_remains_tracked_after_nonterminal_snapshot":
        if params["terminal"] == "complete":
            result.update(kinds=["message","function_call"], ids=["msg_test","fc_test"], outputText="done", outputArgs="{}")
        else:
            result.update(invalid="unfinished", index=99, count=4)
    elif name == "test_completed_items_survive_intermediate_omission_for_null_fallback":
        omitted = params["terminal"] == "authoritative-omission"
        result.update(kinds=["message"] if omitted else ["message","function_call"], ids=["msg_test"] if omitted else ["msg_test","fc_test"], outputText="done", outputArgs="" if omitted else "{}")
    elif name == "test_typed_lifecycle_output_and_sparse_reintroduction":
        result.update(kinds=["function_call"], ids=["fc_test"], args=["{}"], outputArgs="{}", lifecycle=[[],[],[],[],[],[],["function_call"],["function_call"]])
    elif name == "test_failed_stream_retains_partial_output":
        output = params["output"]
        kinds = [] if output == "empty" else ["function_call"] if output == "provided" else ["message","function_call"]
        result.update(kinds=kinds, ids=[{"message":"msg_test","function_call":"fc_test"}[kind] for kind in kinds], text=["partial"], args=["{}"], outputText="partial" if "message" in kinds else "", outputArgs="{}" if "function_call" in kinds else "", end=params["terminal_type"].removeprefix("response."))
    elif name == "test_low_level_stream_retains_raw_lifecycle_placeholders":
        result.update(mode="raw")
    elif name == "test_omitted_sparse_output_can_continue_directly":
        result.update(kinds=["function_call"], ids=["fc_test"], args=["{}"] if params["with_delta"] else [], outputArgs="{}", lifecycle=[[],[],["function_call"]])
    elif name == "test_unfinished_sparse_index_cannot_be_reused_after_omission":
        result.update(invalid="duplicate", index=99, count=3)
    elif name == "test_captured_output_item_events_preserve_unknown_api_fields":
        result.update(kinds=["function_call"], ids=["fc_test"], outputArgs="{}", mode="unknown")
    elif name == "test_native_done_event_keeps_captured_call_after_await":
        result.update(kinds=["function_call"], ids=["fc_one"], outputArgs='{"value":"original"}', mode="retain")
    else:
        raise ValueError(name)
    return result


def BloodSource(output):
    lines=["namespace openai", "", "// Generated from pinned literal frame source and explicit assertion transcription."]
    for group in output:
        name=group["source"].split("::")[-1]
        test="PinnedNullOutput" + "".join(word.title() for word in name.removeprefix("test_").split("_"))
        cases=[ExpectedCase(name, row["parameters"], row["frames"]) for row in group["cases"]]
        wire=json.dumps(cases,ensure_ascii=False,separators=(",",":"))
        assert '"#' not in wire
        lines.extend([f'test "{test}" {{', '    provide {http.Client.Stub(http.ClientStubConfig.empty().with_chunk_size(7)),std.tasks.Tasks=std.tasks.PoolTasks,std.sys.Clock.Live}{', f'        let cases=DecodePinnedVisibleCases(r#"{wire}"#)?', '        RunPinnedVisibleCases(cases)?', '    }', '}', ''])
    return "\n".join(lines).encode()

def Main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--blood", type=Path)
    opts = parser.parse_args()
    output = Render(opts.upstream)
    encoded = (json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    if opts.check:
        assert opts.out.read_bytes() == encoded
    else:
        opts.out.write_bytes(encoded)
    if opts.blood:
        native=BloodSource(output)
        if opts.check:
            assert opts.blood.read_bytes()==native
        else:
            opts.blood.write_bytes(native)
    print(f"Verified {len(output)} pinned source definitions, {sum(len(item['cases']) for item in output)} distinct literal frame sequences")


if __name__ == "__main__":
    Main()
