"""Generate opt-in typed branch readers for heterogeneous, non-discriminated wire unions."""
import ast
import collections
import hashlib
import json
from pathlib import Path
from EnrichModels import variant_name, literal_values, tagged_options

def union_arms(nest, decl):
    decl = nest.top(decl)
    if isinstance(decl, ast.Subscript) and nest.bare(decl.value).rsplit('.', 1)[-1] == 'Union':
        return [part for x in nest.args(decl) for part in union_arms(nest, x)]
    if isinstance(decl, ast.BinOp) and isinstance(decl.op, ast.BitOr):
        return union_arms(nest, decl.left) + union_arms(nest, decl.right)
    return [decl]

def record_constraints(nest, path, node):
    ref = nest.bound(path, nest.bare(node))
    if not ref or ref[2] != 'class': return {}
    # Do not impose literal equality on optional keys: only required, explicitly
    # typed discriminating fields are used to distinguish this branch.
    fieldset = {f.key: f for f in nest.field_rows(ref[0], ref[3])}
    result = {}
    for field in ref[3].body:
        if not isinstance(field, ast.AnnAssign) or not isinstance(field.target, ast.Name): continue
        key = field.target.id
        if key not in ('type', 'object', 'role', 'kind', 'status') or key not in fieldset or fieldset[key].optional: continue
        values = literal_values(field.annotation)
        if values: result[key] = values
    return result

def write_choices(nest, wr, group_fn):
    groups = collections.defaultdict(list); tests = collections.defaultdict(list); manifest=[]
    for name, (p, original) in sorted(nest.entries.items()):
        if name not in nest.dynamic: continue
        ref = nest.bound(p, original)
        if not ref or ref[2] != 'alias' or tagged_options(nest, p, ref[3]): continue
        arms = union_arms(nest, ref[3])
        if len(arms) <= 1: continue
        group = group_fn(p); defs=[]; cases=[]; source=[]; used=set()
        for arm in arms:
            raw=ast.unparse(arm); t=nest.type(p, arm)
            literals=literal_values(arm)
            if raw in ('None','object','Any','builtins.object'):
                if raw=='None':
                    method='AsNull';ret='()'
                    defs+=['pub fn '+name+'.AsNull(input: '+name+') fails { SdkError } {', '    if !(input.value is .Null) { fail .InvalidResponse }','}','']
                    cases+=['    '+name+' { value: std.json.Value.Null }.AsNull()?', '    assert try { '+name+' { value: std.json.Value.Bool { value: false } }.AsNull()?; false } catch { SdkError.InvalidResponse => true, other => fail other }']
                else:
                    method='AsAnyJson';ret='std.json.Value'
                    defs+=['/// Upstream explicitly admits arbitrary JSON in this branch.','pub fn '+name+'.AsAnyJson(input: '+name+') -> std.json.Value { input.value.clone() }','']
                    cases+=['    assert '+name+' { value: std.json.Value.Bool { value: false } }.AsAnyJson() == std.json.Value.Bool { value: false }']
                source.append({'source':raw,'method':method,'blood':ret,'requiredLiteralFields':{},'literalValues':[]})
                continue
            if t=='std.json.Value' or t==name: continue
            checks=record_constraints(nest,p,arm)
            ref_arm=nest.bound(p,nest.bare(arm))
            human=ref_arm[1] if ref_arm else (raw if len(raw)<65 else t)
            label=variant_name(human); name_tag=label
            if len(name_tag)>65: name_tag=name_tag[:50]+hashlib.sha256(raw.encode()).hexdigest()[:8].upper()
            if name_tag in used: name_tag+=hashlib.sha256(raw.encode()).hexdigest()[:8].upper()
            if name_tag in used: continue
            used.add(name_tag)
            method='As'+name_tag
            defs += ['/// Explicitly decode the selected union arm; ambiguous shapes are never guessed.',
                     'pub fn '+name+'.'+method+'(input: '+name+') -> '+t+' fails { SdkError } {']
            if literals:
                defs += ['    let value = DecodeAdvancedJson<str>(input.value.encode())?',
                         '    if '+' && '.join('value != '+nest.quote(v) for v in literals)+' { fail .InvalidResponse }']
            for key, tags in checks.items():
                defs += ['    let '+key+'Tag = AdvancedDiscriminator(input.value, '+nest.quote(key)+')?',
                         '    if '+' && '.join(key+'Tag != '+nest.quote(v) for v in tags)+' { fail .InvalidResponse }']
            defs += ['    DecodeAdvancedJson<'+t+'>(input.value.encode())?', '}', '']
            _, sample = nest.fixture(t)
            if isinstance(sample, dict): sample.update({k: vs[0] for k, vs in checks.items()})
            if literals: sample=literals[0]
            as_json=nest.quote(json.dumps(sample,ensure_ascii=True,separators=(',',':')))
            cases.append('    let _ = '+name+' { value: std.json.Value.parse('+as_json+')? }.'+method+'()?')
            if checks or literals:
                if checks:
                    bad=dict(sample);bad[next(iter(checks))]='__unexpected_variant__'
                else: bad='__unexpected_variant__'
                bad_raw=nest.quote(json.dumps(bad,separators=(',',':')))
                cases.append('    assert try { let _ = '+name+' { value: std.json.Value.parse('+bad_raw+')? }.'+method+'()?; false } catch { SdkError.InvalidResponse => true, other => fail other }')
            source.append({'source': raw, 'method':method, 'blood':t, 'requiredLiteralFields':checks,'literalValues':literals})
        if not source: continue
        groups[group].append('\n'.join(defs).rstrip())
        tests[group].append('test "Explicit alternatives for '+name+' decode their distinct fixtures" {\n'+'\n'.join(cases)+'\n}')
        manifest.append({'type':name,'upstream':p.removeprefix('src/openai/')+'#'+original, 'choices':source, 'declaredArms':len(arms)})
    for folder, table, suffix in [('src/Models/Advanced/Choices',groups,''),('tests/Advanced/Choices',tests,'Tests')]:
        for g,sections in table.items():
            for i in range(0,len(sections),12):
                wr(Path(folder)/(g+str(i//12+1)+suffix+'.blood'),'namespace openai\n\n'+'\n\n'.join(sections[i:i+12]))
    return manifest
