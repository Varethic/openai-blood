import argparse
import ast
from functools import lru_cache
import json
from pathlib import Path
import tarfile

Parser = argparse.ArgumentParser(description="Generate pinned Blood response shape declarations and tests into a fresh output directory.")
Parser.add_argument("archive", type=Path)
Parser.add_argument("output", type=Path)
Args = Parser.parse_args()
Archive = tarfile.open(Args.archive)
ExpectedRoot = "openai-python-3e432ed070623e8b2ea7e131d06b297ca0d36b73"
if Archive.getnames()[0] != ExpectedRoot:
    raise SystemExit("Expected an archive rooted at the recorded OpenAI Python SDK commit.")
TypeRoot = ExpectedRoot + "/src/openai/types/"
OutputRoot = Args.output.resolve()
if OutputRoot.exists() and any(OutputRoot.iterdir()):
    raise SystemExit("Use a new or empty output directory; generation never overwrites files.")
OutputRoot.mkdir(parents=True, exist_ok=True)
Groups = [
    ("ResponseOutput", "responses/response_output_item", "ResponseOutputItem"),
    ("ResponseInput", "responses/response_input_item", "ResponseInputItem"),
    ("ResponseItem", "responses/response_item", "ResponseItem"),
    ("ResponseInputParam", "responses/response_input_item_param", "ResponseInputItemParam"),
    ("ResponseTool", "responses/tool", "Tool"),
    ("ResponseToolParam", "responses/tool_param", "ToolParam"),
    ("ResponseInputContent", "responses/response_input_content", "ResponseInputContent"),
    ("ReturnedResponseInputContent", "responses/response_returned_input_content", "ResponseReturnedInputContent"),
    ("ResponseOutputContent", "responses/response_output_message", "Content"),
    ("ResponseUserInputContent", "responses/response_user_input_content", "ResponseUserInputContent"),
    ("ResponseWebsocketInput", "responses/response_websocket_input_item", "ResponseWebsocketInputItem"),
    ("BetaResponseOutput", "beta/beta_response_output_item", "BetaResponseOutputItem"),
    ("BetaResponseInput", "beta/beta_response_input_item", "BetaResponseInputItem"),
    ("BetaResponseItem", "beta/beta_response_item", "BetaResponseItem"),
    ("BetaResponseInputParam", "beta/beta_response_input_item_param", "BetaResponseInputItemParam"),
    ("BetaResponseTool", "beta/beta_tool", "BetaTool"),
    ("BetaResponseToolParam", "beta/beta_tool_param", "BetaToolParam"),
    ("BetaResponseInputContent", "beta/beta_response_input_content", "BetaResponseInputContent"),
    ("BetaResponseOutputContent", "beta/beta_response_output_message", "Content"),
    ("BetaResponseWebsocketInput", "beta/beta_response_websocket_input_item", "BetaResponseWebsocketInputItem"),
    ("ConversationItem", "conversations/conversation_item", "ConversationItem"),
    ("ConversationInputParam", "conversations/conversation_input_item_param", "ConversationInputItemParam"),
]

@lru_cache(None)
def Read(module):
    return ast.parse(Archive.extractfile(TypeRoot + module + ".py").read().decode())

def LocalImport(module, node):
    if not node.module:
        return None
    if not node.level:
        if node.module.startswith("openai.types."):
            return node.module.removeprefix("openai.types.").replace(".", "/")
        return None
    parts = module.split("/")[:-1]
    if len(parts) < node.level - 1:
        return None
    if node.level > 1:
        parts = parts[:-(node.level - 1)]
    return "/".join(parts + node.module.split("."))

@lru_cache(None)
def Resolve(module, name):
    for node in Read(module).body:
        if isinstance(node, ast.ClassDef) and node.name == name:
            return module, node
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == name:
            return module, node
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets) and isinstance(node.value,ast.Call) and ast.unparse(node.value.func)=="TypedDict":
            literal=node.value.args[1]
            if not isinstance(literal,ast.Dict):raise ValueError((module,name))
            synthetic=[ast.AnnAssign(target=ast.Name(id=ast.literal_eval(k),ctx=ast.Store()),annotation=v,value=None,simple=1) for k,v in zip(literal.keys,literal.values)]
            definition=ast.ClassDef(name=name,bases=[ast.Name(id="TypedDict",ctx=ast.Load())],keywords=node.value.keywords,body=synthetic,decorator_list=[])
            return module,definition
        if isinstance(node, ast.ImportFrom):
            for item in node.names:
                if (item.asname or item.name) == name and LocalImport(module, node):
                    try:
                        return Resolve(LocalImport(module, node), item.name)
                    except (KeyError, FileNotFoundError):
                        continue
    raise KeyError((module, name))

