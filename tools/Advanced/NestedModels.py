"""Resolve the pinned Python type graph without importing or executing any upstream code."""
import ast, functools, hashlib, re
from pathlib import Path
from collections import defaultdict
class Nested:
    def __init__(self, root, work, field, pas, camel, quote, primitive_fixture):
        self.root,self.work,self.Field,self.pas,self.camel,self.quote,self.primitive_fixture=root,work,field,pas,camel,quote,primitive_fixture
        self.entries={};self.model_fields={};self.aliases={};self.wire_enums={};self.dynamic=set();self.active=set();self.diagnostics=set();self.response_map={}
    @functools.lru_cache(None)
    def info(self, p):
        tree=ast.parse((self.root/p).read_text())
        bindings={}
        for st in tree.body:
            if isinstance(st,ast.ClassDef): bindings[st.name]=('class',st)
            elif isinstance(st,ast.AnnAssign) and isinstance(st.target,ast.Name) and st.value: bindings[st.target.id]=('alias',st.value)
            elif isinstance(st,ast.Assign) and len(st.targets)==1 and isinstance(st.targets[0],ast.Name):bindings[st.targets[0].id]=('alias',st.value)
            elif isinstance(st,ast.ImportFrom) and st.level>0:
                here=Path(p).parent
                for _ in range(st.level-1):here=here.parent
                mod=here.joinpath(*(st.module or '').split('.'))
                for n in st.names:
                    module=mod.with_suffix('.py'); package=mod/'__init__.py'
                    child=mod/(n.name+'.py');child_pkg=mod/n.name/'__init__.py'
                    if (self.root/child).is_file(): target=('module',str(child))
                    elif (self.root/child_pkg).is_file(): target=('module',str(child_pkg))
                    elif (self.root/module).is_file():target=('import',(str(module),n.name))
                    elif (self.root/package).is_file():target=('import',(str(package),n.name))
                    else:continue
                    bindings[n.asname or n.name]=target
        return bindings
    def bound(self,p,name):
        parts=name.split('.');n=parts.pop(0);seen=set()
        while p and (p,n) not in seen and p.startswith('src/openai/'):
            seen.add((p,n));b=self.info(p).get(n)
            if not b:return None
            kind,v=b
            if kind=='module':
                if not parts:return None
                p=v;n=parts.pop(0);continue
            if kind=='import':p,n=v;continue
            return (p,n,kind,v) if not parts and p.startswith('src/openai/types/') else None
        return None
    def name(self,p,n):
        parts=Path(p.removeprefix('src/openai/types/')).with_suffix('').parts
        stem=self.pas(parts[-1]); className=self.pas(n)
        if stem.lower()==className.lower(): human=className
        elif className.lower().startswith(stem.lower()):human=className
        else:human=stem+className
        segment=''.join(self.pas(x) for x in parts[:-1])
        rendered='Adv'+segment+human
        # Python can reexport identically named classes in distinct source files.
        if len(rendered)>96: rendered=rendered[:42]+rendered[-44:]+hashlib.sha256((p+'#'+n).encode()).hexdigest()[:8].upper()
        prior=self.entries.get(rendered)
        if prior and prior!=(p,n): rendered+=hashlib.sha256((p+'#'+n).encode()).hexdigest()[:6].upper()
        self.entries[rendered]=(p,n)
        return rendered
    @staticmethod
    def bare(x):return ast.unparse(x) if x else ''
    def args(self,x):return list(x.slice.elts) if isinstance(x.slice,ast.Tuple) else [x.slice]
    def unwrap(self,x):
        if isinstance(x,ast.Constant) and isinstance(x.value,str):
            try:return ast.parse(x.value,mode='eval').body
            except SyntaxError:return x
        return x
    def top(self,x):
        if isinstance(x,ast.Subscript) and self.bare(x.value).split('.')[-1] in ('Annotated','Required','NotRequired'):return self.top(self.args(x)[0])
        return x
    def nullable(self,x):
        x=self.top(x)
        if isinstance(x,ast.Subscript) and self.bare(x.value).split('.')[-1]=='Optional':return True
        if isinstance(x,ast.BinOp) and isinstance(x.op,ast.BitOr):return self.nullable(x.left) or self.nullable(x.right)
        if isinstance(x,ast.Subscript) and self.bare(x.value).rsplit('.',1)[-1]=='Union':return any(self.nullable(a) for a in self.args(x))
        return isinstance(x,ast.Constant) and x.value is None
    def type(self,p,x,depth=0):
        if x is None or depth>35:return 'std.json.Value'
        x=self.unwrap(x)
        if isinstance(x,ast.Subscript):
            op=self.bare(x.value).rsplit('.',1)[-1];args=self.args(x)
            if op in ('Annotated','Required','NotRequired','Optional'):return self.type(p,args[0],depth+1)
            if op=='Literal':
                cs=[i.value for i in args if isinstance(i,ast.Constant)]
                if len(cs)==len(args) and all(type(i)==str for i in cs):return 'str'
                if len(cs)==len(args) and all(type(i)==int for i in cs):return 'i64'
                if len(cs)==len(args) and all(type(i)==bool for i in cs):return 'bool'
                return 'std.json.Value'
            if op in ('List','list','Iterable','Sequence','SequenceNotStr','Collection','Set','set','Tuple'):
                return 'Vec<'+self.type(p,args[0],depth+1)+'>'
            if op in ('Dict','dict','Mapping','MutableMapping') and len(args)==2 and self.bare(args[0])=='str':
                return 'Map<str, '+self.type(p,args[1],depth+1)+'>'
            if op=='Union':return self.union(p,args,depth)
        if isinstance(x,ast.BinOp) and isinstance(x.op,ast.BitOr):
            def walk(v):
                return walk(v.left)+walk(v.right) if isinstance(v,ast.BinOp) and isinstance(v.op,ast.BitOr) else [v]
            return self.union(p,walk(x),depth)
        dotted=self.bare(x)
        prim={'StrictStr':'str','StrictInt':'i64','StrictFloat':'f64','StrictBool':'bool','builtins.object':'std.json.Value','str':'str','int':'i64','float':'f64','bool':'bool','ChatModel':'str','AllModels':'str','ResponsesModel':'str','Metadata':'Map<str, str>','None':'std.json.Value','object':'std.json.Value','Any':'std.json.Value'}
        if dotted in prim:return prim[dotted]
        b=self.bound(p,dotted)
        if not b:
            self.diagnostics.add((p,dotted));return 'std.json.Value'
        return self.declare(b,depth+1)
    def union(self,p,args,depth):
        types=[]
        for arm in args:
            if self.bare(arm) in ('Omit','NotGiven','None'):continue
            types.append(self.type(p,arm,depth+1))
        if len(set(types))==1:return types[0]
        if 'str' in types and all(t=='str' or t in self.wire_enums for t in types):return 'str'
        if all(t in ('i64','f64') for t in types) and types:return 'f64'
        return 'std.json.Value'
    def FunctionalTypedDict(self,decl):
        return isinstance(decl,ast.Call) and self.bare(decl.func).split('.')[-1]=='TypedDict' and len(decl.args)>1 and isinstance(decl.args[1],ast.Dict)
    def TypedDictRequired(self,ann,total):
        outer=ann
        while isinstance(outer,ast.Subscript) and self.bare(outer.value).split('.')[-1]=='Annotated':
            outer=self.args(outer)[0]
        label=self.bare(outer.value).split('.')[-1] if isinstance(outer,ast.Subscript) else ''
        return label=='Required' or (total and label!='NotRequired')
    def TypedDictTotal(self,decl):
        return not any(kw.arg=='total' and isinstance(kw.value,ast.Constant) and kw.value.value is False for kw in decl.keywords)
    def FunctionalAnnotations(self,decl):
        if not self.FunctionalTypedDict(decl):return []
        fields=decl.args[1]
        if not all(isinstance(key,ast.Constant) and isinstance(key.value,str) for key in fields.keys):
            raise ValueError("Unexpected functional TypedDict keys")
        total=self.TypedDictTotal(decl)
        return [(key.value,ann,self.TypedDictRequired(ann,total)) for key,ann in zip(fields.keys,fields.values)]
    def IsTypedDict(self,p,cls,active=()):
        if (p,cls.name) in active:return False
        for base in cls.bases:
            if self.bare(base).split('.')[-1]=='TypedDict':return True
            ref=self.bound(p,self.bare(base))
            if not ref:continue
            if ref[2]=='alias' and self.FunctionalTypedDict(ref[3]):return True
            if ref[2]=='class' and self.IsTypedDict(ref[0],ref[3],active+((p,cls.name),)):return True
        return False
    def FunctionalRows(self,p,decl):
        rows=[]
        for key,ann,required in self.FunctionalAnnotations(decl):
            optional=not required;null=self.nullable(ann);t=self.type(p,ann)
            if optional and null:t='Option<'+t+'>'
            rows.append(self.Field(key,self.camel(key),t,optional,not optional and null))
        return rows
    def field_rows(self,p,cls,path=()):
        if (p,cls.name) in path:return []
        rows={}
        for base in cls.bases:
            ref=self.bound(p,self.bare(base))
            if ref and ref[2]=='class':
                for f in self.field_rows(ref[0],ref[3],path+((p,cls.name),)):rows[f.key]=f
            elif ref and ref[2]=='alias' and self.FunctionalTypedDict(ref[3]):
                for f in self.FunctionalRows(ref[0],ref[3]):rows[f.key]=f
        # Preserve existing projection encodings for Pydantic models with historical
        # *_param names. Exact wire presence is independently enforced by Graph.
        tt=self.IsTypedDict(p,cls) or p.endswith('_param.py') or p.endswith('_params.py') or any('Param' in self.bare(b) for b in cls.bases)
        total=self.TypedDictTotal(cls)
        for v in cls.body:
            if not isinstance(v,ast.AnnAssign) or not isinstance(v.target,ast.Name):continue
            k=v.target.id
            if k.startswith('_') or k=='model_config':continue
            ann=v.annotation;wire=k
            for node in list(ast.walk(ann))+(list(ast.walk(v.value)) if v.value else []):
                if isinstance(node,ast.keyword) and node.arg=='alias' and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str):wire=node.value.value
            if tt:
                optional=not self.TypedDictRequired(ann,total);null=self.nullable(ann)
            else:
                optional=(isinstance(v.value,ast.Constant) and v.value.value is None) or self.nullable(ann)
                null=False
            t=self.type(p,ann)
            if optional and null:t='Option<'+t+'>'
            default=None
            if not tt and isinstance(v.value,ast.Call) and self.bare(v.value.func).split('.')[-1] in ('Field','FieldInfo'):
                factory=next((kw.value for kw in v.value.keywords if kw.arg=='default_factory'),None)
                if factory and self.bare(factory)=='dict' and t.startswith('Map<'):default='Map.new()'
            rows[wire]=self.Field(wire,self.camel(k),t,optional,not optional and null,default)
        return list(rows.values())
    def declare(self,b,depth=0):
        p,n,k,decl=b
        if not p.startswith('src/openai/types/'):return 'std.json.Value'
        ident=(p,n)
        if ident in self.active:return 'std.json.Value'
        if ident in self.aliases:return self.aliases[ident]
        self.active.add(ident)
        try:
            if k=='alias':
                if self.FunctionalTypedDict(decl):
                    public=self.name(p,n);self.model_fields[public]=self.FunctionalRows(p,decl);self.aliases[ident]=public
                    return public
                from EnrichModels import literal_values
                values=literal_values(decl)
                if values:
                    public=self.name(p,n);self.wire_enums[public]=values;self.aliases[ident]=public
                    return public
                tag=self.top(decl)
                underlying=self.type(p,tag,depth+1)
                if underlying!='std.json.Value':self.aliases[ident]=underlying;return underlying
                # Preserve new/unknown values unchanged; register a named JSON wrapper for a variant union.
                public=self.name(p,n); self.dynamic.add(public);self.aliases[ident]=public
                return public
            public=self.name(p,n)
            if public in self.model_fields:return public
            self.model_fields[public]=[]
            self.model_fields[public]=self.field_rows(p,decl)
            self.aliases[ident]=public
            return public
        finally:self.active.remove(ident)
    def fixture(self,t,seen=()):
        if t in seen:return ('std.json.Value.Null',None)
        if t in self.wire_enums:return (t+' { value: '+self.quote(self.wire_enums[t][0])+' }',self.wire_enums[t][0])
        if t in self.dynamic:return (t+' { value: std.json.Value.Null }',None)
        if t in self.model_fields:
            b=[];o={}
            for f in self.model_fields[t]:
                if f.optional:continue
                if f.nullable:o[f.key]=None;continue
                expr,val=self.fixture(f.t,seen+(t,));b.append(f.name+': '+expr);o[f.key]=val
            return (t+' { '+', '.join(b)+' }',o)
        if t.startswith('Option<'):return ('.None',None)
        return self.primitive_fixture(t)
    def write(self,wr,struct):
        by=defaultdict(list);docs=[]
        for name,(p,n) in sorted(self.entries.items()):
            if name not in self.model_fields and name not in self.dynamic and name not in self.wire_enums: continue
            suffix=Path(p.removeprefix('src/openai/types/')).parts
            group=self.pas(suffix[0]) if len(suffix)>1 else 'Shared'
            if group=='Beta' and len(suffix)>2: group+=''+self.pas(suffix[1])
            if group=='Admin' and len(suffix)>3: group+=''+self.pas(suffix[2])
            if name in self.model_fields:
                d=struct(name,self.model_fields[name]);mode='record'
            elif name in self.wire_enums:
                d='@derive(std.Json)\n@std.Json(transparent)\npub struct '+name+' {\n    pub value: str\n}';mode='open string enum'
            else:
                d='@derive(std.Json)\n@std.Json(transparent)\npub struct '+name+' {\n    pub value: std.json.Value\n}';mode='open union'
            by[group].append('/// Upstream: '+p.removeprefix('src/openai/types/').removesuffix('.py')+'.'+n+'\n'+d)
            docs.append(dict(python=p.removeprefix('src/openai/').removesuffix('.py').replace('/','.')+'.'+n,blood=name,mode=mode))
        for key,ls in by.items():
            for i in range(0,len(ls),50):
                wr(Path('src/Models/Advanced/Schema')/(key+str(i//50+1)+'.blood'),'namespace openai\n\n'+'\n\n'.join(ls[i:i+50]))
        return docs
