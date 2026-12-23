"""Pinned, typed client event builders. Stable, Beta, Live and translator families stay distinct."""
import ast, pathlib, re

def socketBindings(root, work, api, Nested, wr, struct, pas, camel, quote, fixture):
    mapping=[
        ('live/live','Live','Live'),
        ('live/sideband','Sideband','LiveSideband'),
        ('live/forks','Fork','LiveFork'),
        ('realtime/realtime','Realtime','Realtime'),
        ('realtime/translations/translations','Translation','Translation'),
        ('beta/realtime/realtime','Realtime','BetaRealtime')]
    docs=[]
    for rel,prefix,group in mapping:
        p='src/openai/resources/'+rel+'.py'
        data=[];out=[];tests=[]
        tree=ast.parse((root/p).read_text())
        for cls in tree.body:
            if not isinstance(cls,ast.ClassDef) or 'Async' in cls.name:continue
            for fn in cls.body:
                if not isinstance(fn,ast.FunctionDef):continue
                event=None
                for n in ast.walk(fn):
                    if not isinstance(n,ast.Call) or not isinstance(n.func,ast.Attribute) or n.func.attr!='send':continue
                    for d in ast.walk(n):
                        if not isinstance(d,ast.Dict):continue
                        dct={k.value:v for k,v in zip(d.keys,d.values) if isinstance(k,ast.Constant)}
                        if isinstance(dct.get('type'),ast.Constant):event=dct;break
                if not event:continue
                stem=group+''.join(pas(x) for x in re.split('[^A-Za-z0-9_]+',event['type'].value))+'Event'
                args={a.arg:a for a in fn.args.args+fn.args.kwonlyargs}
                optional={v.arg:bool(d) for v,d in zip(fn.args.kwonlyargs,fn.args.kw_defaults)}
                fs=[];payload={'type':event['type'].value};ex=[]
                for wire,a in event.items():
                    if wire=='type':continue
                    name=a.id; t=Nested.type(p,args[name].annotation);opt=optional.get(name,False)
                    if opt and Nested.nullable(args[name].annotation):t='Option<'+t+'>'
                    f=Nested.Field(wire,camel(name),t,opt);fs.append(f)
                    if not opt:
                        xv,jv=Nested.fixture(t);payload[wire]=jv;ex.append(f.name+': '+xv)
                model=stem+'Input';data.append(struct(model,fs))
                kind=quote(event['type'].value)
                out.append('pub fn Build'+stem+'(input: '+model+') -> std.json.Value fails { SdkError } {\n    EncodeSocketCommand('+kind+', std.json.encode(input))?\n}')
                out.append('pub fn Send'+stem+'(mut socket: http.WsConn, input: '+model+', deadline: u64)\n    needs { std.sys.Net, std.sys.Poll, std.sys.Clock, std.sys.Random } fails { SdkError } {\n    SendSocketEvent(mut socket, Build'+stem+'(input)?, deadline)?\n}')
                import json
                expected=json.dumps(payload,ensure_ascii=True,separators=(',',':'))
                tests.append('test "Socket command '+stem+' matches the upstream event object" {\n    let event = Build'+stem+'('+model+' { '+', '.join(ex)+' })?\n    assert event == std.json.Value.parse('+quote(expected)+')?\n}')
                docs.append({'upstream_file':p,'method':cls.name+'.'+fn.name,'wire':event['type'].value,'builder':'Build'+stem,'sender':'Send'+stem,'schema':model})
        if out:
            wr(pathlib.Path('src/Models/Advanced/Socket')/(group+'.blood'),'namespace openai\n\n'+'\n\n'.join(data))
            wr(pathlib.Path('src/Resources/Advanced/Socket')/(group+'.blood'),'namespace openai\n\n'+'\n\n'.join(out))
            wr(pathlib.Path('tests/Advanced/Socket')/(group+'Tests.blood'),'namespace openai\n\n'+'\n\n'.join(tests))
    return docs