def UnionMembers(node):
    if isinstance(node, ast.Subscript):
        base = ast.unparse(node.value)
        if base == "Annotated":
            return UnionMembers(node.slice.elts[0])
        if base == "Union":
            return list(node.slice.elts)
    return [node]

def GroupClasses(module, aliasName):
    mod, declaration = Resolve(module, aliasName)
    if isinstance(declaration, ast.ClassDef):
        return [(mod, declaration)]
    result = []
    for member in UnionMembers(declaration.value):
        if not isinstance(member, ast.Name):
            raise ValueError((module, aliasName, ast.unparse(member)))
        result.extend(GroupClasses(mod, member.id))
    return result

def ClassFields(module, declaration):
    items = []
    for base in declaration.bases:
        if isinstance(base, ast.Name) and base.id not in ("BaseModel", "TypedDict", "Generic"):
            try:
                parentMod, parent = Resolve(module, base.id)
                if isinstance(parent, ast.ClassDef):
                    items.extend(ClassFields(parentMod, parent))
            except KeyError:
                pass
    items.extend((module, declaration, n) for n in declaration.body if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name))
    dedup = {}
    for item in items:
        dedup[item[2].target.id] = item
    return list(dedup.values())

def Camel(name):
    bits = name.split("_")
    result = bits[0] + "".join(bit[:1].upper()+bit[1:] for bit in bits[1:])
    if result == "type":
        return "wireType"
    if result in {"namespace","from","match","for","while","if","else","let","fn","pub","priv","in","move","mut","return","break","continue","test","loop","with","where","is","as","enum","struct","trait","impl","service","layer","fail","fails","needs","provide","defer","true","false","null","self","Self"}:
        return result + "Value"
    return result

def RenderType(module, annotation, field, depth=0):
    if depth > 8:
        return "std.json.Value"
    if isinstance(annotation, ast.Name):
        if annotation.id in ("str", "bool", "float", "int", "object", "Any"):
            return {"str":"str","bool":"bool","float":"f64","int":"i64","object":"std.json.Value","Any":"std.json.Value"}[annotation.id]
        try:
            targetMod, target = Resolve(module, annotation.id)
            if isinstance(target, ast.AnnAssign):
                return RenderType(targetMod, target.value, field, depth+1)
        except KeyError:
            pass
        return "std.json.Value"
    if isinstance(annotation, ast.Constant) and annotation.value is None:
        return "std.json.Value"
    if isinstance(annotation, ast.Subscript):
        base = ast.unparse(annotation.value)
        inner = annotation.slice
        if base in ("Required","NotRequired"):
            return RenderType(module,inner,field,depth+1)
        if base == "Optional":
            rendered=RenderType(module,inner,field,depth+1)
            return rendered if rendered.startswith("Option<") else "Option<"+rendered+">"
        if base in ("List","Iterable","Sequence","SequenceNotStr"):
            return "Vec<"+RenderType(module,inner,field,depth+1)+">"
        if base == "Annotated":
            return RenderType(module, inner.elts[0], field, depth+1)
        if base == "Literal":
            args = list(inner.elts) if isinstance(inner, ast.Tuple) else [inner]
            values = [ast.literal_eval(v) for v in args]
            if all(isinstance(v, str) for v in values):return "str"
            if all(isinstance(v, bool) for v in values):return "bool"
            if all(isinstance(v, int) for v in values):return "i64"
            return "std.json.Value"
        if base == "Union":
            args = list(inner.elts) if isinstance(inner,ast.Tuple) else [inner]
            types = [RenderType(module,v,field,depth+1) for v in args if not (isinstance(v,ast.Constant) and v.value is None)]
            hasNull = len(types)!=len(args)
            result = types[0] if types and len(set(types))==1 else "std.json.Value"
            return ("Option<"+result+">") if hasNull and not result.startswith("Option<") else result
    return "std.json.Value"

