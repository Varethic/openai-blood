#!/usr/bin/env python3
# Resolve transitive source declaration names to the already generated native codecs.
from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

sys.dont_write_bytecode=True
from GenerateDataContracts import Catalog,Symbol
from GenerateExactDataModels import Load, ModelGenerator

def BindSources(pythonSdk,bloodSdk):
    source=Catalog(pythonSdk)
    built=source.Build()
    frozen=Load(bloodSdk)
    if built!=frozen:
        raise ValueError("The source graph no longer matches the checked data contracts")
    native=ModelGenerator(frozen)
    native.Build()
    before=set(native.defs)
    bindings={}
    for name in sorted(source.classes|source.aliases):
        index=source.named[name]
        key=native.Key(index)
        if key[0]=="record" and key not in native.defs and key not in native.reused:
            module,leaf=name.rsplit(".",1)
            _,definitions=source.Load(module)
            children=[]
            for childName,item in definitions.items():
                if isinstance(item,ast.ClassDef) and any(Symbol(base)==leaf for base in item.bases):
                    child=module+"."+childName
                    childKey=native.Key(source.named[child])
                    if childKey[0]!="record" or not set(key[1]).issubset(set(childKey[1])):
                        raise ValueError(f"Inherited fields differ for {name}/{child}")
                    children.append(native.Type(childKey,childName))
            if not leaf.startswith("_") or not children:
                raise ValueError(f"Unmapped standalone source declaration: {name}")
            bindings[name]={"nativeTypes":sorted(set(children)),"sourceKind":"private_inherited_record",
                            "rule":index,"mode":"fields flattened into declared child record"}
        else:
            expr=native.Type(key,name.rsplit(".",1)[-1])
            bindings[name]={"nativeType":expr,"sourceKind":"record" if name in source.classes else "alias",
                            "rule":index}
    if set(native.defs)!=before:
        # A new declaration here means the already checked native source lacks an exposed canonical type.
        raise ValueError("Source-name lookup unexpectedly required a new native declaration")
    return {"reference":frozen["reference"],"sourceSha256":frozen["sourceSha256"],
            "nativeDeclarations":len(before),"transitiveSources":bindings}

def Main():
    parser=argparse.ArgumentParser(description="Audit all transitive data schema source names against exact native type bindings.")
    parser.add_argument("--python-sdk",type=Path,required=True)
    parser.add_argument("--blood-sdk",type=Path,required=True)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    try:
        root=args.blood_sdk.resolve(strict=True)
        data=BindSources(args.python_sdk.resolve(strict=True),root)
        target=root/"docs/DataExactSourceNames.json"
        if target.is_symlink() or not target.resolve().is_relative_to(root):
            raise ValueError("Unsafe source-name JSON target")
        encoded=(json.dumps(data,indent=2,sort_keys=True)+"\n").encode()
        if args.check:
            if target.read_bytes()!=encoded:
                return 1
        else:
            target.write_bytes(encoded)
        print(f"{len(data['transitiveSources'])} exact transitive source names; {data['nativeDeclarations']} native declarations unchanged")
        return 0
    except (OSError,ValueError,KeyError) as err:
        print(f"Cannot bind exact source names: {err}",file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(Main())
