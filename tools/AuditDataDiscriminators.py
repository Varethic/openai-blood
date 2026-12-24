#!/usr/bin/env python3
"""Audit upstream discriminator aliases against actual exact Blood union member declarations."""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from GenerateDataContracts import Catalog, Symbol, Unwrap
from GenerateExactDataModels import Compact, Load, ModelGenerator, ReadWithin
from AuditExactDataModels import Audit


def TagSets(shape, tag):
    if shape[0]!='union' or not all(a[0]=='record' for a in shape[1]):
        return None
    out=[]
    for arm in shape[1]:
        field=next((f for f in arm[1] if f[0]==tag and f[1] and f[2][0]=='literal'),None)
        if field is None:
            return None
        out.append(list(field[2][1]))
    if any(set(left)&set(right) for i,left in enumerate(out) for right in out[i+1:]):
        return None
    return out


def Render(pythonRoot, root):
    graph=Load(root)
    pinned=Catalog(pythonRoot)
    if pinned.Build()!=graph:
        raise ValueError('Pinned Python model graph differs from the checked SDK catalog')
    # Compare actual generated native field declarations/readers/writers/variant codecs first.
    Audit(root)
    gen=ModelGenerator(graph)
    gen.Build()
    sourceTexts='\n'.join(ReadWithin(root,f'src/Models/DataExact/Shapes{i}.blood')
                          for i in range(1,len(gen.RenderModels())+1))
    declarations={m[1]:m[2] for m in re.finditer(r'(?m)^pub enum (\w+) \{\n([\s\S]*?)^\}',sourceTexts)}
    aliases={}
    for source in sorted(pinned.aliases):
        module,leaf=source.rsplit('.',1)
        _,definitions=pinned.Load(module)
        _,_,metadata=Unwrap(definitions[leaf])
        for call in metadata:
            if not isinstance(call,ast.Call) or Symbol(call.func)!='PropertyInfo':
                continue
            for kw in call.keywords:
                if kw.arg!='discriminator':
                    continue
                tag=ast.literal_eval(kw.value)
                if not isinstance(tag,str) or source in aliases:
                    raise ValueError(f'Unexpected discriminator annotation {source}')
                key=gen.Key(pinned.named[source])
                underlying=gen.StripNull(key)
                tags=TagSets(underlying,tag)
                if tags is None:
                    raise ValueError(f'Discriminator missing, optional, nonliteral, or overlapping: {source}')
                aliases[source]={'nativeType':gen.Type(key,'Discriminator'),'closedNativeType':gen.Type(underlying,'Discriminator'),
                                 'field':tag,'valuesByArm':tags,'nullable':gen.Nullable(key)}
    # No field-level discriminators are expected at the pinned source; make a future added annotation visible.
    for source in pinned.classes:
        module,leaf=source.rsplit('.',1)
        _,definitions=pinned.Load(module)
        cls=definitions[leaf]
        if isinstance(cls,ast.ClassDef):
            for field in cls.body:
                if isinstance(field,ast.AnnAssign):
                    _,_,meta=Unwrap(field.annotation)
                    if any(isinstance(c,ast.Call) and Symbol(c.func)=='PropertyInfo' and any(k.arg=='discriminator' for k in c.keywords) for c in meta):
                        raise ValueError(f'New field-level discriminator requires audit: {source}.{field.target.id}')
    unions={}
    ambiguous=[]
    cases=[]
    for shape,(name,_) in sorted(gen.defs.items(),key=lambda item:item[1][0]):
        if shape[0]!='union' or not all(arm[0]=='record' for arm in shape[1]):
            continue
        candidates=[(tag,TagSets(shape,tag)) for tag in ('type','object','role','kind')]
        usable=[(tag,sets) for tag,sets in candidates if sets is not None]
        if not usable:
            ambiguous.append(name)
            continue
        tag,sets=usable[0]
        variants=re.findall(r'(?m)^\s*(\w+)\((.*?)\),$',declarations[name])
        if len(variants)!=len(shape[1]):
            raise ValueError(f'Native branch count mismatch: {name}')
        binding=[]
        lines=[]
        negatives=0
        for (variant,typ),arm,values in zip(variants,shape[1],sets):
            if typ!=gen.Type(arm,'Discriminator'):
                raise ValueError(f'Actual native branch differs: {name}.{variant}')
            binding.append({'variant':variant,'record':typ,'values':values})
            for value in values:
                payload=gen.Sample(arm,'required')
                payload[tag]=value
                encoded=Compact(payload)
                lines.append(f'    assert std.json.decode<openai.{name}>(r#"{encoded}"#)? is .{variant}(_)')
                # Unknown/required-null tag is checked separately per union. Explicitly test a valid tag
                # with another required property absent, so decoder cannot fall through into a wrong arm.
            others=[key for key,required,_ in arm[1] if required and key!=tag]
            if others:
                bad=gen.Sample(arm,'required');bad.pop(others[0]);bad[tag]=values[0]
                lines.append(f'    assert (try std.json.decode<openai.{name}>(r#"{Compact(bad)}"#)) is .Err(_)')
                negatives+=1
        specimen=gen.Sample(shape[1][0],'required')
        for state in ('missing','null','unknown'):
            bad=specimen.copy()
            if state=='missing':bad.pop(tag,None)
            elif state=='null':bad[tag]=None
            else:bad[tag]='__unknown_discriminator'
            lines.append(f'    assert (try std.json.decode<openai.{name}>(r#"{Compact(bad)}"#)) is .Err(_)')
            negatives+=1
        unions[name]={'field':tag,'arms':binding,'nativePositiveTagCases':sum(len(v) for v in sets),'nativeNegativeCases':negatives}
        cases.append(f'test "Discriminator{name.removeprefix("DataExact")}" {{\n'+'\n'.join(lines)+'\n}\n')
    for source,binding in aliases.items():
        exact=unions.get(binding['closedNativeType'])
        if exact is None or exact['field']!=binding['field'] or [a['values'] for a in exact['arms']]!=binding['valuesByArm']:
            raise ValueError(f'Source discriminator not represented by actual native union: {source}')
    # The one nullable annotated alias wraps its exact discriminator enum explicitly.
    nullable={r['nativeType']:r for r in aliases.values() if r['nullable']}
    for native,row in nullable.items():
        underlying=next(k for k,(n,_)in gen.defs.items() if n==row['closedNativeType'])
        binding=unions[row['closedNativeType']]
        qualified=gen.Qualify(native)
        lines=[f'    assert std.json.decode<{qualified}>("null")? is .Null']
        for arm,member in zip(underlying[1],binding['arms']):
            payload=gen.Sample(arm,'required')
            for value in member['values']:
                payload[row['field']]=value
                lines.append(f'    assert std.json.decode<{qualified}>(r#"{Compact(payload)}"#)? is .Value(.{member["variant"]}(_))')
        cases.append('test "NullableAnnotatedDiscriminator" {\n'+'\n'.join(lines)+'\n}\n')
    positive=sum(v['nativePositiveTagCases'] for v in unions.values())
    negative=sum(v['nativeNegativeCases'] for v in unions.values())
    expected=(len(aliases),len({r['nativeType'] for r in aliases.values()}),len(unions),sum(len(v['arms']) for v in unions.values()),positive,len(ambiguous),len(nullable))
    if expected!=(29,16,41,148,168,4,1):
        raise ValueError(f'Pinned discriminator coverage changed: {expected}')
    report={'reference':graph['reference'],'sourceSha256':graph['sourceSha256'],'annotatedAliases':aliases,
            'taggedNativeUnions':unions,'nonDiscriminatedClosedNativeUnions':ambiguous,
            'nativePositiveTagCases':positive,'nativeNegativeCases':negative,'nativeTestDefinitions':len(cases),
            'limits':'Source-level PropertyInfo discriminator audit and exact tagged native union fixtures; four overlapping record unions intentionally follow source order. No Pydantic/runtime or actual provider equivalence claim.'}
    print(f'29 aliases, 16 mapped native expressions, 41 disjoint tagged native unions, {positive} positive and {negative} negative native cases, one nullable wrapper test')
    return {'docs/DataDiscriminatorAudit.json':json.dumps(report,sort_keys=True,indent=2)+'\n',
            'tests/DataExactDiscriminatorTests.blood':'namespace exactdiscriminators\n\n'+'\n'.join(cases)}


def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--python-sdk',type=Path,required=True)
    parser.add_argument('--blood-sdk',type=Path,required=True)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    try:
        root=args.blood_sdk.resolve(strict=True)
        for name,text in Render(args.python_sdk.resolve(strict=True),root).items():
            path=root/name
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                raise ValueError('Unsafe generated path')
            encoded=text.encode()
            if args.check:
                if path.read_bytes()!=encoded:
                    raise ValueError(f'Generated discriminator output differs: {name}')
            else:
                path.write_bytes(encoded)
        return 0
    except (OSError,ValueError,KeyError,AttributeError) as err:
        print(f'Data discriminator audit: {err}',file=sys.stderr)
        return 1

if __name__=='__main__':
    raise SystemExit(Main())
