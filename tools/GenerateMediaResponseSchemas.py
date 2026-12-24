#!/usr/bin/env python3
"""Generate opt-in pinned media response wire schemas from canonical BaseModel/aliases."""
import argparse
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
from GenerateMediaRequestSchemas import Generator, BloodString, LoadAudit, PIN, VerifyPinnedSources

# FileContent is a string alias when validating a parsed value, not a JSON body assertion.
# ImageInputReferenceParam is a request-only type covered by the request generator.
Roots = [(name.split(".")[-1],module,symbol) for name,module,symbol,_,_ in LoadAudit().PUBLIC
         if name != "ImageInputReferenceParam"]

class ResponseGenerator(Generator):
    def Symbol(self,module,name):
        for node in self.Tree(module).body:
            if isinstance(node,ast.ClassDef) and node.name==name:
                return module,node
            if isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name) and node.target.id==name:
                return module,node.value
            if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
                return module,node.value
        # Resolve imports by inspected AST, not a same-name guess elsewhere.
        for node in self.Tree(module).body:
            if not isinstance(node,ast.ImportFrom):
                continue
            for alias in node.names:
                if (alias.asname or alias.name)!=name:
                    continue
                if node.level==0:
                    prefix="openai.types."
                    if not node.module or not node.module.startswith(prefix):
                        break
                    source=node.module[len(prefix):].replace(".","/")
                else:
                    parts=list(PurePosixPath(module).parent.parts)
                    up=node.level-1
                    if up>len(parts):
                        break
                    if up:
                        parts=parts[:-up]
                    if not node.module:
                        raise ValueError(f"unresolved imported response alias {module}:{name}")
                    source="/".join(parts+node.module.split("."))
                if not source or source==module or not (self.types/(source+".py")).is_file():
                    break
                return self.Symbol(source,alias.name)
        raise ValueError(f"unmapped canonical response type: {module}:{name}")

    def Node(self,module,node,depth=0):
        if isinstance(node,ast.Subscript):
            name=self.audit.ExprName(node.value)
            values=self.audit.Args(node)
            if name in ("Dict","Mapping"):
                if len(values)!=2 or not isinstance(values[0],ast.Name) or values[0].id!="str":
                    raise ValueError(f"non-string response dictionary key: {module}:{ast.unparse(node)}")
                return ".Dictionary {item:["+self.Node(module,values[1],depth+1)+"]}"
        return super().Node(module,node,depth)

    def Source(self):
        funcs=[]
        for kind,module,name in Roots:
            path,node=self.Symbol(module,name)
            rule=self.Node(path,node)
            funcs.append("priv fn MediaResponseSchema"+kind+"() -> MediaSchemaRule {\n    "+rule+"\n}")
        sourceHash=hashlib.sha256(json.dumps(self.hashes,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        enum="@derive(std.Eq,Copy)\npub enum PinnedMediaResponseKind {\n    "+",\n    ".join(x[0] for x in Roots)+",\n}"
        dispatch="priv fn PinnedMediaResponseSchema(kind:PinnedMediaResponseKind) -> MediaSchemaRule {\n    match kind {\n"+''.join("        ."+kind+" => MediaResponseSchema"+kind+"(),\n" for kind,_,_ in Roots)+"    }\n}"
        return "namespace openai\n\n// Generated from openai-python "+PIN+" by tools/GenerateMediaResponseSchemas.py.\n// Canonical response-source fingerprint: "+sourceHash+"\n"+enum+"\n\n"+"\n\n".join(funcs)+"\n\n"+dispatch+"\n"

def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream",type=Path,required=True)
    parser.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    generator=ResponseGenerator(args.upstream)
    source=generator.Source()
    VerifyPinnedSources(json.loads((args.repo/"docs/MediaTypeBindings.json").read_text(encoding="utf-8")),generator.hashes)
    target=args.repo/"src/Models/MediaResponseSchemas.blood"
    if args.write:
        target.write_text(source,encoding="utf-8")
    elif not target.is_file() or target.read_text(encoding="utf-8")!=source:
        raise SystemExit("Pinned media response schema output differs; inspect upstream changes first")
    print(f"{len(Roots)} response/alias roots, {len(generator.hashes)} canonical source files")

if __name__=="__main__":
    Main()
