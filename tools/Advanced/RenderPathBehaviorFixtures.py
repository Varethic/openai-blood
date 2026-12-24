#!/usr/bin/env python3
"""Generate exact empty path parameter parity fixtures from the pinned Python test declarations."""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import tarfile

from DeprecationSource import NoticesFromArchive,NoticeAssertions,VerifiedNoticeGate
from PathDiagnosticSource import ArchiveGuardOrders,DiagnosticAssertions

Pin="3e432ed070623e8b2ea7e131d06b297ca0d36b73"
ArchiveDigest="8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949"
Groups=("admin/","beta/","containers/","realtime/","live/","skills/","webhooks/","safety/")
RootFiles={"test_completions.py","test_containers.py","test_decisions.py","test_live.py","test_realtime.py","test_skills.py","test_webhooks.py"}
Prefix="tests/api_resources/"
def Scope(path):
    if not path.startswith(Prefix) or not path.endswith(".py"):return False
    rel=path.removeprefix(Prefix)
    if not Path(rel).name.startswith("test_"):return False
    if rel=="beta/test_responses.py" or rel.startswith("beta/responses/"):return False
    return rel.startswith(Groups) or rel in RootFiles

def Chain(expr):
    if isinstance(expr,ast.Name):return [expr.id]
    if isinstance(expr,ast.Attribute):
        inner=Chain(expr.value)
        return inner+[expr.attr] if inner else []
    return []

def Calls(test,byOperation):
    rows=[]
    for n in ast.walk(test):
        if not isinstance(n,ast.Call):continue
        chain=Chain(n.func)
        if not chain or chain[0] not in ("client","async_client","admin_client","async_admin_client"):continue
        operation="client."+".".join(v for v in chain[1:] if v not in ("with_raw_response","with_streaming_response"))
        if operation in byOperation:rows.append((n,byOperation[operation]))
    return rows

def TestFunctions(tree,path):
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith("test_"):
            yield path+"::"+n.name,n
        if isinstance(n,ast.ClassDef):
            for f in n.body:
                if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)) and f.name.startswith("test_"):
                    yield path+"::"+n.name+"::"+f.name,f

def VerifiedArchive(source):
    if hashlib.sha256(source.read_bytes()).hexdigest()!=ArchiveDigest:raise ValueError("Expected SHA-verified pinned OpenAI Python archive")
    with tarfile.open(source,"r:gz") as archive:
        prefix="openai-python-"+Pin+"/"
        for item in archive:
            if not item.isfile() or not item.name.startswith(prefix):continue
            rel=item.name[len(prefix):]
            if Scope(rel):yield rel,ast.parse(archive.extractfile(item).read().decode("utf-8"))

def ExistingPlans(sdk,operations):
    rows={}
    for f in sorted((sdk/"tests/Advanced").glob("*.blood")):
        text=f.read_text()
        # Use the actual native route fixture's complete prepared-call argument list.
        for match in re.finditer(r'test "Advanced (\w+) dispatches its pinned route" \{\n(.*?)(?=\n\})',text,re.S):
            name,body=match.groups()
            if name not in operations:continue
            plan=re.search(r"let plan = (Prepare"+name+r")\(([^\n]*)\)\?",body)
            if not plan:raise ValueError("Missing exact prepared route fixture: "+name)
            cfg=re.search(r"^    let cfg = (.+)$",body,re.M)
            if not cfg:raise ValueError("Missing fixture config: "+name)
            assert name not in rows,name
            rows[name]={"cfg":cfg.group(1),"call":plan.group(1),"args":plan.group(2),"file":f.relative_to(sdk).as_posix(),
                        "fixture":f"Advanced {name} dispatches its pinned route"}
    return rows

