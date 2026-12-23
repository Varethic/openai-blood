"""Source-declared discriminators and literal types. Unknown wire variants remain lossless."""
import ast,re,collections,pathlib
def literal_values(x):
    if isinstance(x,ast.Constant):return []
    if isinstance(x,ast.Subscript):
        op=ast.unparse(x.value).rsplit('.',1)[-1];args=x.slice.elts if isinstance(x.slice,ast.Tuple) else [x.slice]
        if op=='Literal':return [a.value for a in args if isinstance(a,ast.Constant) and isinstance(a.value,str)]
        if op in ('Annotated','Required','NotRequired','Optional'):return literal_values(args[0])
    return []
def tagged_options(nest,loc,decl):
    disc=next((node.value.value for node in ast.walk(decl) if isinstance(node,ast.keyword) and node.arg=='discriminator' and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str)),None)
    if not disc:return None
    union=nest.top(decl)
    if isinstance(union,ast.Subscript) and nest.bare(union.value).rsplit('.',1)[-1]=='Union':members=nest.args(union)
    elif isinstance(union,ast.BinOp):
        def arms(a):return arms(a.left)+arms(a.right) if isinstance(a,ast.BinOp) and isinstance(a.op,ast.BitOr) else [a]
        members=arms(union)
    else:return None
    tags={}
    for x in members:
        ref=nest.bound(loc,nest.bare(x))
        if not ref or ref[2]!='class':continue
        orig,ident,_,cls=ref; base=nest.declare(ref)
        for field in cls.body:
            if isinstance(field,ast.AnnAssign) and isinstance(field.target,ast.Name) and field.target.id==disc:
                for tag in literal_values(field.annotation):
                    if tag in tags and tags[tag]!=base:return None
                    tags[tag]=base
    return (disc,tags) if tags else None
def variant_name(tag):
    word=''.join(w[0].upper()+w[1:] for w in re.split(r'[^A-Za-z0-9]+|_',tag) if w) or 'Empty'
    if word[0].isdigit() or word=='Unknown':word='Value'+word
    return word[:90]
def writeExtras(nest,wr,groupFunc,struct):
    by=collections.defaultdict(list);tb=collections.defaultdict(list);record=[]
    for name,(p,original) in sorted(nest.entries.items()):
        if name not in nest.dynamic and name not in nest.wire_enums:continue
        group=groupFunc(p);ref=nest.bound(p,original)
        if not ref or ref[2]!='alias':continue
        values=nest.wire_enums.get(name)
        if values:
            used=set();pairs=[]
            for val in values:
                h=variant_name(val)
                if h in used:h+='Case'+str(len(used)+1)
                used.add(h);pairs.append((val,h))
            ns=name+'Kind'
            d=['pub enum '+ns+' {']+['    '+v+',' for k,v in pairs]+['    Unknown { value: str },','}','', 'pub fn '+name+'.Kind(value: '+name+') -> '+ns+' {','    match value.value {']+['        '+nest.quote(k)+' => .'+v+',' for k,v in pairs]+['        _ => .Unknown { value: value.value.clone() },','    }','}']
            by[group].append('\n'.join(d))
            first,label=pairs[0]
            tb[group].append('test "Literal '+name+' classifies wire spelling" {\n    let a = '+name+' { value: '+nest.quote(first)+' }\n    assert a.Kind() is .'+label+'\n    assert std.json.Value.parse(std.json.encode(a))? == std.json.Value.Str { value: '+nest.quote(first)+' }\n}')
            record.append({'type':name,'discriminator':'literal','variants':len(pairs),'kind':ns})
            continue
        resolved=tagged_options(nest,p,ref[3])
        if not resolved:continue
        disc,tags=resolved
        ns=name+'Kind';entries=[];used=set()
        for tag,typ in tags.items():
            v=variant_name(tag)
            if v in used:v+='Case'+str(len(used)+1)
            used.add(v);entries.append((tag,typ,v))
        d=['pub enum '+ns+' {']+['    '+v+' { value: '+typ+' },' for tag,typ,v in entries]+['    Unknown { value: std.json.Value },','}','', 'pub fn '+name+'.Kind(input: '+name+') -> '+ns+' fails { SdkError } {','    let discriminator = AdvancedDiscriminator(input.value, '+nest.quote(disc)+')?','    match discriminator {']
        d+=['        '+nest.quote(tag)+' => .'+v+' { value: DecodeAdvancedJson<'+typ+'>(input.value.encode())? },' for tag,typ,v in entries]
        d+=['        _ => .Unknown { value: input.value.clone() },','    }','}'];by[group].append('\n'.join(d))
        t0,typ0,v0=entries[0];_,mock=nest.fixture(typ0);mock[disc]=t0
        import json
        j=nest.quote(json.dumps(mock,ensure_ascii=True,separators=(',',':')))
        tb[group].append('test "Discriminated '+name+' parses a known variant and keeps unknown input" {\n    let a = '+name+' { value: std.json.Value.parse('+j+')? }\n    assert a.Kind()? is .'+v0+' { .. }\n    let unknown = '+name+' { value: std.json.Value.parse('+nest.quote(json.dumps({disc:'future.test','x':7},separators=(',',':')))+')? }\n    assert unknown.Kind()? is .Unknown { .. }\n}')
        record.append({'type':name,'discriminator':disc,'variants':len(entries),'kind':ns})
    for group,defs in by.items():
        for i in range(0,len(defs),25):wr(pathlib.Path('src/Models/Advanced/Variants')/(group+str(i//25+1)+'.blood'),'namespace openai\n\n'+'\n\n'.join(defs[i:i+25]))
    for group,defs in tb.items():
        for i in range(0,len(defs),25):wr(pathlib.Path('tests/Advanced/Variants')/(group+str(i//25+1)+'Tests.blood'),'namespace openai\n\n'+'\n\n'.join(defs[i:i+25]))
    return record