def Literals(module, annotation, depth=0):
    if depth > 8: return []
    if isinstance(annotation, ast.Subscript):
        base = ast.unparse(annotation.value)
        if base in ("Required","Optional","NotRequired"):
            return Literals(module,annotation.slice,depth+1)
        if base == "Literal":
            vals = annotation.slice.elts if isinstance(annotation.slice,ast.Tuple) else [annotation.slice]
            return [v for v in (ast.literal_eval(x) for x in vals) if isinstance(v,str)]
        if base == "Annotated":
            return Literals(module,annotation.slice.elts[0],depth+1)
    if isinstance(annotation,ast.Name):
        try:
            targetMod,target=Resolve(module,annotation.id)
            if isinstance(target,ast.AnnAssign):
                return Literals(targetMod,target.value,depth+1)
        except KeyError:
            pass
    return []

def IsTypedDict(module, declaration, depth=0):
    if depth>8:return False
    if any(isinstance(x,ast.Name) and x.id=="TypedDict" for x in declaration.bases):return True
    if any(k.arg=="total" for k in declaration.keywords):return True
    for base in declaration.bases:
        if isinstance(base,ast.Name):
            try:
                owner,model=Resolve(module,base.id)
                if isinstance(model,ast.ClassDef) and IsTypedDict(owner,model,depth+1):return True
            except KeyError:pass
    return False

def CanOmit(module, declaration, node):
    total = next((ast.literal_eval(k.value) for k in declaration.keywords if k.arg=="total"),True)
    ann = node.annotation
    if isinstance(ann,ast.Subscript) and ast.unparse(ann.value)=="Required":return False
    if isinstance(ann,ast.Subscript) and ast.unparse(ann.value)=="NotRequired":return True
    if IsTypedDict(module,declaration):return not total
    return node.value is not None

def WireKey(field):
    nodes=[field.annotation]
    if field.value is not None:nodes.append(field.value)
    for node in nodes:
        for part in ast.walk(node):
            if isinstance(part,ast.Call) and ast.unparse(part.func) in ("Field","FieldInfo","PropertyInfo"):
                for kw in part.keywords:
                    if kw.arg=="alias" and isinstance(kw.value,ast.Constant) and isinstance(kw.value.value,str):
                        return kw.value.value
    return field.target.id

def ExampleFor(typeName, key, literals):
    if literals: return literals[0]
    if typeName.startswith("Option<"):return ExampleFor(typeName[7:-1],key,[])
    if typeName.startswith("Vec<"):return [ExampleFor(typeName[4:-1],key,[])]
    if typeName=="str":
        return {"role":"user","status":"completed","type":"fixture","detail":"auto","name":"Lookup","text":"fixture","arguments":"{}","output":"fixture"}.get(key,key+"_fixture")
    if typeName=="bool":return False
    if typeName=="i64":return 7
    if typeName=="f64":return 0.5
    return {"type":"fixture","value":True}

def BloodName(group, declaration):
    name = declaration.name
    for prefix in ("BetaResponse","Response","Beta"):
        if name.startswith(prefix) and len(name) > len(prefix):
            name = name[len(prefix):]
            break
    return group + "Shape" + name

def Write(name, lines):
    target = OutputRoot / name
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8", newline="\n") as output:
        output.write("\n".join(lines).rstrip()+"\n")