def EmptyPathCases(test,byOperation):
    if not test.name.startswith("test_path_params_"):return None
    cases=[]
    for w in ast.walk(test):
        if not isinstance(w,(ast.With,ast.AsyncWith)):continue
        for item in w.items:
            context=item.context_expr
            if not isinstance(context,ast.Call) or ast.unparse(context.func)!="pytest.raises":continue
            if not context.args or ast.unparse(context.args[0])!="ValueError":continue
            match=next((k.value for k in context.keywords if k.arg=="match"),None)
            if not isinstance(match,ast.Constant) or not isinstance(match.value,str):raise ValueError("Expected pinned exact error regex")
            key=re.search(r"Expected a non-empty value for `(\w+)` but received ''",match.value)
            if not key:raise ValueError("Unexpected negative path assertion: "+match.value)
            nested=ast.Module(body=w.body,type_ignores=[])
            calls=Calls(nested,byOperation)
            if len(calls)!=1:raise ValueError("Expected one client dispatch in path test")
            call,binding=calls[0]
            args={k.arg:k.value for k in call.keywords}
            # Some positional-only IDs use a positional empty string. The asserted ID is still explicit in the upstream regex.
            empty=isinstance(args.get(key.group(1)),ast.Constant) and args[key.group(1)].value==""
            if not empty:empty=any(isinstance(a,ast.Constant) and a.value=="" for a in call.args)
            if not empty:raise ValueError("Empty wire path value absent")
            cases.append((binding,key.group(1)))
    if not cases:raise ValueError("No exact empty path parameter assertions in "+test.name)
    bindings={b for b,_ in cases}
    if len(bindings)!=1:raise ValueError("Unexpected multi-operation path test")
    return cases

def FixtureArguments(args,pathFields):
    assert args.startswith("cfg")
    index=3;pieces=[]
    for key in pathFields:
        match=re.match(r',\s*("(?:\\.|[^"\\])*")',args[index:])
        if not match:raise ValueError("Expected literal prepared path arg for "+key+": "+args)
        pieces.append(match[1])
        index+=match.end()
    return pieces,args[index:]

def PrepareSignature(sdk,name,fields,fixtureFile):
    # Check that the fixture's literal path arguments follow the actual public prepared method signature.
    matches=[]
    for file in (sdk/"src/Resources/Advanced").glob("*.blood"):
        source=file.read_text()
        m=re.search(r"pub fn Prepare"+re.escape(name)+r"\(([^\n]*)\) -> AdvancedCall",source)
        if m:matches.append((file,m[1]))
    if len(matches)!=1:raise ValueError("Expected one actual prepared signature: "+name)
    file,args=matches[0]
    declared=re.findall(r"(\w+)\s*:\s*str\b",args)
    names=[f.split("_")[0]+"".join(w[:1].upper()+w[1:] for w in f.split("_")[1:]) for f in fields]
    if declared[:len(names)]!=names:raise ValueError(f"{name} source prepared path order {declared} != {names}")
    return file.relative_to(sdk).as_posix()

def Build(sdk,source):
    rows=json.loads((sdk/"docs/AdvancedOperations.json").read_text())
    contracts=json.loads((sdk/"docs/AdvancedOperationWires.json").read_text())["operations"]
    byOperation={r["operation"]:r["binding"] for r in rows}
    notices=NoticesFromArchive(source,rows,contracts)
    orders=ArchiveGuardOrders(source,rows,contracts)
    plans=ExistingPlans(sdk,contracts)
    assert set(plans)==set(contracts),set(contracts)-set(plans)
    cases={}
    upstreamRows=[]
    for file,tree in VerifiedArchive(source):
        for key,test in TestFunctions(tree,file):
            dispatches=Calls(test,byOperation)
            negative=EmptyPathCases(test,byOperation)
            mapped=sorted({binding for _,binding in dispatches})
            warning=any(isinstance(n,ast.Call) and ast.unparse(n.func)=="pytest.warns" for n in ast.walk(test))
            upstreamRows.append({"upstream":key,"name":test.name,"async":isinstance(test,ast.AsyncFunctionDef),"pythonWarning":warning,
                                 "bindings":mapped,"negative":negative or [],"decorators":[ast.unparse(d) for d in test.decorator_list]})
            if negative:
                binding=negative[0][0]
                fields=[f for _,f in negative]
                expected=contracts[binding]["pathFields"]
                assert set(fields)==set(expected) and len(fields)==len(expected),(key,fields,expected)
                case=cases.setdefault(binding,{"pathFields":expected,"upstream":[]})
                if warning:
                    assert binding in notices,(key,binding)
                    case["deprecationNotice"]=notices[binding]
                case["upstream"].append(key)
    # Scope is the exact upstream path-test list, not all declared routes.
    for binding,case in cases.items():
        pathFields=case["pathFields"]
        fixture=plans[binding]
        case.update(fixture)
        case["source"]=contracts[binding]["source"]
        case["preparedSource"]=PrepareSignature(sdk,binding,pathFields,fixture["file"])
        pieces,tail=FixtureArguments(fixture["args"],pathFields)
        invocations=[]
        for i in range(len(pathFields)):
            args=[*pieces];args[i]='""'
            invocations.append(fixture["call"]+"(cfg, "+", ".join(args)+tail+")")
        case["invocations"]=invocations
        case["diagnosticGuardOrder"]=orders[binding]
        case["detailedInvocations"]=[call.replace(fixture["call"]+"(",fixture["call"]+"PathChecked(",1) for call in invocations]
        if len(pathFields)>1:case["allEmptyDetailedInvocation"]=fixture["call"]+"PathChecked(cfg, "+", ".join(['""']*len(pathFields))+tail+")"
        case["testName"]=f"Advanced {binding} rejects every pinned empty path ID before HTTP dispatch"
    return cases,upstreamRows,plans,contracts

