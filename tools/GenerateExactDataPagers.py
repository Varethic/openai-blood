#!/usr/bin/env python3
# Generate native exact cursor-page implementations and 11 typed pager factories.
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode=True
from GenerateExactDataModels import Compact,Load,ModelGenerator,ReadWithin
from GenerateDataContractFixtures import Fixture

def Render(root):
    catalog=Load(root)
    gen=ModelGenerator(catalog)
    gen.Build()
    exact=json.loads(ReadWithin(root,"docs/DataExactBindings.json"))
    routes=json.loads(ReadWithin(root,"docs/DataExactOperationBindings.json"))
    byName={r["name"]:r for r in catalog["routes"]}
    source=ReadWithin(root,"src/Resources/DataExactOperations.blood")
    definitions=[]
    tests=[]
    impls={}
    bindings=[]
    for row in routes["operations"]:
        route=byName[row["operation"]]
        if route["responsePage"] not in {"SyncCursorPage","SyncConversationCursorPage"}:
            continue
        itemType=exact["bindings"][route["responseShape"]]
        pageType=row["response"]
        conversation=route["responsePage"]=="SyncConversationCursorPage"
        if pageType not in impls:
            after='ExactCursorOptionalId(value.lastId)' if conversation else 'if value.data.is_empty() { .None } else { .Some(value.data[value.data.len()-1].id.clone()) }'
            impls[pageType]=f"""impl DataExactPageShape<{itemType}> for {pageType} {{
    fn CursorInfo(value:Self) -> ExactCursorInfo {{
        let cursor:Option<str> = {after}
        ExactCursorInfo {{count:value.data.len(),hasMore:ExactCursorOptionalBool(value.hasMore),after:cursor}}
    }}
    fn TakeItems(move value:Self) -> Vec<{itemType}> {{ move value.data }}
}}
"""
        signature=re.search(r"pub fn "+re.escape(row["prepare"])+r"\((.*?)\) -> DataOperation<",source).group(1)
        arguments=[arg.strip().split(":",1)[0] for arg in signature.split(",") if arg.strip()]
        name="PaginateExact"+row["prepare"].removeprefix("PrepareExactList")
        definitions.append(f"""pub fn {name}({signature}) -> ExactDataPager<{itemType},{pageType}> fails {{SdkError}} {{
    NewExactPager<{itemType},{pageType}>({row["prepare"]}({", ".join(arguments)})?)
}}
""")
        bindings.append({"operation":route["name"],"factory":name,"item":itemType,"page":pageType,
                         "cursor":"last_id" if conversation else "last item id"})
        path="/v1"+re.sub(r"\{[^}]+\}","fixture-id",route["pathTemplate"])
        page=Fixture(catalog["rules"],route["responseRule"])
        if len(page["data"])!=1 or "id" not in page["data"][0]:
            raise ValueError(f"Cursor fixture missing item id {route['name']}")
        page["data"][0]["id"]="first"
        page["has_more"]=True
        cursor="server-cursor" if conversation else "first"
        if conversation:
            page["last_id"]=cursor
        second=json.loads(json.dumps(page))
        second["data"][0]["id"]="second"
        second["has_more"]=False
        if conversation:
            second["last_id"]="second-cursor"
        inputValue=Fixture(catalog["rules"],catalog["entries"][route["requestShape"]])
        for field in row["pathOwnedByRequest"]:
            inputValue[field]="fixture-id"
        args=['"fixture-id"' for nameArg in arguments if nameArg!="input"]
        args.append(f'std.json.decode<{gen.Qualify(row["request"])}>(r#"{Compact(inputValue)}"#)?')
        suffix=name.removeprefix("PaginateExact")
        tests.append(f"""test "ExactPagination{suffix}" {{
    let pager = openai.{name}({", ".join(args)})?
    let config = PageConfig()
    let catalog = openai.LoadPinnedDataContracts()?
    let stub = PageStub("{path}","{cursor}",r#"{Compact(page)}"#,r#"{Compact(second)}"#)
    provide {{http.Client.Stub(move stub)}} {{
        assert http.ClientStubCtrl.request_count()==0
        let .Some(first)=pager.NextPage(config,catalog)? else {{ assert false; return }}
        assert first.model.data.len()==1 && first.model.data[0].id=="first"
        let .Some(second)=pager.NextPage(config,catalog)? else {{ assert false; return }}
        assert second.model.data.len()==1 && second.model.data[0].id=="second"
        assert pager.NextPage(config,catalog)? is .None
        assert http.ClientStubCtrl.request_count()==2 && http.ClientStubCtrl.open_body_count()==0
    }}
}}
""")
    if len(bindings)!=11:
        raise ValueError("Pinned data cursor operations changed")
    return {
        "src/Resources/DataExactPagerBindings.blood":"namespace openai\n\n// Generated exact cursor-page bindings.\n\n"+"\n".join(impls[k]for k in sorted(impls))+"\n"+"\n".join(definitions),
        "tests/DataExactPagerBindingsTests.blood":"namespace exactpaging\n\n"+"\n".join(tests),
        "docs/DataExactPagerBindings.json":json.dumps({"reference":catalog["reference"],"sourceSha256":catalog["sourceSha256"],"pagers":bindings},sort_keys=True,indent=2)+"\n",
    }

def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blood-sdk",type=Path,required=True)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    try:
        root=args.blood_sdk.resolve(strict=True)
        for name,text in Render(root).items():
            path=root/name
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                raise ValueError("Unsafe generated pager path")
            if args.check:
                if path.read_bytes()!=text.encode():
                    return 1
            else:
                path.write_bytes(text.encode())
        print("11 exact cursor factories")
        return 0
    except (OSError,ValueError,KeyError,AttributeError) as err:
        print(f"Cannot generate exact pagers: {err}",file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(Main())
