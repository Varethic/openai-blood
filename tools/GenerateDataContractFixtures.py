#!/usr/bin/env python3
# Generate synthetic minimum-wire fixtures for every prepared data operation.
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def RenderJson(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True)


def Fixture(rules, index, seen=(), includeOptional=False):
    rule = rules[index]
    kind = rule["kind"]
    childSeen = (*seen, index)
    if len(childSeen) > 48:
        raise ValueError("Fixture recursion exceeds 48 node visits")
    if kind == "reference":
        return Fixture(rules,rule["child"],childSeen,includeOptional)
    if kind == "record":
        return {f["name"]:Fixture(rules,f["rule"],childSeen)
                for f in rule["fields"] if f["required"] or includeOptional}
    if kind == "map":
        return {"fixture-key":Fixture(rules,rule["child"],childSeen)}
    if kind == "array":
        return [] if rule["child"] in childSeen else [Fixture(rules,rule["child"],childSeen)]
    if kind == "union":
        for alternative in rule["choices"]:
            if alternative not in childSeen:
                return Fixture(rules,alternative,childSeen)
        raise ValueError("No finite union fixture")
    if kind == "literal":
        return rule["values"][0]
    return {"string":"fixture", "integer":1, "number":0.5, "boolean":True, "null":None, "any":{}}[kind]


def ReadWithin(root,relative):
    path=(root/relative).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file() or path.stat().st_size > 8 * 1024 * 1024:
        raise ValueError(f"Invalid fixture source path: {relative}")
    return path.read_text(encoding="utf-8")


def LoadSchema(root):
    source = ReadWithin(root,"src/Models/DataContractCatalog.blood")
    return json.loads(source.split('r#"')[1].rsplit('"#',1)[0])


def Render(root):
    data = LoadSchema(root)
    rules = data["rules"]
    ops = ReadWithin(root,"src/Resources/PreparedDataOperations.blood")
    rows = []
    found = set()
    header = """namespace contractroutes

// Generated synthetic route fixtures. No real provider calls or tool execution.
priv fn VerifyBoundRoute<T:std.Json>(op:openai.DataOperation<T>,name:str,verb:http.Method,path:str,payload:str) -> openai.DataModelRecord<T> needs {http.Client} fails {openai.SdkError,openai.DataContractFailure} {
    let catalog = openai.LoadPinnedDataContracts()?
    let hdr = http.ClientHeaders.new()
    try { hdr.set("x-request-id","req-contract")? } catch { e => { let _ = e; fail openai.SdkError.InvalidRequest } }
    let stub = http.StubRoute.ok(verb,.Exact {path:path.clone()},200,move hdr,std.bytes.of_str(payload))
    let (ok, result) = provide {http.Client.Stub(http.ClientStubConfig.empty().with_route(move stub))} {
        let config = openai.SdkConfig {apiKey:"offline",baseUrl:"https://example.test/v1"}
        let record = op.SendVerifiedRecord(config,catalog)?
        let ok = record.statusCode == .Some(200) && record.requestId == .Some("req-contract") && op.ContractName() == name
        ok = ok && record.wire.Encode() == payload
        ok = ok && http.ClientStubCtrl.request_count() == 1 && http.ClientStubCtrl.open_body_count() == 0
        (ok,move record)
    }
    assert ok
    move result
}
"""
    for match in re.finditer(r"(?m)^pub fn (Prepare\w+)\((.*?)\) -> .*?\{\n([\s\S]*?)^\}",ops):
        symbol,args,body = match.groups()
        path = re.search(r'let path: str = "([^"]+)"',body).group(1)
        template = re.sub(r'\$([A-Za-z0-9]+)Segment',lambda m:"{"+re.sub(r"(?<!^)(?=[A-Z])","_",m[1]).lower()+"}",path)
        verb = re.search(r"NewDataOperation<[^\n]+?>\(http.Method.(\w+),",body).group(1)
        matches = [route for route in data["routes"] if route["pathTemplate"] == template and route["method"] == verb.upper()]
        if len(matches) == 2 and symbol in {"PrepareGetCheckpointPermissions","PrepareListCheckpointPermissions"}:
            expected = ".retrieve" if symbol.startswith("PrepareGet") else ".list"
            matches = [m for m in matches if m["name"].endswith(expected)]
        if len(matches) != 1:
            raise ValueError(f"Ambiguous fixture route for {symbol}")
        route = matches[0]
        if route["name"] in found:
            raise ValueError("Duplicate operation fixture")
        found.add(route["name"])
        arguments = []
        logical = {}
        if route["requestShape"]:
            logical = Fixture(rules,data["entries"][route["requestShape"]],includeOptional=verb=="Get")
        for key in re.findall(r"\{([^}]+)\}",template):
            logical.pop(key,None)
        for arg in args.split(","):
            if not arg.strip():
                continue
            variable, typ = arg.strip().split(": ")
            if typ == "str":
                arguments.append('"fixture-id"')
            elif route["requestShape"]:
                arguments.append(f'std.json.decode<openai.{typ}>(r#"{RenderJson(logical)}"#)?')
            else:
                raise ValueError(f"Unrecognized argument {symbol}/{variable}/{typ}")
        payload = Fixture(rules,route["responseRule"])
        concretePath = re.sub(r"\{[^}]+\}","fixture-id",template)
        rows.append(f'''\ntest "Contract{symbol.removeprefix("Prepare")}" {{
    let op = openai.{symbol}({", ".join(arguments)})?
    let _ = VerifyBoundRoute(op,"{route["name"]}",.{verb},"/v1{concretePath}",r#"{RenderJson(payload)}"#)?
}}
''')
    if found != {route["name"] for route in data["routes"]}:
        raise ValueError("Fixture coverage differs from pinned contract operation names")
    return header.replace(" needs {http.Client}","") + "".join(rows)