def Render(cases):
    outputs={}
    # Partition generated tests by sorted binding into bounded source files.
    names=sorted(cases)
    for start in range(0,len(names),30):
        shard=names[start:start+30]
        i=start//30+1
        lines=["namespace openai",""]
        for name in shard:
            case=cases[name]
            lines += [f'priv fn RunPinnedPath{name}() -> bool needs {{http.Client,http.ClientStubCtrl}} fails {{SdkError}} {{',
                      f'    let cfg = {case["cfg"]}']
            for j,call in enumerate(case["invocations"]):
                lines+=["    {"]+["    "+line for line in DiagnosticAssertions(case["detailedInvocations"][j],case["pathFields"][j])]+["    }"]
                lines+=NoticeAssertions(case.get("deprecationNotice"),indent="    ")
                lines += [f"    assert try {{ let plan = {call}?; let _ = plan.Raw()?; false }}",
                          "           catch { SdkError.InvalidRequest => true, other => fail other }"]
            if case.get("allEmptyDetailedInvocation"):
                lines+=["    {"]+["    "+line for line in DiagnosticAssertions(case["allEmptyDetailedInvocation"],case["diagnosticGuardOrder"][0])]+["    }"]
            lines += ["    assert http.ClientStubCtrl.request_count()==0 && http.ClientStubCtrl.open_body_count()==0","    true","}","",f'test "{case["testName"]}" {{',
                      "    provide {http.Client.Stub(http.ClientStubConfig.empty()),std.tasks.Tasks=std.tasks.PoolTasks} {",
                      f"        assert RunPinnedPath{name}()?",
                      f"        let results=std.tasks.for_n_bounded<Result<bool,SdkError>>(1,1,|_i:u64|->Result<bool,SdkError> {{try RunPinnedPath{name}()}})",
                      "        assert results.len()==1 && results[0] is .Ok(true) && http.ClientStubCtrl.request_count()==0 && http.ClientStubCtrl.open_body_count()==0","    }","}",""]
            case["testFile"]=f"tests/Advanced/PathValidation{i}Tests.blood"
        outputs[f"tests/Advanced/PathValidation{i}Tests.blood"]="\n".join(lines).rstrip()+"\n"
    outputs["docs/AdvancedPathBehaviorCases.json"]=json.dumps({"pin":Pin,"operationCount":len(cases),
        "emptyPathCount":sum(len(v["pathFields"]) for v in cases.values()),
        "cases":{name:cases[name] for name in names}},indent=2)+"\n"
    return outputs

def NativeVerified(reports,cases):
    expected={"openai."+case["testName"] for case in cases.values()}
    passed=set()
    for report in reports:
        raw=json.loads(report.read_text(encoding="utf-8"))
        choices=raw.get("choices",[])
        names={choice["name"] for choice in choices}
        if not raw.get("ok") or len(choices)!=len(names) or raw.get("passed")!=len(choices) or any(raw.get(k,0) for k in ("failed","skipped","refused")) or any(c.get("engine")!="native" or c.get("refusal") for c in choices):
            raise ValueError("Native report does not establish exact choices passed: "+str(report))
        if not raw.get("compiler_hash") or not raw.get("head") or raw.get("executed",0)+raw.get("cached",0)!=len(choices):
            raise ValueError("Native report lacks traceable execution/compiler evidence")
        if names-expected:raise ValueError("Unrelated native choices in exact Advanced path report")
        if passed&names:raise ValueError("Duplicate path choices in supplied reports")
        passed.update(names)
    return passed

