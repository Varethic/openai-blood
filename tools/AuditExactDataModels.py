#!/usr/bin/env python3
# Independently compare generated native field declarations and codec actions with the verified graph.
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode=True
from GenerateExactDataModels import Load,ModelGenerator,ReadWithin

def Audit(root):
    catalog=Load(root)
    gen=ModelGenerator(catalog)
    mapped,routes=gen.Build()
    # Read only expected generated files. Do not discover/load unrelated repository or environment data.
    texts=[ReadWithin(root,f"src/Models/DataExact/Shapes{i}.blood")
           for i in range(1,len(gen.RenderModels())+1)]
    native={}
    impls={}
    for text in texts:
        for match in re.finditer(r"(?m)^pub (struct|enum) (\w+) \{\n([\s\S]*?)^\}",text):
            kind,name,body=match.groups()
            if name in native:
                raise ValueError(f"Duplicate native declaration {name}")
            native[name]=(kind,body)
        for match in re.finditer(r"(?m)^impl std.Json for (\w+) \{\n([\s\S]*?)^\}",text):
            name,body=match.groups()
            if name in impls:
                raise ValueError(f"Duplicate native JSON codec {name}")
            impls[name]=body
    expected={name:key for key,(name,_)in gen.defs.items()}
    if set(native)!=set(expected):
        raise ValueError(f"Native declaration set mismatch: missing={sorted(set(expected)-set(native))}, extra={sorted(set(native)-set(expected))}")
    totals={"records":0,"unions":0,"literalEnums":0,"wireFields":0,"requiredFields":0,
            "requiredNullableFields":0,"optionalNullableFields":0,"optionalNonNullFields":0,
            "directOpenJsonFields":0,"unionArms":0,"literalValues":0}
    for name,key in sorted(expected.items()):
        kind,body=native[name]
        shape=key[0]
        if shape=="record":
            if kind!="struct" or name not in impls:
                raise ValueError(f"Record lacks real struct codec: {name}")
            totals["records"]+=1
            declarations={}
            for line in body.splitlines():
                field=re.fullmatch(r"\s*pub (\w+): (.*)",line)
                if not field:
                    raise ValueError(f"Unexpected generated field syntax {name}: {line}")
                declarations[field[1]]=field[2]
            writes={}
            for found in re.finditer(r'ExactWrite(Field|Optional|Nullable)\(mut out,mut at,mut first,("(?:[^"\\]|\\.)*"),x\.(\w+)\)',impls[name]):
                action,encoded,member=found.groups()
                wire=json.loads(encoded)
                if wire in writes:
                    raise ValueError(f"Duplicate writer {name}.{wire}")
                writes[wire]=(action,member)
            reads={}
            for found in re.finditer(r'(?m)^\s*(\w+):(ExactReadRequired|ExactReadOptional|ReadDataField)<(.*)>\(obj,("(?:[^"\\]|\\.)*")\)\?,\s*$',impls[name]):
                member,action,typ,encoded=found.groups()
                wire=json.loads(encoded)
                if wire in reads:
                    raise ValueError(f"Duplicate reader {name}.{wire}")
                reads[wire]=(action,member,typ)
            wanted={wire:(required,rule) for wire,required,rule in key[1]}
            if set(writes)!=set(wanted) or set(reads)!=set(wanted) or len(declarations)!=len(wanted):
                raise ValueError(f"Read/write/declaration field set differs for {name}")
            for wire,(required,rule) in wanted.items():
                action,member=writes[wire]
                read,readMember,typ=reads[wire]
                if readMember!=member or member not in declarations:
                    raise ValueError(f"Reader/writer member mismatch {name}.{wire}")
                declared=declarations[member]
                totals["wireFields"]+=1
                if rule[0]=="any":
                    totals["directOpenJsonFields"]+=1
                if required:
                    totals["requiredFields"]+=1
                    if gen.Nullable(rule):
                        totals["requiredNullableFields"]+=1
                    if action!="Field" or read!="ExactReadRequired" or declared!=typ:
                        raise ValueError(f"Required field weakened: {name}.{wire}")
                elif gen.Nullable(rule):
                    totals["optionalNullableFields"]+=1
                    if action!="Nullable" or read!="ReadDataField" or declared!=f"DataOptionalField<{typ}> = .Missing":
                        raise ValueError(f"Nullable optional presence lost: {name}.{wire}")
                else:
                    totals["optionalNonNullFields"]+=1
                    if action!="Optional" or read!="ExactReadOptional" or declared!=f"Option<{typ}> = .None":
                        raise ValueError(f"Optional non-null changed: {name}.{wire}")
                # Independently require the field's *actual native type expression* to match its canonical child.
                expectedType=gen.Type(gen.StripNull(rule) if not required and gen.Nullable(rule) else rule,"Audit")
                if typ!=expectedType:
                    raise ValueError(f"Child type differs for {name}.{wire}: {typ} vs {expectedType}")
        elif shape=="literal":
            totals["literalEnums"]+=1
            if kind!="enum":
                raise ValueError(f"Literal is not an enum: {name}")
            literals=[json.loads(x)for x in re.findall(r'@std.Json\(rename:("(?:[^"\\]|\\.)*")\)',body)]
            if sorted(literals)!=list(key[1]):
                raise ValueError(f"Literal values differ: {name}")
            totals["literalValues"]+=len(literals)
        elif shape=="union":
            totals["unions"]+=1
            if kind!="enum" or name not in impls:
                raise ValueError(f"Union lacks native enum codec: {name}")
            variants=re.findall(r"(?m)^\s*(\w+)\((.*?)\),$",body)
            expectedTypes=[gen.Type(arm,"Audit")for arm in key[1]]
            if [typ for _,typ in variants]!=expectedTypes:
                raise ValueError(f"Union alternatives differ: {name}")
            for arm,typ in variants:
                if f"std.json.decode<{typ}>(raw)" not in impls[name] or f".{arm}(v) => v.to_json" not in impls[name]:
                    raise ValueError(f"Missing union codec arm: {name}.{arm}")
            totals["unionArms"]+=len(variants)
    return {"reference":catalog["reference"],"sourceSha256":catalog["sourceSha256"],"shapeNames":len(mapped),"routeResponseBindings":len(routes),
            "auditedGeneratedNativeDeclarations":len(native),"totals":totals,
            "limits":"Selected canonical native generated type declarations and codecs; reused pre-existing models separately native-tested. No arbitrary Python runtime equivalence or live provider claim."}

def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blood-sdk",type=Path,required=True)
    parser.add_argument("--json",action="store_true")
    args=parser.parse_args()
    try:
        result=Audit(args.blood_sdk.resolve(strict=True))
        print(json.dumps(result,indent=2 if args.json else None,sort_keys=True))
        return 0
    except (ValueError,OSError,KeyError) as err:
        print(f"Exact data model audit: {err}",file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(Main())
