"""Prove exact empty-ID guard names, message and ordering from both pinned resource implementations."""
import ast,functools,hashlib,tarfile,json
Pin='3e432ed070623e8b2ea7e131d06b297ca0d36b73'
ArchiveDigest='8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'

@functools.lru_cache(None)
def GuardOrder(source_text,operation,fields):
    lane_order={}
    for c in ast.parse(source_text).body:
        if not isinstance(c,ast.ClassDef):continue
        lanes={ast.unparse(b) for b in c.bases}&{'SyncAPIResource','AsyncAPIResource'}
        if not lanes:continue
        methods=[m for m in c.body if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef)) and m.name==operation]
        if not methods:continue
        lane,=lanes;assert lane not in lane_order;found=[]
        for n in methods[-1].body:
            if not (isinstance(n,ast.If) and isinstance(n.test,ast.UnaryOp) and isinstance(n.test.op,ast.Not) and isinstance(n.test.operand,ast.Name) and n.test.operand.id in fields):continue
            name=n.test.operand.id
            candidates=[v.exc for v in n.body if isinstance(v,ast.Raise) and isinstance(v.exc,ast.Call) and ast.unparse(v.exc.func)=='ValueError']
            assert len(candidates)==1,(operation,name)
            args=candidates[0].args;assert len(args)==1 and isinstance(args[0],ast.JoinedStr),(operation,name)
            parts=args[0].values
            assert len(parts)==2 and isinstance(parts[0],ast.Constant) and parts[0].value==f'Expected a non-empty value for `{name}` but received '
            assert isinstance(parts[1],ast.FormattedValue) and ast.unparse(parts[1].value)==name and parts[1].conversion==ord('r')
            found.append(name)
        assert len(found)==len(fields) and set(found)==set(fields),(operation,fields,found)
        lane_order[lane]=tuple(found)
    assert set(lane_order)=={'SyncAPIResource','AsyncAPIResource'} and lane_order['SyncAPIResource']==lane_order['AsyncAPIResource'],(operation,lane_order)
    return lane_order['SyncAPIResource']

def ArchiveGuardOrders(archive_path,operations,contracts):
    from pathlib import Path
    assert hashlib.sha256(Path(archive_path).read_bytes()).hexdigest()==ArchiveDigest
    prefix='openai-python-'+Pin+'/'
    wanted={prefix+c['source'] for c in contracts.values() if c['pathFields']}
    with tarfile.open(archive_path,'r:gz') as archive:
        texts={m.name.removeprefix(prefix):archive.extractfile(m).read().decode('utf-8') for m in archive if m.isfile() and m.name in wanted}
    assert len(texts)==len(wanted)
    result={}
    for row in operations:
        name=row['binding'];c=contracts[name]
        if c['pathFields']:result[name]=list(GuardOrder(texts[c['source']],row['operation'].rsplit('.',1)[-1],tuple(c['pathFields'])))
    return result

def MissingMessage(name):return f"Expected a non-empty value for `{name}` but received ''"

def DiagnosticAssertions(call,field):
    return ['    let diagnostic=try '+call,
            '    if diagnostic is .Err(.Missing {diagnostic:issue}) {',
            '        assert issue.parameter=='+json.dumps(field)+' && issue.message=='+json.dumps(MissingMessage(field)),
            '    } else {assert false}']

def EmptyPathField(test,call):
    """Match the precise pinned pytest.raises ValueError branch containing this actual call."""
    import re
    found=[]
    for n in ast.walk(test):
        if not isinstance(n,(ast.With,ast.AsyncWith)) or not any(k is call for k in ast.walk(n)):continue
        for item in n.items:
            c=item.context_expr
            if not (isinstance(c,ast.Call) and ast.unparse(c.func)=='pytest.raises' and len(c.args)==1 and ast.unparse(c.args[0])=='ValueError'):continue
            expr=next((k.value for k in c.keywords if k.arg=='match'),None)
            assert isinstance(expr,ast.Constant) and isinstance(expr.value,str),(test.name,expr)
            m=re.fullmatch(r"Expected a non-empty value for `(\w+)` but received ''",expr.value)
            assert m,(test.name,expr.value)
            field=m[1];arg=next((k.value for k in call.keywords if k.arg==field),None)
            assert (isinstance(arg,ast.Constant) and arg.value=='') or any(isinstance(a,ast.Constant) and a.value=='' for a in call.args),(test.name,field)
            found.append(field)
    assert len(found)==1,(test.name,found)
    return found[0]