def Evidence(upstreamRows,cases,plans,contracts,verified,noticeGate=False):
    rows=[]
    for row in upstreamRows:
        bindings=row["bindings"]
        source=[]
        tests=[]
        for b in bindings:
            if b in plans:
                tests.append(plans[b]["fixture"])
            source.append(contracts[b]["source"])
        if row["negative"]:
            case=cases[row["negative"][0][0]]
            native="openai."+case["testName"] in verified
            status="verified-alternate" if native else "unverified"
            tests=[case["testName"]] if native else []
            info=f"All {len(case['pathFields'])} pinned empty path-ID calls use the actual prepared binding, expect typed InvalidRequest, assert zero HTTP dispatch and zero open handles in both direct and explicit native structured-task invocation." if native else "Exact generated negative cases prepared but not yet native-tested."
            limits="The original native InvalidRequest remains; the additive PathChecked plan gives exact field and empty-value message before dispatch. Native typed failure replaces Python ValueError class identity."
            if native and noticeGate:info+=" Exact PathChecked field and message for every empty ID plus actual first guard order when multiple IDs are empty, direct and task lanes."
            elif native:status="partial";limits+=" Exact new diagnostic assertions require the current complete native gate, not prior same-name reports."
            if row["async"]:limits+=" Source async-client preflight does not dispatch HTTP; verified native structured-task alternate with identical typed rejection. No Python async or aiohttp identity claim."
            if row["pythonWarning"]:
                if case.get("deprecationNotice") and native and noticeGate:
                    info+=" Exact runtime decorator notice is explicitly retrieved before each invalid-ID preflight in both native lanes."
                    limits+=" Caller-controlled native notice replaces the Python runtime warning context; no ambient Warning object/count identity."
                else:
                    status="partial" if native else "unverified"
                    limits+=" Pinned warning assertion not covered by native evidence."
            source=[case["source"]]
        elif tests:
            status="partial"
            info="Actual pinned route fixture exercises typed native caller and local HTTP stub with synthetic response; raw status and owned Open/close lifecycle are exercised."
            limits="Exact upstream fixture values, strict/loose Python response interpretation, and every decorator parameter variant not all reproduced; raw parse/stream closure assertions not all audited for this case."
            if row["async"]:limits+=" Async Python/aiohttp invocation is not reproduced; route behavior tested natively."
        else:
            status="unverified"
            info="No whole-case native evidence mapping yet."
            limits="Generated test declaration retained in denominator; no claim from route or type names."
        rows.append(dict(upstream=row["upstream"],status=status,bloodTests=tests,evidence=info,limitations=limits,sources=sorted(set(source))))
    return rows

def Run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sdk",type=Path,required=True)
    p.add_argument("--source",type=Path,required=True)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output",type=Path)
    mode.add_argument("--check",action="store_true")
    p.add_argument("--evidence",type=Path,help="Write separate audit rows; optional exact native JSON reports support verified paths")
    p.add_argument("--native-report",type=Path,action="append",default=[],help="Exact disjoint native path-test report(s)")
    p.add_argument("--gate-summary",type=Path,help="Exact fresh integrated source summary required before warning credit")
    args=p.parse_args()
    cases,upstreamRows,plans,contracts=Build(args.sdk.resolve(),args.source.resolve())
    outputs=Render(cases)
    if args.output:
        if args.output.exists() and any(args.output.iterdir()):raise ValueError("Require new or empty output directory")
        for rel,value in outputs.items():
            path=args.output/rel;path.parent.mkdir(exist_ok=True,parents=True);path.write_text(value,encoding="utf-8",newline="\n")
    else:
        for rel,value in outputs.items():
            if (args.sdk/rel).read_text(encoding="utf-8")!=value:raise ValueError("Fixture differs from pinned source: "+rel)
    if args.evidence:
        noticeGate=VerifiedNoticeGate(args.sdk,args.gate_summary,args.native_report) if args.gate_summary else False
        result=Evidence(upstreamRows,cases,plans,contracts,NativeVerified(args.native_report,cases),noticeGate)
        args.evidence.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
        print("Evidence statuses",Counter(r["status"] for r in result))
    print("Generated declarations",len(upstreamRows),"path operations",len(cases),"IDs",sum(len(v["pathFields"]) for v in cases.values()))
    print("Upstream path test declarations",sum(len(v["upstream"]) for v in cases.values()))

if __name__=="__main__":Run()
