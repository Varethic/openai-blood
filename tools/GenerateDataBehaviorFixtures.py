#!/usr/bin/env python3
# Reproduce the pinned public resource test arguments, not Python's runtime identity.
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, urlencode

sys.dont_write_bytecode = True
from GenerateExactDataModels import Compact, Load, ModelGenerator, ReadWithin
from GenerateExactDataRoutes import QueryPairs
from GenerateDataContractFixtures import Fixture

Reference = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"
Groups = {"batches":"Batches", "fine_tuning":"FineTuning", "evals":"Evals", "vector_stores":"VectorStores"}

def ResourceFiles(root):
    return sorted(p.relative_to(root).as_posix() for p in (root/"tests/api_resources").rglob("*.py")
        if any(s in p.parts for s in ("fine_tuning","evals","vector_stores"))
        or p.name in ("test_batches.py","test_evals.py","test_vector_stores.py"))+["tests/lib/test_fine_tuning_positional_arguments.py"]

def Chain(node):
    parts=[]
    while isinstance(node,ast.Attribute):
        parts.append(node.attr)
        node=node.value
    if isinstance(node,ast.Name):
        return ".".join([node.id]+parts[::-1])
    return ""

def SourceFor(root,operation):
    parts=operation.split(".")[1:-1]
    path=Path("src/openai/resources",*parts)
    for candidate in (path.with_suffix(".py"),path/(path.name+".py")):
        if (root/candidate).is_file(): return candidate.as_posix()
    raise ValueError(f"Missing source resource for {operation}")

def Signature(root,source,method,asynchronous):
    tree=ast.parse(ReadWithin(root,source))
    for cls in tree.body:
        if not isinstance(cls,ast.ClassDef): continue
        resourceBase="AsyncAPIResource" if asynchronous else "SyncAPIResource"
        if not any(Chain(base)==resourceBase for base in cls.bases): continue
        for f in cls.body:
            # Upstream async paginator methods themselves are ordinary def returning an awaitable page.
            if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)) and f.name==method:
                names=[p.arg for p in f.args.posonlyargs+f.args.args]
                if not names or names[0]!="self": raise ValueError(f"Receiver changed in {source}/{method}")
                deprecated=None
                for decorator in f.decorator_list:
                    if isinstance(decorator,ast.Call) and Chain(decorator.func)=="typing_extensions.deprecated":
                        if deprecated is not None or len(decorator.args)!=1 or decorator.keywords:
                            raise ValueError(f"Unsupported deprecation decorator {source}/{method}")
                        deprecated=ast.literal_eval(decorator.args[0])
                        if not isinstance(deprecated,str): raise ValueError("Deprecation notice must be text")
                return names[1:], deprecated
    raise ValueError(f"Missing resource definition {source}/{method} async={asynchronous}")

def Arguments(call,params):
    if len(call.args)>len(params): raise ValueError("Unexpected positional argument count")
    args={key:ast.literal_eval(arg) for key,arg in zip(params,call.args)}
    for kw in call.keywords:
        if kw.arg is None or kw.arg in args: raise ValueError("Nonliteral/duplicate keyword")
        args[kw.arg]=ast.literal_eval(kw.value)
    return args

def Literal(value):
    # Input/output literals are exact JSON; raw Blood string delimiters may not be present.
    encoded=Compact(value)
    if '"#' in encoded: raise ValueError("Fixture raw string delimiter collision")
    return 'r#"'+encoded+'"#'