def RenderShapes(root):
    data = LoadSchema(root)
    fixtures = []
    for name, index in data["entries"].items():
        sample = Fixture(data["rules"],index)
        rule = data["rules"][index]
        seen = set()
        while rule["kind"] == "reference":
            target = rule["child"]
            if target in seen:
                raise ValueError(f"Recursive root alias {name}")
            seen.add(target)
            rule = data["rules"][target]
        required = [f["name"] for f in rule.get("fields",[]) if f["required"]]
        missing = required[0] if required else None
        fixture = {"name":name,"valid":sample}
        if missing is not None:
            fixture["missingKey"] = missing
            fixture["missing"] = {k:v for k,v in sample.items() if k != missing}
        fixtures.append(fixture)
    schema = RenderJson(fixtures)
    if '"#' in schema:
        raise ValueError("Fixture raw string delimiter conflict")
    print(f"Shape fixtures: {len(fixtures)} valid, {sum('missing' in f for f in fixtures)} required-key negatives")
    return "namespace contractshapes\n\n@derive(std.Json)\npriv struct ShapeFixture {\n    pub name: str\n    pub valid: std.json.Value\n    pub missingKey: Option<str> = .None\n    pub missing: Option<std.json.Value> = .None\n}\n\ntest \"EveryNamedContractValidatesSyntheticShapeAndRejectsMissingRequiredMembers\" {\n    let catalog = openai.LoadPinnedDataContracts()?\n    let fixtures = std.json.decode<Vec<ShapeFixture>>(r#\"" + schema + "\"#)?\n    assert fixtures.len() == catalog.ShapeNames().len()\n    let invalidCount:u64 = 0\n    for fixture in fixtures {\n        catalog.Validate(fixture.name,fixture.valid)?\n        if fixture.missingKey is .Some(key) {\n            let .Some(malformed) = fixture.missing else { assert false; return }\n            let result = try catalog.Validate(fixture.name,malformed)\n            if result is .Err(.Rejected {issue}) {\n                assert issue.kind == .MissingField && issue.path == \"/$key\"\n            } else { assert false }\n            invalidCount += 1\n        }\n    }\n    assert invalidCount > 250\n}\n"


def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blood-sdk",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--shapes-output",type=Path,help="optional second fixture file for all named model/alias entries")
    args=parser.parse_args()
    try:
        root=args.blood_sdk.resolve(strict=True)
        outputs={args.output:Render(root).encode()}
        if args.shapes_output is not None:
            outputs[args.shapes_output]=RenderShapes(root).encode()
        if args.check:
            return 0 if all(path.read_bytes()==source for path,source in outputs.items()) else 1
        for path, source in outputs.items():
            path.write_bytes(source)
        return 0
    except (ValueError,OSError,AttributeError,KeyError) as err:
        print(f"Cannot generate route fixtures: {err}",file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(Main())