Seen = {}
Names = set()
DocTable = [
    "# Responses and Conversations item/tool shape catalog",
    "",
    "These static views cover top-level schema fields for the public pinned item, content,",
    "and tool unions. They use the original upstream class names in the mapping below",
    "and Blood-specific globally unique shape names. Repeated class definitions are shared",
    "rather than emitted twice. Nested unions remain JSON values; this is not deep schema",
    "validation or automatic tool execution. One synthetic native fixture per unique shape",
    "checks its complete top-level codec round trip. Literal wire discriminators are checked",
    "where the pinned variant declares one and required keys are present (including required",
    "nullable parameters). Reserved Python field aliases are mapped to their wire names.",
    "Other literal options remain strings; callers",
    "can inspect the original raw JSON for additional fields. Parameter variants preserve",
    "omission via optional fields. The SDK does not emulate Python Pydantic inheritance.",
    "",
    "Regenerate into a new directory with the optional stdlib-only developer script:",
    "",
    "~~~sh",
    "python tools/GenerateResponseShapes.py /path/to/openai-python-pinned.tar.gz /path/to/new-output",
    "~~~",
    "",
    "The generator does not run at build time and never installs Python dependencies or",
    "executes upstream package code. Compare its output before incorporating a new pin.",
    "",
    "Source: [pinned public SDK types](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types).",
    "",
]
for group,module,aliasName in Groups:
    members = GroupClasses(module,aliasName)
    models = ["namespace openai",""]
    decoders = ["namespace openai",""]
    tests = ["namespace openai",""]
    table = ["","## "+aliasName,"",f"Source: `{module}.py`.","", "| Python variant | Blood shape and decoder |","| --- | --- |"]
    uniqueCount = 0
    for mod, declaration in members:
        identity = (mod,declaration.name)
        if identity in Seen:
            name = Seen[identity]
            table.append(f"| `{declaration.name}` | `{name}`, `Decode{name}` |")
            continue
        name = BloodName(group,declaration)
        if name in Names:
            name += ''.join(p.title() for p in mod.split("/")[-1].split("_"))
        if name in Names: raise ValueError(name)
        Names.add(name)
        Seen[identity]=name
        uniqueCount+=1
        table.append(f"| `{declaration.name}` | `{name}`, `Decode{name}` |")
        fields = ClassFields(mod,declaration)
        assert fields,identity
        models+=["@derive(std.Json)","pub struct "+name+" {"]
        literalTypes=[]
        allowAbsent=False
        sample={}
        fieldNames=set()
        requiredKeys=[]
        for fieldMod,fieldOwner,field in fields:
            key=WireKey(field)
            fieldName=Camel(field.target.id)
            if fieldName in fieldNames:raise ValueError((name,fieldName))
            fieldNames.add(fieldName)
            rendered=RenderType(fieldMod,field.annotation,key)
            canOmit=CanOmit(fieldMod,fieldOwner,field)
            if not canOmit:requiredKeys.append(key)
            optional=rendered.startswith("Option<") or canOmit
            if canOmit and not rendered.startswith("Option<"):
                rendered="Option<"+rendered+">"
            lits=Literals(fieldMod,field.annotation)
            attrs=[]
            if key!=fieldName: attrs.append("rename: "+json.dumps(key))
            if canOmit and IsTypedDict(fieldMod,fieldOwner):attrs.append("omit_empty")
            if attrs:models.append("    @std.Json("+", ".join(attrs)+")")
            default=" = .None" if rendered.startswith("Option<") else ""
            if key=="type":
                literalTypes=lits
                allowAbsent=canOmit
                if lits and not optional:
                    default=" = "+json.dumps(lits[0])
            models.append("    pub "+fieldName+": "+rendered+default)
            sample[key]=ExampleFor(rendered,key,lits)
        models+=["}",""]
        variants=json.dumps(literalTypes,separators=(",",":"))
        decoders += [f"pub fn Decode{name}(value: std.json.Value) -> {name} fails {{ SdkError }} {{",
                     f"    DecodeResponseShape<{name}>(value, {variants}, {str(allowAbsent).lower()}, {json.dumps(requiredKeys,separators=(',',':'))})?", "}",""]
        fixture=json.dumps(sample,ensure_ascii=False,separators=(",",":"))
        tests += [f'test "{name}Codec" {{',
                  f'    let payload = std.json.decode<std.json.Value>(r#"{fixture}"#)?',
                  f'    let typed = Decode{name}(payload)?',
                  '    assert std.json.encode(typed) == std.json.encode(payload)',
                  '}', '']
    if uniqueCount:
        Write("src/Models/"+group+"Shapes.blood",models)
        Write("src/Resources/"+group+"ShapeDecoders.blood",decoders)
        Write("tests/"+group+"ShapeTests.blood",tests)
    print(group,len(members),uniqueCount)
    DocTable.extend(table)
Write("docs/ResponseShapeCatalog.md",DocTable)
print("Unique shape models",len(Seen))
