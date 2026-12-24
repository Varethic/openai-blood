"""Independently check Common wire-field metadata against the pinned Python AST.

Only import resolution is shared with the strict emitter. Wire key, requiredness,
nullable and literal checks below do not call the emitter's field/annotation logic.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from GenerateTypedResponses import Pin, Source
from CheckTypeCrosswalk import ArchiveSha256

def Base(node):
    return ast.unparse(node.value).rsplit(".",1)[-1] if isinstance(node,ast.Subscript) else ""

def Args(node):
    return list(node.slice.elts) if isinstance(node.slice,ast.Tuple) else [node.slice]

def Strip(node):
    if isinstance(node,ast.Constant) and isinstance(node.value,str):
        try:return Strip(ast.parse(node.value,mode="eval").body)
        except SyntaxError:return node
    if Base(node) in ("Annotated","Required","NotRequired"):return Strip(Args(node)[0])
    return node

def Nullable(source,module,node,seen=None):
    seen=set() if seen is None else seen
    node=Strip(node)
    if isinstance(node,ast.Constant):return node.value is None
    if Base(node)=="Optional":return True
    if Base(node) in ("Union","Literal"):
        return any(Nullable(source,module,x,seen) for x in Args(node))
    if isinstance(node,ast.BinOp) and isinstance(node.op,ast.BitOr):
        return Nullable(source,module,node.left,seen) or Nullable(source,module,node.right,seen)
    if isinstance(node,(ast.Name,ast.Attribute)):
        resolved=source.Resolve(module,ast.unparse(node))
        if resolved and resolved[2]=="alias" and (resolved[0],resolved[1]) not in seen:
            return Nullable(source,resolved[0],resolved[3],seen|{(resolved[0],resolved[1])})
    return False

def ClassFields(source,module,node,seen=None):
    seen=set() if seen is None else seen
    fields={}
    for base in node.bases:
        resolved=source.Resolve(module,ast.unparse(base))
        if resolved and resolved[2]=="class" and (resolved[0],resolved[1]) not in seen:
            fields.update(ClassFields(source,resolved[0],resolved[3],seen|{(resolved[0],resolved[1])}))
    request=any(ast.unparse(b).rsplit(".",1)[-1]=="TypedDict" for b in node.bases) or any(k.arg=="total" for k in node.keywords) or any(f["request"] for f in fields.values())
    total=next((ast.literal_eval(k.value) for k in node.keywords if k.arg=="total"),True)
    for field in node.body:
        if not isinstance(field,ast.AnnAssign) or not isinstance(field.target,ast.Name):continue
        wire=field.target.id
        for part in (field.annotation,field.value):
            if part is None:continue
            for call in ast.walk(part):
                if isinstance(call,ast.Call) and ast.unparse(call.func).rsplit(".",1)[-1] in ("Field","FieldInfo","PropertyInfo"):
                    for kw in call.keywords:
                        if kw.arg=="alias":wire=ast.literal_eval(kw.value)
        if request:
            required=Base(field.annotation)=="Required" or (Base(field.annotation)!="NotRequired" and total)
        else:
            required=field.value is None
            if isinstance(field.value,ast.Call) and ast.unparse(field.value.func).rsplit(".",1)[-1] in ("Field","FieldInfo"):
                required=(not any(k.arg in ("default","default_factory") for k in field.value.keywords) and
                          (not field.value.args or (isinstance(field.value.args[0],ast.Constant) and field.value.args[0].value is Ellipsis)))
        fields[field.target.id]=dict(wire=wire,required=required,nullable=Nullable(source,module,field.annotation),request=request,annotation=field.annotation,module=module)
    return fields

def LiteralDomains(source,module,node,seen=None):
    seen=set() if seen is None else seen
    node=Strip(node)
    if Base(node)=="Literal":
        return [list(dict.fromkeys(ast.literal_eval(x) for x in Args(node)))]
    values=[]
    if isinstance(node,(ast.Name,ast.Attribute)):
        resolved=source.Resolve(module,ast.unparse(node))
        if resolved and resolved[2]=="alias" and (resolved[0],resolved[1]) not in seen:
            return LiteralDomains(source,resolved[0],resolved[3],seen|{(resolved[0],resolved[1])})
    elif isinstance(node,ast.Subscript):
        for item in Args(node):values+=LiteralDomains(source,module,item,seen)
    elif isinstance(node,ast.BinOp):
        values+=LiteralDomains(source,module,node.left,seen)
        values+=LiteralDomains(source,module,node.right,seen)
    return values

def LiteralSource(source,key):
    # Anonymous model identities encode their originating class/alias and wire
    # field. Verify exact ordered literal domain occurs in that source field;
    # this does not assert full nested union behavior.
    parts=key.split("#",1)[0].split(".")
    for end in range(len(parts),2,-1):
        mod=".".join(parts[:end-1])
        resolved=source.Resolve(mod,parts[end-1])
        if not resolved:continue
        owner,name,kind,node=resolved
        tail=parts[end:]
        if kind=="alias":return LiteralDomains(source,owner,node)
        if kind=="class" and tail:
            fields=ClassFields(source,owner,node)
            for f in fields.values():
                if f["wire"]==tail[0]:
                    return LiteralDomains(source,f["module"],f["annotation"])
    return []

def Audit(archive:Path,catalog:Path,repo:Path):
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=ArchiveSha256:
        raise ValueError("Unexpected pinned archive SHA256")
    data=json.loads(catalog.read_text(encoding="utf-8"))
    if data["upstreamCommit"]!=Pin:raise ValueError("Unexpected upstream pin")
    source=Source(archive)
    model_names=set(re.findall(r"(?m)^pub\s+(?:struct|enum|type)\s+([A-Za-z][A-Za-z0-9]*)", "\n".join(p.read_text(encoding="utf-8") for p in (repo/"src").rglob("*.blood"))))
    counts=Counter()
    for row in data["models"]+data["reusedModels"]:
        key=row["key"];mode=row["mode"]
        if row["blood"] not in model_names:raise ValueError(f"Missing native declaration {row['blood']}")
        if mode=="record" and "fields" in row:
            module,name=key.rsplit(".",1)
            resolved=source.Resolve(module,name)
            if not resolved or resolved[2]!="class":raise ValueError(f"Expected upstream class: {key}")
            actual={f["wire"]:{k:f[k] for k in ("wire","required","nullable","request")} for f in ClassFields(source,resolved[0],resolved[3]).values()}
            generated={f["wire"]:{k:f[k] for k in ("wire","required","nullable","request")} for f in row["fields"]}
            if actual!=generated:
                raise ValueError(f"Field/alias/presence mismatch: {key}: {set(actual)^set(generated)}")
            counts["recordModels"]+=1
            for f in actual.values():
                counts["wireFieldOccurrences"]+=1
                counts["requestFields" if f["request"] else "responseFields"]+=1
                counts[("required" if f["required"] else "optional")+("Nullable" if f["nullable"] else "NonNull")]+=1
        elif mode=="literal":
            if row["literals"] not in LiteralSource(source,key):
                raise ValueError(f"Literal domain absent from originating source: {key}: {row['literals']}")
            counts["literalDomains"]+=1
            counts["literalOccurrences"]+=len(row["literals"])
    print(json.dumps(dict(counts),sort_keys=True))
    print("Exact top-level wire fields, requiredness/nullability, literal source-domain membership and declared names verified; nested validation/runtime parity is separate.")

def Main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive",type=Path,required=True)
    cli.add_argument("--catalog",type=Path,default=Path(__file__).resolve().parent.parent/"docs/CommonTypedAI.json")
    cli.add_argument("--repo",type=Path,default=Path(__file__).resolve().parent.parent)
    args=cli.parse_args()
    Audit(args.archive,args.catalog,args.repo)

if __name__=="__main__":Main()