def Collect(root,sdk):
    bindings={x["operation"]:x for x in json.loads(ReadWithin(sdk,"docs/DataExactOperationBindings.json"))["operations"]}
    catalog=Load(sdk)
    if catalog["reference"]!=Reference: raise ValueError("Data model reference changed")
    routes={r["name"]:r for r in catalog["routes"]}
    gen=ModelGenerator(catalog)
    gen.Build()
    cases={op:{} for op in bindings}
    rows=[]
    sources={}
    notices={}
    for file in ResourceFiles(root):
        data=ReadWithin(root,file)
        sources[file]=hashlib.sha256(data.encode()).hexdigest()
        for cls in ast.parse(data).body:
            if not isinstance(cls,ast.ClassDef): continue
            classParameters=[ast.unparse(n.value) for n in cls.body if isinstance(n,ast.Assign) and
                any(isinstance(target,ast.Name) and target.id=="parametrize" for target in n.targets)]
            for f in cls.body:
                if not isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)) or not f.name.startswith("test_"): continue
                calls=[]
                for call in ast.walk(f):
                    if not isinstance(call,ast.Call): continue
                    actual=Chain(call.func)
                    logical=actual.replace("async_client.","client.",1).replace(".with_raw_response","").replace(".with_streaming_response","")
                    if logical in bindings: calls.append((logical,call))
                if not calls or len(set(op for op,_ in calls))!=1: raise ValueError(f"Unknown test dispatch in {file}::{cls.name}::{f.name}")
                op=calls[0][0]; bind=bindings[op]; src=SourceFor(root,op)
                sources[src]=hashlib.sha256(ReadWithin(root,src).encode()).hexdigest()
                params,notice=Signature(root,src,op.split(".")[-1],isinstance(f,ast.AsyncFunctionDef))
                if op in notices and notices[op]!=notice: raise ValueError("Inconsistent source notice")
                notices[op]=notice
                expectedWarning=any(isinstance(n,ast.Call) and Chain(n.func)=="pytest.warns" and n.args and
                    isinstance(n.args[0],ast.Name) and n.args[0].id=="DeprecationWarning" for n in ast.walk(f))
                if expectedWarning!=(notice is not None): raise ValueError(f"Deprecation assertion changed in {file}::{f.name}")
                upstream=f"{file}::{cls.name}::{f.name}"
                mode="negative" if f.name.startswith("test_path_params_") else "raw" if f.name.startswith("test_raw_response_") else "open" if f.name.startswith("test_streaming_response_") else "typed"
                suffix=bind["prepare"].removeprefix("PrepareExact")
                caseIds=[]
                for _,call in calls:
                    supplied=Arguments(call,params)
                    pathFields=re.findall(r"\{([^}]+)\}",bind["path"])
                    owned=set(bind["pathOwnedByRequest"])
                    if not set(pathFields)<=supplied.keys(): raise ValueError(f"Missing URL ID in {upstream}")
                    args=[supplied[k] for k in pathFields if k not in owned]
                    model={k:v for k,v in supplied.items() if k not in pathFields or k in owned}
                    if bind["request"] is None and model: raise ValueError(f"Unexpected input model in {upstream}: {model}")
                    path="/v1"+re.sub(r"\{([^}]+)\}",lambda m:quote(supplied[m[1]],safe=""),bind["path"])
                    logical={k:v for k,v in model.items() if k not in owned}
                    query=urlencode(QueryPairs(logical),quote_via=quote,safe="") if bind["method"]=="GET" else ""
                    url="https://example.test"+path+("?" + query if query else "")
                    hasBody=bind["request"] is not None and bind["method"]!="GET"
                    invalid=any(supplied[k]=="" for k in pathFields)
                    if invalid!=(mode=="negative"): raise ValueError(f"Unexpected negative case {upstream}")
                    payload={"pathArgs":args,"input":model if bind["request"] else None,"wireBody":logical if hasBody else None,"url":url,"path":path,"negative":invalid}
                    key=Compact(payload)
                    case=cases[op].setdefault(key,{"payload":payload,"upstream":[],"modes":[]})
                    if upstream not in case["upstream"]:case["upstream"].append(upstream)
                    if mode not in case["modes"]:case["modes"].append(mode)
                    caseIds.append(hashlib.sha256(key.encode()).hexdigest()[:16])
                rows.append({"upstream":upstream,"operation":op,"mode":mode,"asynchronous":isinstance(f,ast.AsyncFunctionDef),"binding":bind["prepare"],"bloodTest":"PinnedBehavior"+suffix,"caseIds":caseIds,"sources":[src],"deprecationNotice":notice,"assertsDeprecation":expectedWarning,"classParameters":classParameters,"decorators":[ast.unparse(d) for d in f.decorator_list]})
    assert len(rows)==416 and len({x["upstream"]for x in rows})==416
    assert all(cases.values()) and len(cases)==46
    return bindings,catalog,routes,gen,cases,sorted(rows,key=lambda x:x["upstream"]),sources,notices

