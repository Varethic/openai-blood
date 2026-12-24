import argparse
import ast
import hashlib
import json
import re
import tarfile
from dataclasses import dataclass, field
from pathlib import Path

Pin = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"
Root = f"openai-python-{Pin}/src/"
Reserved = set("region type namespace from match for while if else let fn pub priv in move mut return break continue test loop with where is as enum struct trait impl service layer fail fails needs provide defer true false null self Self".split())
Primitive = {"str": "str", "int": "i64", "float": "f64", "bool": "bool", "StrictStr":"str", "StrictInt":"i64", "StrictFloat":"f64", "StrictBool":"bool", "Any": "std.json.Value", "object": "std.json.Value"}

def Pascal(word):
    bits = re.split(r"[^A-Za-z0-9]+", word)
    result = "".join(s[:1].upper()+s[1:] for s in bits if s)
    return result if result and result[0].isalpha() else "Value"+result

def Camel(word):
    if word == "type":
        return "wireType"
    result = re.sub(r"_([A-Za-z0-9])", lambda m: m[1].upper(), word.strip("_"))
    return result+"Value" if result in Reserved else result

def Args(node):
    return list(node.slice.elts) if isinstance(node.slice, ast.Tuple) else [node.slice]

def Op(node):
    return ast.unparse(node.value).split(".")[-1] if isinstance(node, ast.Subscript) else ""

def Quote(text):
    return json.dumps(text, ensure_ascii=False, separators=(",", ":"))

def Short(name, key):
    if len(name) <= 100:
        return name
    return name[:44] + name[-46:] + hashlib.sha256(key.encode()).hexdigest()[:8].upper()

class Source:
    def __init__(self, path):
        self.archive = tarfile.open(path)
        self.files = set(self.archive.getnames())
        if Root+"openai/types/__init__.py" not in self.files:
            raise ValueError("Expected public pinned upstream archive")
        self.trees = {}
        self.bindings = {}

    def ModulePath(self, module):
        prefix = Root + module.replace(".", "/")
        for path in (prefix+".py", prefix+"/__init__.py"):
            if path in self.files:
                return path
        return None

    def Parse(self, module):
        if module not in self.trees:
            path = self.ModulePath(module)
            if not path:
                raise KeyError(module)
            self.trees[module] = ast.parse(self.archive.extractfile(path).read(), filename=path)
        return self.trees[module]

    def Bindings(self, module):
        if module in self.bindings:
            return self.bindings[module]
        nodes = self.Parse(module).body
        result = {}
        path = self.ModulePath(module)
        package = module.split(".") if path.endswith("/__init__.py") else module.split(".")[:-1]
        for node in nodes:
            if isinstance(node, ast.ClassDef):
                result[node.name] = ("class", node)
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                if node.value is not None:
                    result[node.target.id] = ("alias", node.value)
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if not isinstance(target, ast.Name) or target.id.startswith("__"):
                        continue
                    call = node.value
                    if isinstance(call, ast.Call) and ast.unparse(call.func).split(".")[-1] == "TypedDict" and len(call.args) >= 2 and isinstance(call.args[1], ast.Dict):
                        body = [ast.AnnAssign(target=ast.Name(id=ast.literal_eval(k), ctx=ast.Store()), annotation=v, value=None, simple=1) for k,v in zip(call.args[1].keys,call.args[1].values)]
                        synthetic = ast.ClassDef(name=target.id, bases=[ast.Name(id="TypedDict",ctx=ast.Load())], keywords=call.keywords, body=body, decorator_list=[])
                        result[target.id] = ("class", synthetic)
                    elif isinstance(call, (ast.Name, ast.Attribute, ast.Subscript, ast.BinOp)):
                        result[target.id] = ("alias", call)
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    base = package[:len(package)-node.level+1]
                    target = ".".join(base + ([node.module] if node.module else []))
                else:
                    target = node.module or ""
                for item in node.names:
                    if item.name != "*":
                        result[item.asname or item.name] = ("import", (target, item.name))
            elif isinstance(node, ast.Import):
                for item in node.names:
                    result[item.asname or item.name.split(".")[0]] = ("module", item.name)
        self.bindings[module] = result
        return result

    def Resolve(self, module, name, seen=None):
        if seen is None:
            seen = set()
        if (module,name) in seen or not module.startswith("openai.types"):
            return None
        seen = seen | {(module,name)}
        try:
            bindings = self.Bindings(module)
        except KeyError:
            return None
        parts = name.split(".")
        entry = bindings.get(parts[0])
        if entry is None:
            return None
        kind, value = entry
        if kind == "module" and len(parts)>1:
            return self.Resolve(value, ".".join(parts[1:]), seen)
        if kind == "import":
            target, imported = value
            if len(parts)>1 and self.ModulePath(target+"."+imported):
                return self.Resolve(target+"."+imported, ".".join(parts[1:]), seen)
            if len(parts)>1:
                return None
            return self.Resolve(target, imported, seen)
        if len(parts)>1:
            return None
        # Direct reexports share the canonical definition.
        if kind == "alias" and isinstance(value, (ast.Name,ast.Attribute)):
            root = self.Resolve(module, ast.unparse(value), seen)
            if root:
                return root
        return module, parts[0], kind, value

    def Classes(self, module, declaration, trail=None):
        trail = set() if trail is None else trail
        block = []
        for base in declaration.bases:
            bname=ast.unparse(base)
            if bname in ("BaseModel","TypedDict","Generic") or bname.startswith("Generic["):
                continue
            entry=self.Resolve(module,bname)
            if entry and entry[2]=="class" and (entry[0],entry[1]) not in trail:
                owner, name, _, parent=entry
                block += self.Classes(owner,parent,trail|{(owner,name)})
        block += [(module,declaration,n) for n in declaration.body if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name)]
        return list({n.target.id:(m,d,n) for m,d,n in block}.values())

    def IsDict(self,module,decl,trail=None):
        trail=set() if trail is None else trail
        if any(ast.unparse(b).split(".")[-1]=="TypedDict" for b in decl.bases) or any(k.arg=="total" for k in decl.keywords):
            return True
        for base in decl.bases:
            r=self.Resolve(module,ast.unparse(base))
            if r and r[2]=="class" and (r[0],r[1]) not in trail and self.IsDict(r[0],r[3],trail|{(r[0],r[1])}):
                return True
        return False

    def FieldInfo(self,module,decl,node):
        key=node.target.id
        for part in (node.annotation,node.value):
            if part is None:
                continue
            for c in ast.walk(part):
                if isinstance(c,ast.Call) and ast.unparse(c.func).split(".")[-1] in ("FieldInfo","Field","PropertyInfo"):
                    for k in c.keywords:
                        if k.arg=="alias" and isinstance(k.value,ast.Constant) and isinstance(k.value.value,str):
                            key=k.value.value
        annotation=node.annotation
        typed=self.IsDict(module,decl)
        if typed:
            total=next((ast.literal_eval(k.value) for k in decl.keywords if k.arg=="total"),True)
            required=(Op(annotation)=="Required") or (Op(annotation)!="NotRequired" and total)
        else:
            required=node.value is None
            if isinstance(node.value,ast.Call) and ast.unparse(node.value.func).split(".")[-1] in ("Field","FieldInfo"):
                required=not any(k.arg in ("default","default_factory") for k in node.value.keywords) and not node.value.args
        return key, annotation, typed, required

