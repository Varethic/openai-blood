"""Generate explicit known wire field inventories from the pinned Common schema catalog."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

Pin="3e432ed070623e8b2ea7e131d06b297ca0d36b73"
Name=re.compile(r"^[A-Za-z][A-Za-z0-9]*$")

def Generate(catalog:dict)->tuple[str,int,int]:
    if catalog["upstreamCommit"]!=Pin:
        raise ValueError("Unexpected Common AI upstream pin")
    models={m["blood"]:m for m in catalog["models"]}
    if len(models)!=len(catalog["models"]):
        raise ValueError("Duplicate model names")
    records={}
    for name,m in models.items():
        if not Name.fullmatch(name):
            raise ValueError(f"Invalid native name {name}")
        if m["mode"]=="record":
            fields=[f["wire"] for f in m["fields"]]
            if not fields or len(set(fields))!=len(fields):
                raise ValueError(f"Invalid fields for {name}")
            records[name]=fields
    unions={}
    while True:
        added=0
        for name,m in models.items():
            if m["mode"]!="union" or name in unions:
                continue
            arms=[(a["variant"],a["blood"]) for a in m["arms"]]
            if arms and all(Name.fullmatch(v) and b in records|unions for v,b in arms):
                unions[name]=arms
                added+=1
        if not added:break
    # These stock existing models share the exact pinned wire keys of known
    # Common response records; they remain compatibility response classes.
    records["ModelDeleted"]=["id","object","deleted"]
    records["EmbeddingResponse"]=records["CommonTypedCreateEmbeddingResponse"]
    records["Embedding"]=records["CommonTypedEmbedding"]
    lines=["namespace openai","","// Generated from docs/CommonTypedAI.json. Raw JSON remains the source of field presence.","","priv fn CommonKnownFieldsFor<T:DataModelWireShape>(model:T) -> Vec<str> { T.KnownWireFields(model) }"]
    def Q(s):return json.dumps(s,ensure_ascii=False)
    for name,fields in sorted(records.items()):
        values=",".join(Q(x) for x in fields)
        lines.extend(["",f"impl DataModelWireShape for {name} {{",f"    fn KnownWireFields(model: Self) -> Vec<str> {{ let _ = model; [{values}] }}","}"])
    for name,arms in sorted(unions.items()):
        lines.extend(["",f"impl DataModelWireShape for {name} {{","    fn KnownWireFields(model: Self) -> Vec<str> {","        match model {"])
        for variant,value in arms:lines.append(f"            .{variant}(v) => CommonKnownFieldsFor(v),")
        lines.extend(["        }","    }","}"])
    lines.extend(["","impl<T> DataModelWireShape for TypedChatParsedCompletion<T> {",
                  "    fn KnownWireFields(model: Self) -> Vec<str> { CommonKnownFieldsFor(model.completion) }","}"])
    return "\n".join(lines)+"\n",len(records),len(unions)

def Main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--catalog",type=Path,required=True)
    cli.add_argument("--output",type=Path,required=True)
    args=cli.parse_args()
    text,n,u=Generate(json.loads(args.catalog.read_text(encoding="utf-8")))
    with args.output.open("x",encoding="utf-8",newline="\n") as p:p.write(text)
    print(f"{n} record wire inventories, {u} closed record unions, 1 parsed completion wrapper")

if __name__=="__main__":Main()
