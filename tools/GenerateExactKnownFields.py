#!/usr/bin/env python3
"""Generate exact public model-extra key sets from the pinned canonical native record graph."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from GenerateExactDataModels import Compact, Load, ModelGenerator


def KeyList(shape):
    if shape[0] != 'record':
        raise ValueError('Known fields require a record shape')
    return [field[0] for field in shape[1]]


def Render(root):
    catalog = Load(root)
    gen = ModelGenerator(catalog)
    gen.Build()
    source = []
    tests = []
    bindings = {}
    for key, (name, declaration) in sorted(gen.defs.items(), key=lambda row: row[1][0]):
        if key[0] == 'record':
            fields = KeyList(key)
            source.append(f'impl DataModelWireShape for {name} {{\n'
                          f'    fn KnownWireFields(model:Self) -> Vec<str> {{ let _=model; {Compact(fields)} }}\n}}\n')
            bindings[name] = fields
            tests.append((name, None, key, fields))
        elif key[0] == 'union' and all(arm[0] == 'record' for arm in key[1]):
            # Read the actual generated enum member names, don't reinvent the generator's alias rules.
            variants = re.findall(r'^\s*(\w+)\((.*?)\),$', declaration, re.M)
            if len(variants) != len(key[1]):
                raise ValueError(f'Variant count differs for {name}')
            branch_lines = []
            bindings[name] = {}
            for (variant, typ), arm in zip(variants, key[1]):
                if typ != gen.Type(arm, 'KnownFields'):
                    raise ValueError(f'Variant type differs for {name}.{variant}')
                fields = KeyList(arm)
                branch_lines.append(f'            .{variant}(_) => {Compact(fields)},')
                bindings[name][variant] = fields
                tests.append((name, (variant, typ), arm, fields))
            source.append(f'impl DataModelWireShape for {name} {{\n'
                          '    fn KnownWireFields(model:Self) -> Vec<str> {\n'
                          '        match model {\n'+'\n'.join(branch_lines)+'\n        }\n    }\n}\n')
    if sum(isinstance(v, list) for v in bindings.values()) != 243 or sum(isinstance(v, dict) for v in bindings.values()) != 45 or len(tests) != 399:
        raise ValueError('Exact model known-field scope changed; inspect pinned source and verify counts')
    # Small shards of native record/variant fixtures. ModelExtra uses parsed wire before native defaults.
    cases = []
    for i, (name, variant, key, fields) in enumerate(tests):
        value = gen.Sample(key, 'required')
        if not isinstance(value, dict) or '__future_fixture' in value:
            raise ValueError('Fixture not a record')
        value['__future_fixture'] = {'value': True}
        raw = Compact(value)
        expected = Compact(fields)
        present = Compact(sorted(value))
        if variant is None:
            statement = f'let record = openai.ParseDataModelRecord<openai.{name}>(r#"{raw}"#)?\n        CheckKnown(record,{expected},{present})?'
        else:
            variantName, variantType = variant
            qualified = gen.Qualify(variantType)
            statement = (f'let child = openai.ParseDataModelRecord<{qualified}>(r#"{raw}"#)?\n'
                         f'        let record = openai.DataModelRecord<openai.{name}> {{model:openai.{name}.{variantName}(move child.model),wire:move child.wire}}\n'
                         f'        CheckKnown(record,{expected},{present})?')
        cases.append('    {\n        '+statement+'\n    }')
    # Explicitly bounded grouping; all native cases retained in source.
    chunks=[]
    for start in range(0, len(cases), 10):
        chunks.append(f'test "ExactModelExtra{start//10+1:02d}" {{\n'+'\n'.join(cases[start:start+10])+'\n}\n')
    inventory={'reference':catalog['reference'],'sourceSha256':catalog['sourceSha256'],'knownFields':bindings,'nativeFixtureCases':len(cases)}
    return {
        'src/Models/DataExactKnownFields.blood':'namespace openai\n\n// Generated exact record and closed object-union known wire fields.\n\n'+'\n'.join(source),
        'tests/DataExactKnownFieldsTests.blood':'namespace exactfields\n\n'+'\n'.join(chunks),
        'docs/DataExactKnownFields.json':json.dumps(inventory,sort_keys=True,indent=2)+'\n',
    }


def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blood-sdk',type=Path,required=True)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    try:
        root=args.blood_sdk.resolve(strict=True)
        for name,value in Render(root).items():
            target=root/name
            if target.is_symlink() or not target.resolve().is_relative_to(root):
                raise ValueError('Unsafe generated target')
            raw=value.encode()
            if args.check:
                if target.read_bytes()!=raw:
                    raise ValueError(f'Generated file differs: {name}')
            else:
                target.write_bytes(raw)
        print('243 exact records, 45 closed record unions, 399 typed fixture cases')
        return 0
    except (OSError,ValueError,KeyError) as err:
        print(f'Exact model known fields: {err}',file=sys.stderr)
        return 1

if __name__=='__main__':
    raise SystemExit(Main())