@dataclass
class Type:
    blood: str
    nullable: bool = False
    kind: str = "native"
    key: str = ""
    args: list = field(default_factory=list)

@dataclass
class Spec:
    key: str
    name: str
    mode: str = ""
    source: str = ""
    fields: list = field(default_factory=list)
    values: list = field(default_factory=list)
    arms: list = field(default_factory=list)
    inner: Type | None = None
    typedDict: bool = False

class Catalog:
    def __init__(self, source, earlier, reuseLiterals=False, scoreAmbiguous=False, deduplicate=False, semanticDeduplicate=False, qualifyBetaNames=False):
        self.qualifyBetaNames=qualifyBetaNames
        self.source=source
        self.reuseLiterals=reuseLiterals
        self.scoreAmbiguous=scoreAmbiguous
        self.deduplicate=deduplicate
        self.semanticDeduplicate=semanticDeduplicate
        self.literalPool={}
        self.equivalentAliases=[]
        self.specs={}
        self.past={entry["key"]:entry for entry in earlier}
        self.active=set()
        self.fallbacks=[]
        self.names={entry["blood"]:entry["key"] for entry in earlier}
        if self.reuseLiterals:
            for entry in earlier:
                if entry["mode"]=="literal" and entry["key"].endswith("#literal"):
                    self.literalPool.setdefault(Quote(entry["literals"]),Type(entry["blood"],False,"ref",entry["key"]))

    def Name(self,module,name,key):
        stem=Pascal(module.split(".")[-1])
        text=name if stem.lower()==name.lower() or name.lower().startswith(stem.lower()) else stem+name
        if self.qualifyBetaNames and module.startswith("openai.types.beta.") and not text.startswith("Beta"):
            text="Beta"+text
        return self.Unique("ResponseTyped"+Pascal(text),key)

    def Unique(self,name,key):
        name=Short(name,key)
        if name in self.names and self.names[name]!=key:
            name=Short(name+hashlib.sha256(key.encode()).hexdigest()[:8].upper(),key)
        self.names[name]=key
        return name

    def Reference(self,module,name,kind,node,force=False):
        key=module+"."+name
        if key in self.past:
            return Type(self.past[key]["blood"],False,"ref",key)
        if key in self.specs:
            if key in self.active and not force:
                self.fallbacks.append({"source":key,"reason":"recursive back-edge represented as JSON"})
                return Type("std.json.Value")
            return Type(self.specs[key].name,False,"ref",key)
        spec=Spec(key,self.Name(module,name,key),source=module+"#"+name)
        self.specs[key]=spec
        self.active.add(key)
        if kind=="class":
            spec.mode="record"
            spec.typedDict=self.source.IsDict(module,node)
            used=set()
            for owner,decl,fieldNode in self.source.Classes(module,node):
                wire,ann,typed,required=self.source.FieldInfo(owner,decl,fieldNode)
                ident=Camel(fieldNode.target.id)
                if ident in used:
                    raise ValueError((key,ident))
                used.add(ident)
                ft=self.Annotation(owner,ann,spec.name+Pascal(ident),key+"."+wire)
                spec.fields.append({"wire":wire,"name":ident,"type":ft,"required":required,"request":typed})
            if not spec.fields:
                self.fallbacks.append({"source":key,"reason":"empty class; object record"})
        elif kind=="alias":
            core=self.Strip(node)
            if Op(core)=="Literal":
                self.Literal(spec,Args(core))
            elif self.UnionNodes(core) is not None:
                self.Union(spec,module,self.UnionNodes(core))
            else:
                spec.mode="transparent"
                spec.inner=self.Annotation(module,core,spec.name+"Value",key+".value")
        else:
            raise ValueError((key,kind))
        self.active.remove(key)
        return Type(spec.name,False,"ref",key)

    def Strip(self,node):
        if isinstance(node,ast.Constant) and isinstance(node.value,str):
            try: return self.Strip(ast.parse(node.value,mode="eval").body)
            except SyntaxError: return node
        if Op(node) in ("Annotated","Required","NotRequired"):
            return self.Strip(Args(node)[0])
        return node

    def UnionNodes(self,node):
        node=self.Strip(node)
        if Op(node)=="Union":
            return Args(node)
        if isinstance(node,ast.BinOp) and isinstance(node.op,ast.BitOr):
            return (self.UnionNodes(node.left) or [node.left])+(self.UnionNodes(node.right) or [node.right])
        return None

    def Anonymous(self,module,node,scope,key,kind):
        sig=None
        if self.reuseLiterals and kind=="literal":
            values=[ast.literal_eval(x) for x in Args(node)]
            if all(type(v) in (str,int,bool) for v in values):
                sig=Quote(list(dict.fromkeys(values)))
                if sig in self.literalPool:
                    return self.literalPool[sig]
        if key in self.past:
            return Type(self.past[key]["blood"],False,"ref",key)
        if key in self.specs:
            return Type(self.specs[key].name,False,"ref",key)
        spec=Spec(key,self.Unique(scope,key),source=module+"#"+key.split(".")[-1])
        self.specs[key]=spec
        if kind=="literal":
            self.Literal(spec,Args(node))
        else:
            self.Union(spec,module,self.UnionNodes(node))
        value=Type(spec.name,False,"ref",key)
        if sig is not None:
            self.literalPool[sig]=value
        return value

    def Literal(self,spec,nodes):
        values=[ast.literal_eval(n) for n in nodes]
        if not all(type(v) in (str,int,bool) for v in values):
            spec.mode="transparent"
            spec.inner=Type("std.json.Value")
            self.fallbacks.append({"source":spec.key,"reason":"non scalar literal"})
            return
        spec.mode="literal"
        spec.values=list(dict.fromkeys(values))

    def Union(self,spec,module,nodes):
        nodes=[self.Strip(x) for x in nodes]
        null=any(isinstance(x,ast.Constant) and x.value is None for x in nodes)
        nodes=[x for x in nodes if not (isinstance(x,ast.Constant) and x.value is None)]
        if any(ast.unparse(x) in ("object","Any","builtins.object") for x in nodes):
            spec.mode="transparent"
            spec.inner=Type("std.json.Value",null)
            return
        literalNodes=[x for x in nodes if Op(x)=="Literal"]
        # An unrestricted string already covers the listed string literals.
        if any(ast.unparse(x)=="str" for x in nodes):
            nodes=[x for x in nodes if not (Op(x)=="Literal" and all(isinstance(ast.literal_eval(y),str) for y in Args(x)))]
        types=[]
        for i,node in enumerate(nodes):
            label=ast.unparse(node).split(".")[-1] if isinstance(node,(ast.Name,ast.Attribute)) else ("Literal" if Op(node)=="Literal" else (Op(node) or "Choice"))
            value=self.Annotation(module,node,spec.name+Pascal(label)+str(i+1),spec.key+".arm"+str(i+1))
            if value.nullable:
                null=True
                value=Type(value.blood,False,value.kind,value.key,value.args)
            if all(t.blood!=value.blood for _,t in types):
                types.append((Pascal(label),value))
        if null:
            # A standalone named nullable alias is wire transparent; fields may
            # wrap it separately when an actual requirement demands presence.
            if len(types)==1:
                spec.mode="transparent"
                spec.inner=Type(types[0][1].blood,True,types[0][1].kind,types[0][1].key,types[0][1].args)
                return
            types.append(("Null",Type("std.json.Value",True,"null")))
        if len(types)==1:
            spec.mode="transparent";spec.inner=types[0][1];return
        if not types:
            spec.mode="transparent";spec.inner=Type("std.json.Value");return
        spec.mode="union"
        used=set()
        for i,(label,value) in enumerate(types):
            variant=label if label not in used else label+str(i+1)
            used.add(variant)
            spec.arms.append((variant,value))

    def Annotation(self,module,node,scope,key):
        node=self.Strip(node)
        if Op(node)=="Optional":
            value=self.Annotation(module,Args(node)[0],scope,key)
            return Type(value.blood,True,value.kind,value.key,value.args)
        un=self.UnionNodes(node)
        if un is not None:
            nodes=[x for x in un if not (isinstance(x,ast.Constant) and x.value is None)]
            nullable=len(nodes)!=len(un)
            if self.semanticDeduplicate:
                # An unrestricted scalar/object already includes its literal
                # subset. Do not create or reuse a misleading semantically
                # unrelated transparent wrapper for an anonymous open field.
                if any(ast.unparse(x) in ("object","Any","builtins.object") for x in nodes):
                    return Type("std.json.Value",nullable)
                if any(ast.unparse(x)=="str" for x in nodes) and all(ast.unparse(x)=="str" or (Op(x)=="Literal" and all(isinstance(ast.literal_eval(y),str) for y in Args(x))) for x in nodes):
                    return Type("str",nullable)
            if len(nodes)==1:
                value=self.Annotation(module,nodes[0],scope,key)
                return Type(value.blood,nullable or value.nullable,value.kind,value.key,value.args)
            if nullable:
                node=ast.Subscript(value=ast.Name(id="Union",ctx=ast.Load()),slice=ast.Tuple(elts=nodes,ctx=ast.Load()),ctx=ast.Load())
            value=self.Anonymous(module,node,scope,key+"#union","union")
            return Type(value.blood,nullable,value.kind,value.key,value.args)
        if Op(node)=="Literal":
            return self.Anonymous(module,node,scope,key+"#literal","literal")
        if Op(node) in ("List","list","Iterable","Sequence","SequenceNotStr","Collection","Set","set"):
            item=self.Annotation(module,Args(node)[0],scope+"Item",key+".item")
            return Type("Vec<"+self.Inner(item)+">",False,"vec",args=[item])
        if Op(node) in ("Dict","dict","Mapping","MutableMapping") and len(Args(node))==2 and ast.unparse(Args(node)[0])=="str":
            item=self.Annotation(module,Args(node)[1],scope+"Value",key+".value")
            return Type("Map<str, "+self.Inner(item)+">",False,"map",args=[item])
        text=ast.unparse(node)
        if text.split(".")[-1] in Primitive:
            return Type(Primitive[text.split(".")[-1]])
        if isinstance(node,ast.Constant) and node.value is None:
            return Type("std.json.Value",True)
        found=self.source.Resolve(module,text)
        if found:
            return self.Reference(*found)
        self.fallbacks.append({"source":key,"annotation":text,"reason":"unresolved or unsupported annotation; JSON"})
        return Type("std.json.Value")

    def Inner(self,value):
        return "Option<"+value.blood+">" if value.nullable else value.blood

    def FieldType(self,f,presence=True):
        t=f["type"]
        if f["required"]:
            return ("DataRequiredNullable<"+t.blood+">") if t.nullable else t.blood
        if f["request"] and t.nullable and presence:
            return "DataOptionalField<"+t.blood+">"
        if f["request"] and t.nullable:
            return "Option<Option<"+t.blood+">>"
        return "Option<"+t.blood+">"

    def Presence(self,f):
        return f["request"] and not f["required"] and f["type"].nullable

    def NonNullOptional(self,f):
        return f["request"] and not f["required"] and not f["type"].nullable

    def NeedsImpl(self,spec):
        return any(self.Presence(f) or self.NonNullOptional(f) for f in spec.fields)

    def FieldLines(self,spec,presence=True,attrs=True):
        lines=[]
        for f in spec.fields:
            annotation=[]
            if f["wire"]!=f["name"]:
                annotation.append("rename: "+Quote(f["wire"]))
            if not f["required"] and f["request"]:
                annotation.append("omit_empty")
            if attrs and annotation:
                lines.append("    @std.Json("+", ".join(annotation)+")")
            default="" if f["required"] else (" = .Missing" if presence and self.Presence(f) else " = .None")
            lines.append("    pub "+f["name"]+": "+self.FieldType(f,presence)+default)
        return lines

    def CopyRecord(self,spec):
        # Only small concrete numeric records are marked Copy. Generic/union
        # values keep normal Blood move/borrow semantics.
        def Small(f, trail=None):
            trail=set() if trail is None else trail
            t=f["type"]
            item=self.specs.get(t.key)
            before=self.past.get(t.key)
            if t.blood in ("i64","u64","f64","bool") or (item and item.mode=="literal") or (before and before["mode"]=="literal"):
                return True
            if self.reuseLiterals and item and item.mode=="record" and item.key not in trail:
                return len(item.fields)<=3 and all(Small(k,trail|{item.key}) for k in item.fields)
            if self.semanticDeduplicate and before:
                return self.TypeCopies(t)
            return False
        return bool(spec.fields) and len(spec.fields)<=8 and all(Small(f,{spec.key}) for f in spec.fields)

    def TypeCopies(self,t):
        if t.blood in ("i64","u64","f64","bool"):
            return True
        current=self.specs.get(t.key)
        if current:
            if current.mode=="literal":
                return True
            return current.mode=="record" and self.CopyRecord(current) and (self.reuseLiterals or not self.NeedsImpl(current))
        before=self.past.get(t.key)
        if not before:
            return False
        if before.get("mode")=="literal" or before.get("literals"):
            return True
        if self.semanticDeduplicate:
            target=before
            if before.get("equivalentTo"):
                target=self.past.get(before["equivalentTo"],before)
            if "copyDeclared" in target:
                return target["copyDeclared"]
            if target.get("_reuseLiterals") and target.get("mode")=="record":
                byBlood={e["blood"]:e for e in self.past.values() if e.get("mode")!="wire-equivalent"}
                def SmallPrevious(f,trail):
                    name=f["blood"]
                    while any(name.startswith(w) and name.endswith(">") for w in ("Option<","DataRequiredNullable<","DataOptionalField<")):
                        name=name[name.index("<")+1:-1]
                    if name in ("i64","u64","f64","bool"):
                        return True
                    candidate=byBlood.get(name)
                    if not candidate:
                        return False
                    if candidate.get("mode")=="literal" or candidate.get("literals"):
                        return True
                    return candidate.get("mode")=="record" and candidate.get("_origin")==target.get("_origin") and name not in trail and len(candidate.get("fields",[]))<=3 and all(SmallPrevious(item,trail|{name}) for item in candidate["fields"])
                fields=target.get("fields",[])
                return bool(fields) and len(fields)<=8 and all(SmallPrevious(f,{target["blood"]}) for f in fields)
        if before.get("mode")=="record":
            fields=before.get("fields",[])
            # Previously emitted, non-custom primitive/literal records used the
            # same CopyRecord rule; don't assume other imported types copy.
            if not fields or len(fields)>8 or any(f["request"] and not f["required"] for f in fields):
                return False
            literals={e["blood"] for e in self.past.values() if e.get("mode")=="literal" or e.get("literals")}
            def Small(f):
                name=f["blood"]
                for wrapper in ("Option<","DataRequiredNullable<"):
                    if name.startswith(wrapper) and name.endswith(">"):
                        name=name[len(wrapper):-1]
                return name in ("i64","u64","f64","bool") or name in literals
            return all(Small(f) for f in fields)
        return False

    def Record(self,spec):
        n=spec.name
        copy=", Copy" if self.CopyRecord(spec) else ""
        if not self.NeedsImpl(spec):
            return ["@derive(std.Json"+copy+")","pub struct "+n+" {",*self.FieldLines(spec),"}",""]
        w=n+"Wire"
        wireDerive="@derive(std.Json"+(copy if self.reuseLiterals else "")+")"
        publicDerive=["@derive(Copy)"] if self.reuseLiterals and copy else []
        lines=[*publicDerive,"pub struct "+n+" {",*self.FieldLines(spec,attrs=False),"}","",wireDerive,"priv struct "+w+" {",*self.FieldLines(spec,presence=False),"}","",
            "impl std.Json for "+n+" {",
            "    fn to_json(x: Self, mut out: [u8], mut at: u64) {",
            "        let wire = "+w+" {"]
        for f in spec.fields:
            ident=f["name"]
            expr="EncodeDataField(x."+ident+")" if self.Presence(f) else ("x."+ident if self.TypeCopies(f["type"]) else "x."+ident+".clone()")
            lines.append("            "+ident+": "+expr+",")
        lines += ["        }","        wire.to_json(mut out, mut at)","    }",
            "    fn from_json(bytes: [u8], mut at: u64) -> Self fails { std.json.Bad } { "+n+".from_json_at(bytes, mut at, 0)? }",
            "    fn from_json_at(bytes: [u8], mut at: u64, depth: u64) -> Self fails { std.json.Bad } {",
            "        let start = at"]
        if all(self.Presence(f) for f in spec.fields):
            lines += ["        let obj = std.json.Value.from_json_at(bytes, mut at, depth)?",
                      "        if !obj.is_object() { fail std.json.Bad { at: start, expected: "+Quote(n)+", found: .Other } }"]
        else:
            lines += ["        let wire = "+w+".from_json_at(bytes, mut at, depth)?",
                      "        let scanAt = start",
                      "        let obj = std.json.Value.from_json_at(bytes, mut scanAt, depth)?"]
        for f in spec.fields:
            if self.NonNullOptional(f):
                lines.append("        if obj.get_view("+Quote(f["wire"])+") is .Some(std.json.Value.Null) { fail std.json.Bad { at: start, expected: "+Quote(f["wire"]+" is optional but not nullable")+", found: .Null } }")
        lines.append("        "+n+" {")
        for f in spec.fields:
            ident=f["name"]
            expr="ReadDataField<"+f["type"].blood+">(obj, "+Quote(f["wire"])+")?" if self.Presence(f) else "wire."+ident
            lines.append("            "+ident+": "+expr+",")
        lines += ["        }","    }",
            "    fn absent() -> Self fails { std.json.Bad } { fail std.json.Bad { at: 0, expected: "+Quote(n)+", found: .Missing } }","}",""]
        return lines

    def LiteralArms(self,spec):
        used=set()
        res=[]
        for i,v in enumerate(spec.values):
            label=Pascal(str(v)) if type(v)==str else ("TrueValue" if v is True else ("FalseValue" if v is False else Pascal("Number"+str(v))))
            if label in ("Self","True","False","None"):
                label += "Value"
            if label in used:
                label+=str(i+1)
            used.add(label)
            res.append((label,v))
        return res

    def LiteralModel(self,spec):
        n=spec.name
        arms=self.LiteralArms(spec)
        out=["@derive(std.Eq, Copy)","pub enum "+n+" { "+", ".join(k for k,v in arms)+" }","","impl std.Json for "+n+" {",
            "    fn to_json(x: Self, mut out: [u8], mut at: u64) {","        match x {"]
        for k,v in arms:
            expr=("std.json.put_str(mut out, mut at, "+Quote(v)+")") if isinstance(v,str) else (Quote(v)+".to_json(mut out, mut at)")
            out.append("            ."+k+" => "+expr+",")
        out += ["        }","    }","    fn from_json(bytes: [u8], mut at: u64) -> Self fails { std.json.Bad } { "+n+".from_json_at(bytes, mut at, 0)? }",
                "    fn from_json_at(bytes: [u8], mut at: u64, depth: u64) -> Self fails { std.json.Bad } {",
                "        let begin = at","        let value = std.json.Value.from_json_at(bytes, mut at, depth)?"]
        for k,v in arms:
            if isinstance(v,str):
                cond="value.as_str() == .Some("+Quote(v)+")"
            elif type(v)==int:
                cond="value.as_i64() == .Some("+str(v)+")"
            else:
                cond="value.as_bool() == .Some("+Quote(v)+")"
            out.append("        if "+cond+" { return ."+k+" }")
        out += ["        fail std.json.Bad { at: begin, expected: "+Quote(n)+", found: .Other }","    }",
                "    fn absent() -> Self fails { std.json.Bad } { fail std.json.Bad { at: 0, expected: "+Quote(n)+", found: .Missing } }","}",""]
        return out

    def Tags(self,value):
        spec=self.specs.get(value.key)
        if spec and spec.mode=="record":
            for f in spec.fields:
                if f["wire"]=="type" and f["required"]:
                    lit=self.specs.get(f["type"].key)
                    if lit and lit.mode=="literal" and all(isinstance(v,str) for v in lit.values):
                        return lit.values
                    before=self.past.get(f["type"].key)
                    if before and before.get("literals") and all(isinstance(v,str) for v in before["literals"]):
                        return before["literals"]
        prev=self.past.get(value.key)
        return prev.get("wireTags",[]) if prev else []

    def PossibleTags(self,t):
        current=self.specs.get(t.key)
        if current and current.mode=="record":
            for f in current.fields:
                if f["wire"]=="type":
                    lit=self.specs.get(f["type"].key)
                    if lit and lit.mode=="literal" and all(isinstance(v,str) for v in lit.values):
                        return lit.values
                    before=self.past.get(f["type"].key)
                    if before and before.get("literals") and all(isinstance(v,str) for v in before["literals"]):
                        return before["literals"]
        previous=self.past.get(t.key)
        if previous:
            if previous.get("possibleWireTags"):
                return previous["possibleWireTags"]
            if previous.get("wireTags"):
                return previous["wireTags"]
            for f in previous.get("fields",[]):
                if f["wire"]=="type":
                    name=f["blood"]
                    while any(name.startswith(w) and name.endswith(">") for w in ("Option<","DataRequiredNullable<","DataOptionalField<")):
                        name=name[name.index("<")+1:-1]
                    for other in self.past.values():
                        if other["blood"]==name and other.get("literals") and all(isinstance(v,str) for v in other["literals"]):
                            return other["literals"]
        return self.Tags(t)

    def WireFields(self,t):
        current=self.specs.get(t.key)
        if current and current.mode=="record":
            return [f["wire"] for f in current.fields]
        before=self.past.get(t.key)
        return [f["wire"] for f in before.get("fields",[])] if before else []

    def UnionModel(self,spec):
        n=spec.name
        lines=["pub enum "+n+" {"]
        for variant,t in spec.arms:
            lines.append("    "+variant+("" if t.kind=="null" else "("+t.blood+")")+",")
        lines += ["}","","impl std.Json for "+n+" {",
            "    fn to_json(x: Self, mut out: [u8], mut at: u64) {","        match x {"]
        for variant,t in spec.arms:
            expr=".Null => std.json.Value.Null.to_json(mut out, mut at)" if t.kind=="null" else "."+variant+"(v) => v.to_json(mut out, mut at)"
            lines.append("            "+expr+",")
        lines += ["        }","    }","    fn from_json(bytes: [u8], mut at: u64) -> Self fails { std.json.Bad } { "+n+".from_json_at(bytes, mut at, 0)? }",
            "    fn from_json_at(bytes: [u8], mut at: u64, depth: u64) -> Self fails { std.json.Bad } {",
            "        let begin = at","        let raw = std.json.raw_value_at(bytes, mut at, depth)?"]
        tagged=[(variant,t,self.Tags(t)) for variant,t in spec.arms]
        allTags=all(tags for _,_,tags in tagged)
        tagCount={}
        for _,_,tags in tagged:
            for tag in tags:
                tagCount[tag]=tagCount.get(tag,0)+1
        score=self.scoreAmbiguous and ((allTags and any(v>1 for v in tagCount.values())) or (not allTags and sum(bool(self.WireFields(t)) for _,t,_ in tagged)>1))
        if allTags or score:
            lines.append("        let obj = std.json.decode<std.json.Value>(raw)?")
        if allTags or (score and self.semanticDeduplicate and any(self.PossibleTags(t) for _,t,_ in tagged)):
            lines.append("        let kind: Option<str> = match obj.get_view(\"type\") { .Some(v) => v.as_str(), .None => .None }")
        if score:
            lines+=["        let best: Option<"+n+"> = .None","        let bestScore: u64 = 0"]
            if self.semanticDeduplicate:
                lines.append("        let bestExact: bool = false")
        for variant,t,tags in tagged:
            if t.kind=="null":
                lines.append("        if raw == \"null\" { return .Null }");continue
            if score:
                fields=self.WireFields(t)
                fieldNames=Quote(fields)
                conditional="let score = ResponseTypedMatchFields(obj, "+fieldNames+")"
                if self.semanticDeduplicate:
                    attempt="if (try std.json.decode<"+t.blood+">(raw)) is .Ok(value) { "+conditional+"; let exact = ResponseTypedWireExact(obj, value); if best.is_none() || (exact && !bestExact) || (exact == bestExact && score > bestScore) { best = .Some(."+variant+"(move value)); bestScore = score; bestExact = exact } }"
                else:
                    attempt="if (try std.json.decode<"+t.blood+">(raw)) is .Ok(value) { "+conditional+"; if best.is_none() || score > bestScore { best = .Some(."+variant+"(move value)); bestScore = score } }"
            else:
                attempt="if (try std.json.decode<"+t.blood+">(raw)) is .Ok(value) { return ."+variant+"(move value) }"
            possible=self.PossibleTags(t) if self.semanticDeduplicate else tags
            if allTags or (score and self.semanticDeduplicate and possible):
                cond=" || ".join("kind == .Some("+Quote(v)+")" for v in possible)
                if not tags:
                    cond="kind.is_none() || "+cond
                lines.append("        if "+cond+" { "+attempt+" }")
            else:
                lines.append("        "+attempt)
        if score:
            lines.append("        if best is .Some(value) { return move value }")
        lines += ["        fail std.json.Bad { at: begin, expected: "+Quote(n)+", found: .Other }","    }","    fn absent() -> Self fails { std.json.Bad } { fail std.json.Bad { at: 0, expected: "+Quote(n)+", found: .Missing } }","}",""]
        return lines

    def Fingerprint(self, spec, cache, visiting):
        if spec.key in cache:
            return cache[spec.key]
        if spec.key in visiting:
            return ("recursive",spec.key)
        visiting=visiting|{spec.key}
        def T(t):
            if t.kind in ("vec","map"):
                return (t.kind,t.nullable,T(t.args[0]))
            if t.key in self.specs:
                return ("ref",t.nullable,self.Fingerprint(self.specs[t.key],cache,visiting))
            return ("native",t.blood,t.nullable)
        if spec.mode=="record":
            result=("record",tuple((f["wire"],f["name"],f["required"],f["request"],T(f["type"])) for f in spec.fields))
        elif spec.mode=="literal":
            result=("literal",tuple((type(v).__name__,v) for v in spec.values))
        elif spec.mode=="union":
            result=("union",tuple((v,T(t)) for v,t in spec.arms))
        else:
            result=("transparent",T(spec.inner))
        cache[spec.key]=result
        return result

    def Deduplicate(self, protected):
        if not self.deduplicate:
            return
        cache={}
        groups={}
        for spec in self.specs.values():
            signature=self.Fingerprint(spec,cache,set())
            if self.semanticDeduplicate:
                # Identical wire structure alone does not make an image-size
                # alias an appropriate model-ID type. For untagged shapes
                # additionally require corresponding semantic source names.
                tag=self.Tags(Type(spec.name,False,"ref",spec.key))
                if tag:
                    semantic=("tag",tuple(tag))
                else:
                    sourceName=spec.source.split("#")[-1]
                    semantic=("named",re.sub(r"^(?:Beta)?(?:Response)?","",sourceName))
                    if spec.mode=="transparent" and spec.key.endswith("#union"):
                        semantic=("anonymous",spec.key)
                signature=(semantic,signature)
            groups.setdefault(signature,[]).append(spec)
        replacements={}
        for group in groups.values():
            if len(group)<2:
                continue
            # A public root keeps its named native declaration, even when an
            # unrelated upstream class happens to have the same wire shape.
            targets=[s for s in group if s.key in protected]
            winner=targets[0] if targets else group[0]
            for other in group:
                if other.key!=winner.key and other.key not in protected:
                    replacements[other.key]=winner.key
                    self.equivalentAliases.append((other,winner))
        def Rewrite(t):
            if t.kind in ("vec","map"):
                child=Rewrite(t.args[0])
                blood="Vec<"+self.Inner(child)+">" if t.kind=="vec" else "Map<str, "+self.Inner(child)+">"
                return Type(blood,t.nullable,t.kind,t.key,[child])
            if t.key in replacements:
                target=self.specs[replacements[t.key]]
                return Type(target.name,t.nullable,t.kind,target.key,t.args)
            return t
        for spec in self.specs.values():
            spec.arms=[(v,Rewrite(t)) for v,t in spec.arms]
            if spec.inner is not None:
                spec.inner=Rewrite(spec.inner)
            for f in spec.fields:
                f["type"]=Rewrite(f["type"])
        for key in replacements:
            del self.specs[key]

    def AliasEntries(self):
        output=[]
        for source,target in self.equivalentAliases:
            entry=self.Entry(target)
            entry.update({"key":source.key,"canonical":source.source,"mode":"wire-equivalent","equivalentTo":target.key})
            output.append(entry)
        return output

    def Render(self,spec):
        if spec.mode=="record":
            return self.Record(spec)
        if spec.mode=="literal":
            return self.LiteralModel(spec)
        if spec.mode=="union":
            return self.UnionModel(spec)
        return ["@derive(std.Json)","@std.Json(transparent)","pub struct "+spec.name+" {","    pub value: "+self.Inner(spec.inner),"}",""]

    def Example(self,t,full=False,trail=None):
        trail=set() if trail is None else trail
        if t.kind=="vec": return [self.Example(t.args[0],False,trail)] if full else []
        if t.kind=="map": return {"fixture":self.Example(t.args[0],False,trail)} if full else {}
        if t.kind=="null":return None
        if t.key in trail:return None
        spec=self.specs.get(t.key)
        if spec:
            trail=trail|{t.key}
            if spec.mode=="literal":return spec.values[0]
            if spec.mode=="union":return self.Example(spec.arms[0][1],full,trail)
            if spec.mode=="transparent":return self.Example(spec.inner,full,trail)
            if spec.mode=="record":
                result={}
                for f in spec.fields:
                    if f["required"] or full:
                        result[f["wire"]]=self.Example(f["type"],full,trail)
                    elif not f["request"]:
                        result[f["wire"]]=None
                return result
        if t.key in self.past:
            return self.past[t.key]["sample"]
        return {"str":"fixture","i64":7,"f64":0.5,"bool":True,"std.json.Value":{"fixture":True}}.get(t.blood,{"fixture":True})

    def Tests(self,spec):
        n=spec.name
        fixtures=[]
        if spec.mode=="literal":
            fixtures=spec.values
        elif spec.mode=="union":
            fixtures=[self.Example(t,True) for _,t in spec.arms]
        else:
            val=Type(n,False,"ref",spec.key)
            fixtures=[self.Example(val,True)]
            if spec.mode=="record" and any(not f["required"] for f in spec.fields):
                fixtures.append(self.Example(val,False))
            if spec.mode=="record":
                for f in spec.fields:
                    if (f["required"] and f["type"].nullable) or self.Presence(f):
                        null=dict(fixtures[0]);null[f["wire"]]=None;fixtures.append(null)
        lines=["test "+Quote(n+"Codec")+" {"]
        seen=set()
        cases=0
        chunk=1
        for i,fixture in enumerate(fixtures):
            raw=Quote(fixture)
            if raw in seen:
                continue
            seen.add(raw)
            if self.semanticDeduplicate and cases>0 and cases%12==0:
                lines += ["}",""]
                chunk+=1
                lines.append("test "+Quote(n+"Codec"+str(chunk))+" {")
            cases+=1
            lines += ["    let raw"+str(i)+" = r##\""+raw+"\"##",
                "    let value"+str(i)+" = std.json.decode<"+n+">(raw"+str(i)+")?",
                "    let encoded"+str(i)+" = std.json.encode(value"+str(i)+")",
                "    let again"+str(i)+" = std.json.decode<"+n+">(encoded"+str(i)+")?",
                "    assert std.json.encode(again"+str(i)+") == encoded"+str(i),
                ("    assert ResponseTypedWireEqual(std.json.decode<std.json.Value>(encoded"+str(i)+")?,std.json.decode<std.json.Value>(raw"+str(i)+")?)" if self.semanticDeduplicate else "    assert std.json.encode(std.json.decode<std.json.Value>(encoded"+str(i)+")?) == std.json.encode(std.json.decode<std.json.Value>(raw"+str(i)+")?)")]
            if spec.mode=="literal":
                lines.append("    assert encoded"+str(i)+" == raw"+str(i))
            elif spec.mode=="union" and isinstance(fixture,dict) and "type" in fixture:
                matching=[v for v,t in spec.arms if fixture["type"] in (self.PossibleTags(t) if self.semanticDeduplicate else self.Tags(t))]
                if len(matching)==1:
                    lines.append("    assert value"+str(i)+" is ."+matching[0]+"(_)")
        lines += ["}",""]
        if spec.mode=="literal" and all(isinstance(v,str) for v in spec.values):
            unknown=Quote("unknown_fixture_discriminator")
            lines += ["test "+Quote(n+"RejectUnknown")+" {", '    let bad = try std.json.decode<'+n+'>(r##"'+unknown+'"##)', "    assert bad is .Err(_)", "}",""]
        if spec.mode=="record":
            invalid=[]
            for f in spec.fields:
                if f["required"]:
                    bad=dict(fixtures[0]);bad.pop(f["wire"]);invalid.append(bad)
                elif self.NonNullOptional(f):
                    bad=dict(fixtures[0]);bad[f["wire"]]=None;invalid.append(bad)
            if invalid:
                lines.append("test "+Quote(n+"Required")+" {")
                for i,bad in enumerate(invalid):
                    if self.semanticDeduplicate and i>0 and i%24==0:
                        lines+=["}",""]
                        lines.append("test "+Quote(n+"Required"+str(i//24+1))+" {")
                    lines += ['    let result'+str(i)+' = try std.json.decode<'+n+'>(r##"'+Quote(bad)+'"##)', "    assert result"+str(i)+" is .Err(_)"]
                lines += ["}",""]
        return lines

    def Entry(self,spec):
        t=Type(spec.name,False,"ref",spec.key)
        entry={"key":spec.key,"canonical":spec.source,"blood":spec.name,"mode":spec.mode,"sample":self.Example(t),"wireTags":self.Tags(t),
                "fields":[{"wire":f["wire"],"blood":self.FieldType(f),"required":f["required"],"request":f["request"],"nullable":f["type"].nullable} for f in spec.fields],
                "arms":[{"variant":v,"blood":a.blood,"wireTags":self.Tags(a)} for v,a in spec.arms],"literals":spec.values}
        if self.semanticDeduplicate:
            entry["copyDeclared"]=(spec.mode=="literal" or (spec.mode=="record" and self.CopyRecord(spec) and (self.reuseLiterals or not self.NeedsImpl(spec))))
            entry["possibleWireTags"]=self.PossibleTags(t)
        return entry

def Write(root,path,content):
    p=root/path
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("x",encoding="utf-8",newline="\n") as f:
        f.write(content.rstrip()+"\n")

def Main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--archive",required=True,type=Path)
    cli.add_argument("--roots",required=True,type=Path)
    cli.add_argument("--output",required=True,type=Path)
    cli.add_argument("--label",required=True)
    cli.add_argument("--previous",action="append",type=Path,default=[])
    cli.add_argument("--reuse-literals",action="store_true")
    cli.add_argument("--score-ambiguous",action="store_true")
    cli.add_argument("--deduplicate",action="store_true")
    cli.add_argument("--semantic-deduplicate",action="store_true")
    cli.add_argument("--qualify-beta-names",action="store_true")
    args=cli.parse_args()
    if not re.fullmatch("[A-Za-z0-9]+",args.label):
        raise ValueError("Label must be alphanumeric")
    if args.output.exists() and any(args.output.iterdir()):
        raise ValueError("Use a new or empty output directory; generation never overwrites")
    earlier=[]
    for p in args.previous:
        document=json.loads(p.read_text())
        for entry in document["models"]+document.get("equivalentAliases",[]):
            copied=dict(entry)
            if args.semantic_deduplicate:
                copied["_origin"]=str(p)
                copied["_reuseLiterals"]=document.get("generationOptions",{}).get("reuseLiterals",False)
            earlier.append(copied)
    src=Source(args.archive)
    catalog=Catalog(src,earlier,args.reuse_literals,args.score_ambiguous,args.deduplicate,args.semantic_deduplicate,args.qualify_beta_names)
    public=[]
    protected=set()
    roots=json.loads(args.roots.read_text())
    for ref in roots:
        m,n=ref.rsplit(".",1)
        d=src.Resolve(m,n)
        if not d:
            raise ValueError("Unresolved public root "+ref)
        t=catalog.Reference(*d,force=True)
        protected.add(t.key)
        public.append({"upstream":ref,"canonical":d[0]+"."+d[1],"binding":t.blood,"mode":"direct typed codec"})
    catalog.Deduplicate(protected)
    items=list(catalog.specs.values())
    for start in range(0,len(items),25):
        shard=items[start:start+25]
        suffix=args.label+str(start//25+1)
        models=["namespace openai",""];tests=["namespace openai",""]
        for spec in shard:
            models+=catalog.Render(spec)
            tests+=catalog.Tests(spec)
        Write(args.output,Path("src/Models/ResponseTyped"+suffix+".blood"),"\n".join(models))
        if not args.semantic_deduplicate:
            Write(args.output,Path("tests/ResponseTyped"+suffix+"Tests.blood"),"\n".join(tests))
    if args.semantic_deduplicate:
        testLines=["namespace openai",""]
        testCount=0
        testShard=1
        for spec in items:
            block=catalog.Tests(spec)
            amount=sum(line.startswith("test ") for line in block)
            if testCount and testCount+amount>48:
                Write(args.output,Path("tests/ResponseTyped"+args.label+str(testShard)+"Tests.blood"),"\n".join(testLines))
                testLines=["namespace openai",""];testCount=0;testShard+=1
            testLines+=block
            testCount+=amount
        if testCount:
            Write(args.output,Path("tests/ResponseTyped"+args.label+str(testShard)+"Tests.blood"),"\n".join(testLines))
    doc={"upstreamCommit":Pin,"scope":"Native typed wire records, literals, unions and explicit field-presence models. Recursive back edges and unresolved annotations are documented dynamic JSON, not claimed full equivalence.","publicReferences":public,"models":[catalog.Entry(s) for s in items],"fallbacks":catalog.fallbacks}
    if args.reuse_literals or args.score_ambiguous or args.deduplicate or args.semantic_deduplicate:
        doc["generationOptions"]={"reuseLiterals":args.reuse_literals,"scoreAmbiguous":args.score_ambiguous,"deduplicate":args.deduplicate}
        if args.semantic_deduplicate:
            doc["generationOptions"]["semanticDeduplicate"]=True
        if args.qualify_beta_names:
            doc["generationOptions"]["qualifyBetaNames"]=True
        doc["equivalentAliases"]=catalog.AliasEntries()
    Write(args.output,Path("docs/ResponseTyped"+args.label+".json"),json.dumps(doc,ensure_ascii=False,indent=2))
    print(f"{len(public)} public references, {len(items)} models, {len(catalog.fallbacks)} explicit dynamic fallbacks")

if __name__=="__main__":
    Main()
