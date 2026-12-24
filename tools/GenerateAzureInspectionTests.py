"""Generate credential-free URL/base inspection fixtures from the pinned Azure test tables."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

PIN = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"
SOURCE = "tests/lib/test_azure.py"
SourceSha = "dd0089cfe598cc3c4395f9a8a47c5b27c8ff0f654a843129c946dfa9b0aafddd"
CaseCounts = {
    "test_prepare_url_deployment_endpoint": (10, "AzurePinnedConfiguredBaseAndDeploymentEndpointsAllTenCases"),
    "test_prepare_url_nondeployment_endpoint": (14, "AzurePinnedConfiguredBaseAndNonDeploymentEndpointsAllFourteenCases"),
    "test_prepare_url_realtime": (6, "AzurePinnedRealtimeConfiguredBaseAllSixSyncSourceCases"),
    "test_prepare_url_realtime_async": (6, "AzurePinnedRealtimeConfiguredBaseAllSixAsyncSourceCases"),
}


def Literal(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def Raw(value):
    return 'r#"' + Literal(value) + '"#'


def Option(value):
    return ".None" if value is None else ".Some(" + Literal(value) + ")"


def RenderSettings(args):
    assert set(args) <= {"api_version", "api_key", "azure_endpoint", "azure_deployment", "base_url", "websocket_base_url"}
    if "base_url" in args:
        url = args["base_url"]
        origin = urlsplit(url)
        location = '.BaseUrl {url:' + Literal(url) + '}'
        trust = Option(origin.scheme + "://" + origin.netloc)
        # The Python constructor's incompatible explicit deployment is ignored by its base_url branch.
    else:
        location = '.Resource {endpoint:' + Literal(args["azure_endpoint"]) + ',deployment:' + Option(args.get("azure_deployment")) + '}'
        trust = Option(args["azure_endpoint"])
    return "AzureSettings {location:" + location + ",apiVersion:" + Literal(args["api_version"]) + ",trustedCustomOrigin:" + trust + ",defaults:AzureDefaults {websocketBaseUrl:" + Option(args.get("websocket_base_url")) + "}}"


def Generate(upstream: Path):
    path = upstream / SOURCE
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != SourceSha:
        raise ValueError("Pinned Azure fixture source differs")
    tree = ast.parse(content)
    tests = ["namespace openai", "", f"// Exact Azure builder cases from pinned openai-python {PIN} ({SourceSha}).", ""]
    mapping = []
    for name, (count, label) in CaseCounts.items():
        fn = next(n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)
        decorators = [x for x in fn.decorator_list if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr == "parametrize"]
        assert len(decorators) == 1
        rows = decorators[0].args[1].elts
        if len(rows) != count:
            raise ValueError("Unexpected pinned case count")
        tests += [f'test "{label}" {{',"    let cases:Vec<AzurePinnedInspectionCase>=["]
        for index, row in enumerate(rows):
            client = row.elts[0]
            if ast.unparse(client.func) not in ("AzureOpenAI", "AsyncAzureOpenAI"):
                raise ValueError("Unexpected client type")
            kwargs = {k.arg: ast.literal_eval(k.value) for k in client.keywords}
            values = [ast.literal_eval(v) for v in row.elts[1:]]
            settings = RenderSettings(kwargs)
            if "realtime" in name:
                base, body, expected = values
                rest = ',realtimeModel:' + Option(body["model"])
            else:
                base, api, body, expected = values
                rest = ',path:' + Literal(api) + ',body:' + Raw(body)
            tests.append('        AzurePinnedInspectionCase {settings:' + settings + ',expectedBase:' + Literal(base) + ',expectedUrl:' + Literal(expected) + rest + '},')
            # Inputs are public pinned synthetic case values, not any live credential.
            safeInput = {k:v for k,v in kwargs.items() if k != "api_key"}
            mapping.append({"upstream": SOURCE + "::" + name, "case": index, "client": ast.unparse(client.func), "settings": safeInput, "expectedBase": base, "expectedUrl": expected, "bloodTest": label})
        tests += ["    ]", "    provide {std.tasks.Tasks=std.tasks.PoolTasks} {", "        assert AzurePinnedInspectionProbe(cases)?", "        let result=std.tasks.for_n_bounded<bool>(1,1,|_:u64|->bool {let got:Option<bool>=try AzurePinnedInspectionProbe(cases);got==.Some(true)})", "        assert result==[true]", "    }", "}", ""]
    assert len(mapping) == 36
    return "\n".join(tests), mapping


def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mapping", type=Path, required=True)
    args=parser.parse_args()
    tests,mapping=Generate(args.upstream)
    args.output.write_text(tests, encoding="utf-8", newline="\n")
    args.mapping.write_text(json.dumps(mapping, indent=2)+"\n", encoding="utf-8", newline="\n")

if __name__ == "__main__":
    Main()
