#!/usr/bin/env python3
# Bind every exact typed request and response to its reviewed data SDK operation.
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote,urlencode

sys.dont_write_bytecode=True
from GenerateExactDataModels import Compact,FieldName,Load,ModelGenerator,ReadWithin
from GenerateDataContractFixtures import Fixture

def Snake(value):
    return re.sub(r"(?<!^)(?=[A-Z])","_",value).lower()

def QueryPairs(inputValue):
    pairs=[]
    for name,value in sorted(inputValue.items()):
        if value is None:
            continue
        if name=="metadata" and isinstance(value,dict):
            pairs.extend((f"metadata[{key}]",text)for key,text in sorted(value.items()))
        elif isinstance(value,str):
            pairs.append((name,value))
        else:
            pairs.append((name,Compact(value)))
    return pairs

def Render(root):
    catalog=Load(root)
    binding=json.loads(ReadWithin(root,"docs/DataExactBindings.json"))
    if binding["reference"]!=catalog["reference"] or binding["sourceSha256"]!=catalog["sourceSha256"]:
        raise ValueError("Exact model mapping belongs to a different pin")
    gen=ModelGenerator(catalog)
    typeMap,routeTypes=gen.Build()
    if binding["bindings"]!=typeMap or binding["routeResponses"]!=routeTypes:
        raise ValueError("Native model mapping is not reproducible")
    routes={r["name"]:r for r in catalog["routes"]}
    original=ReadWithin(root,"src/Resources/PreparedDataOperations.blood")
    source=[]
    tests=[]
    mapping=[]
    found=set()
    for match in re.finditer(r"(?m)^pub fn (Prepare\w+)\((.*?)\) -> .*?\{\n([\s\S]*?)^\}",original):
        oldName,oldArgs,body=match.groups()
        nameMatch=re.search(r', "(client\.[a-z_.]+)"\)\?',body)
        if nameMatch is None:
            raise ValueError(f"Missing pinned logical binding on {oldName}")
        operation=nameMatch[1]
        if operation not in routes or operation in found:
            raise ValueError(f"Unknown or repeated operation {operation}")
        found.add(operation)
        route=routes[operation]
        requestType=binding["bindings"].get(route["requestShape"])
        responseType=binding["routeResponses"][operation]
        requestRule=gen.entries.get(route["requestShape"])
        fields={f:(req,key)for f,req,key in requestRule[1]} if requestRule else {}
        if requestRule and requestRule[0]!="record":
            raise ValueError(f"Request contract no longer record: {operation}")
        path=re.search(r'let path: str = "([^"]+)"',body).group(1)
        verb=re.search(r'NewDataOperation<[^\n]+?>\(http.Method.(\w+),',body).group(1)
        if verb.upper()!=route["method"]:
            raise ValueError(f"Verb changed on {operation}")
        template=re.sub(r"\$([A-Za-z0-9]+)Segment",lambda m:"{"+Snake(m[1])+"}",path)
        if template!=route["pathTemplate"]:
            raise ValueError(f"Path changed on {operation}")
        beta="OpenAI-Beta" in body
        headers='[QueryParam {name:"OpenAI-Beta",value:"assistants=v2"}]' if beta else "[]"
        omitted=[]
        signature=[]
        fixtureArgs=[]
        actualArgs=[]
        segmentLines=[]
        # Python request params own a few path fields; never accept a second contradictory ID.
        for segment,var in re.findall(r'let (\w+Segment) = EncodePathSegment\((\w+)\)\?',body):
            wire=Snake(var)
            if wire in fields:
                if fields[wire]!=(True,("string",)):
                    raise ValueError(f"Path field changed type or presence: {operation}/{wire}")
                omitted.append(wire)
                segmentLines.append(f"    let {segment} = EncodePathSegment(input.{FieldName(wire)})?")
            else:
                signature.append(f"{var}:str")
                fixtureArgs.append('"fixture-id"')
                actualArgs.append(var)
                segmentLines.append(f"    let {segment} = EncodePathSegment({var})?")
        if requestType:
            signature.append(f"input:{requestType}")
            actualArgs.append("input")
        oldPaths=[line.split(": ")[0] for line in oldArgs.split(", ") if line.endswith(": str")]
        if len(oldPaths)!=len(segmentLines):
            raise ValueError(f"Path argument count mismatch: {operation}")
        omittedText=Compact(omitted)
        query="[]"
        requestBody=".None"
        extra=[]
        if requestType:
            extra.append("    let encoded = std.json.encode(input)")
            if verb=="Get":
                extra.append(f"    let query = ExactDataQuery(encoded,{omittedText})?")
                query="query"
            else:
                extra.append(f"    let body = ExactDataBody(encoded,{omittedText})?")
                requestBody=".Some(body)"
        suffix=oldName.removeprefix("Prepare")
        newName="PrepareExact"+suffix
        directName="Exact"+suffix
        args=", ".join(signature)
        transport=f'    NewDataOperation<{responseType}>(http.Method.{verb},path,{query},{requestBody},{headers},"{operation}")?'
        if operation=="client.fine_tuning.jobs.list":
            if not requestRule or "metadata" not in fields or not gen.Nullable(fields["metadata"][1]):
                raise ValueError("Pinned fine-tuning metadata query shape changed")
            transport=transport.replace("    NewDataOperation","    let op = NewDataOperation",1)+'\n    if !(input.metadata is .Missing) { op.replaceQueryRoots = ["metadata"] }\n    op'
        source.append(f"pub fn {newName}({args}) -> DataOperation<{responseType}> fails {{SdkError}} {{\n"
                      +"\n".join(segmentLines+[f'    let path:str = "{path}"']+extra+[transport])+"\n}\n")
        directArgs="config:SdkConfig"+(", "+args if args else "")
        source.append(f"pub fn {directName}({directArgs}) -> {responseType} needs {{http.Client}} fails {{SdkError}} {{\n"
                      f"    {newName}({', '.join(actualArgs)})?.Send(config)?\n}}\n")
        logical={}
        hasBody=requestType is not None and verb!="Get"
        if requestType:
            logical=Fixture(catalog["rules"],catalog["entries"][route["requestShape"]],includeOptional=verb=="Get")
            for key in omitted:
                logical[key]="fixture-id"
            if operation=="client.vector_stores.file_batches.create":
                logical["file_ids"]=["file-fixture"]
            if operation in {"client.vector_stores.create","client.vector_stores.update","client.evals.update"}:
                logical["name"]="fixture"
            fixtureArgs.append(f'std.json.decode<{gen.Qualify(requestType)}>(r#"{Compact(logical)}"#)?')
        payload=Fixture(catalog["rules"],route["responseRule"])
        logical={k:v for k,v in logical.items() if k not in omitted}
        expectedBody='.Some(r#"'+Compact(logical)+'"#)' if hasBody else ".None"
        queryString=urlencode(QueryPairs(logical),quote_via=quote,safe="") if verb=="Get" else ""
        actualPath="/v1"+re.sub(r"\{[^}]+\}","fixture-id",template)
        url="https://example.test"+actualPath+("?" + queryString if queryString else "")
        tests.append(f'test "ExactRoute{suffix}" {{\n    let op = openai.{newName}({", ".join(fixtureArgs)})?\n'
                     f'    let _ = CheckExactRoute(op,.{verb},"{actualPath}","{url}","{operation}",{expectedBody},r#"{Compact(payload)}"#,{str(beta).lower()})?\n}}\n')
        mapping.append({"operation":operation,"prepare":newName,"direct":directName,"request":requestType,
                        "response":responseType,"pathOwnedByRequest":omitted,"method":route["method"],"path":template})
    if found!=routes.keys():
        raise ValueError("Native route bindings do not cover pinned 46 operations")
    return {
        "src/Resources/DataExactOperations.blood":"namespace openai\n\n// Generated exact typed entrypoints paired with pinned logical operations.\n\n"+"\n".join(source),
        "tests/DataExactRouteTests.blood":"namespace exactmodels\n\n"+"\n".join(tests),
        "docs/DataExactOperationBindings.json":json.dumps({"reference":catalog["reference"],"sourceSha256":catalog["sourceSha256"],"operations":mapping},sort_keys=True,indent=2)+"\n",
    }

def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blood-sdk",type=Path,required=True)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    try:
        root=args.blood_sdk.resolve(strict=True)
        outputs=Render(root)
        for relative,source in outputs.items():
            p=root/relative
            if p.is_symlink() or not p.resolve().is_relative_to(root):
                raise ValueError(f"Unsafe generated target {relative}")
            if args.check:
                if p.read_bytes()!=source.encode():
                    return 1
            else:
                p.write_bytes(source.encode())
        print("46 exact prepared and 46 direct typed route bindings")
        return 0
    except (ValueError,OSError,AttributeError,KeyError,TypeError) as err:
        print(f"Cannot generate exact data routes: {err}",file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(Main())