def Render(root,sdk):
    bindings,catalog,routes,gen,cases,rows,sources,notices=Collect(root,sdk)
    output={}
    grouped={g:[] for g in Groups}
    inventory=[]
    declarations=[
        "namespace openai","",
        "// Exact pinned upstream deprecation decorator messages; no automatic logging.",
        "pub struct DataDeprecationNotice {", "    pub operation: str", "    pub message: str", "}", "",
        "pub fn DataRouteDeprecation(name:str) -> Option<DataDeprecationNotice> {",
        "    let notice:Option<str>=match name {",
    ]
    for op,notice in sorted(notices.items()):
        if notice is not None: declarations.append(f"        {Compact(op)} => .Some({Compact(notice)}),")
    declarations.extend([
        "        _=>.None,","    }",
        "    if notice is .Some(message) {return .Some(DataDeprecationNotice {operation:name.clone(),message:message.clone()})}",
        "    .None","}","",
        "pub fn DataOperation.DeprecationNotice<T>(op:DataOperation<T>) -> Option<DataDeprecationNotice> { DataRouteDeprecation(op.ContractName()) }",
        "pub fn VerifiedDataCall.DeprecationNotice<T>(call:VerifiedDataCall<T>) -> Option<DataDeprecationNotice> { DataRouteDeprecation(call.ContractName()) }","",
    ])
    output["src/Resources/DataDeprecations.blood"]="\n".join(declarations)
    for op,bind in bindings.items():
        group=op.split(".")[1]; suffix=bind["prepare"].removeprefix("PrepareExact")
        test=['test "PinnedBehavior'+suffix+'" {']
        notice=notices[op]
        if notice is None: setup=[f"    assert openai.DataRouteDeprecation({Compact(op)}) is .None"]
        else: setup=[f"    let .Some(notice)=openai.DataRouteDeprecation({Compact(op)}) else {{assert false;return}}",
            f"    assert notice.operation=={Compact(op)} && notice.message=={Compact(notice)}"]
        positives=negatives=0
        for i,(key,case) in enumerate(sorted(cases[op].items()),1):
            p=case["payload"]
            args=[Compact(a) for a in p["pathArgs"]]
            if bind["request"]:
                variable=f"input{i}"
                setup.append(f"    let {variable}=std.json.decode<{gen.Qualify(bind['request'])}>({Literal(p['input'])})?")
                args.append(variable)
            prepared=f"openai.{bind['prepare']}({', '.join(args)})"
            if p["negative"]:
                negatives+=1
                setup.append(f"    assert (try {prepared}) is .Err(openai.SdkError.InvalidRequest)")
            else:
                positives+=1
                setup.append(f"    let op{i}={prepared}?")
                if notice is None: setup.append(f"    assert op{i}.DeprecationNotice() is .None")
                else:
                    setup.append(f"    let .Some(notice{i})=op{i}.DeprecationNotice() else {{assert false;return}}")
                    setup.append(f"    assert notice{i}.operation=={Compact(op)} && notice{i}.message=={Compact(notice)}")
                response=Fixture(catalog["rules"],routes[op]["responseRule"])
                body=".None" if p["wireBody"] is None else f".Some({Literal(p['wireBody'])})"
                beta=str(op.startswith("client.vector_stores.")).lower()
                setup.append(f"    RunPinnedBehaviorCase(op{i},.{bind['method'].title()},{Compact(p['path'])},{Compact(p['url'])},{body},{Literal(response)},{beta})?")
            inventory.append({"operation":op,"id":hashlib.sha256(key.encode()).hexdigest()[:16],"payload":p,"upstream":sorted(case["upstream"]),"modes":sorted(case["modes"])})
        test.extend(setup);test.append("}")
        grouped[group].append("\n".join(test))
    for group,tests in grouped.items():
        output[f"tests/DataBehavior{Groups[group]}Tests.blood"]="namespace exactmodels\n\n// Generated from exact pinned upstream resource-test call arguments.\n\n"+"\n\n".join(tests)+"\n"
    stats={"upstreamDeclarations":len(rows),"operations":len(bindings),"uniqueCases":len(inventory),"positiveCases":sum(not x["payload"]["negative"] for x in inventory),"pathRejectionCases":sum(x["payload"]["negative"] for x in inventory),"deprecatedOperations":sum(v is not None for v in notices.values()),"upstreamWarningAssertions":sum(x["assertsDeprecation"] for x in rows)}
    output["docs/DataBehaviorFixtureInventory.json"]=json.dumps({"reference":Reference,"sourceSha256":sources,"counts":stats,"rows":rows,"cases":inventory},sort_keys=True,indent=2)+"\n"
    return output,stats

def Main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--python-sdk",type=Path,required=True)
    p.add_argument("--blood-sdk",type=Path,required=True)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    try:
        root=args.python_sdk.resolve(strict=True); sdk=args.blood_sdk.resolve(strict=True)
        output,stats=Render(root,sdk)
        for relative,data in output.items():
            path=sdk/relative
            if path.is_symlink() or not path.resolve().is_relative_to(sdk): raise ValueError(f"Unsafe output {relative}")
            if args.check:
                if path.read_bytes()!=data.encode(): raise ValueError(f"Source or fixture drift: {relative}")
            else: path.write_bytes(data.encode())
        print(json.dumps(stats,sort_keys=True))
    except (OSError,ValueError,KeyError,AssertionError) as error:
        raise SystemExit(str(error)) from error
if __name__=="__main__": Main()
