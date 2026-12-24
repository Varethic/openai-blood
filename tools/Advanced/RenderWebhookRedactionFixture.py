#!/usr/bin/env python3
"""Extract strict, pinned webhook redaction fixture subgraphs from reviewed SDK catalogs."""
import argparse
import json
from pathlib import Path

Pin="3e432ed070623e8b2ea7e131d06b297ca0d36b73"
Target="tests/Advanced/WebhookRedactionCatalogFixture.blood"
def Subgraph(source,names):
    assert source["pin"]==Pin and source["format"]==1
    mapping={}
    def Add(idx):
        if idx in mapping:return
        mapping[idx]=len(mapping)
        n=source["nodes"][idx]
        for child in n.get("items",[]):Add(child)
        for f in n.get("fields",[]):Add(f["schema"])
    roots={}
    for name in names:
        idx=source["roots"][name]
        Add(idx);roots[name]=mapping[idx]
    nodes=[]
    for old in mapping:
        n=source["nodes"][old].copy()
        if "items" in n:n["items"]=[mapping[i] for i in n["items"]]
        if "fields" in n:n["fields"]=[{**f,"schema":mapping[f["schema"]]} for f in n["fields"]]
        nodes.append(n)
    return {"format":1,"pin":Pin,"roots":roots,"nodes":nodes}

def Render(sdk):
    canonical=json.loads((sdk/"docs/AdvancedWireSchemas.json").read_text())
    operations=json.loads((sdk/"docs/AdvancedOperationWires.json").read_text())
    registry=Subgraph(canonical,["AdvWebhooksWebhookEndpointWithSecret"])
    selected={name:operations["operations"][name] for name in ("OrgWebhooksCreate","OrgWebhooksRetrieve")}
    names=[row[k] for row in selected.values() for k in ("requestSchema","responseSchema") if row[k]]
    op=Subgraph(operations,names);op["operations"]=selected
    encoded=lambda d:json.dumps(d,separators=(",",":"),ensure_ascii=True)
    a,b=encoded(registry),encoded(op)
    assert '"#' not in a and '"#' not in b
    return 'namespace openai\n\npriv fn WebhookRedactionFixtureRegistry() -> AdvancedWireRegistry fails { AdvancedWireError } {\n    AdvancedWireRegistry.New(r#"'+a+'"#)?\n}\n\npriv fn WebhookRedactionFixtureOperations() -> AdvancedOperationWireCatalog fails { AdvancedOperationWireError } {\n    AdvancedOperationWireCatalog.New(r#"'+b+'"#)?\n}\n'

def Main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--sdk",type=Path,required=True)
    mode=p.add_mutually_exclusive_group(required=True);mode.add_argument("--output",type=Path);mode.add_argument("--check",action="store_true")
    args=p.parse_args();value=Render(args.sdk)
    if args.check:assert (args.sdk/Target).read_text()==value
    else:
        target=args.output/Target;target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():raise ValueError("Refusing to overwrite fixture")
        target.write_text(value,encoding="utf-8",newline="\n")
    print(Target)
if __name__=="__main__":Main()
