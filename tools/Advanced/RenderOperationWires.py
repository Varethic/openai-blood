#!/usr/bin/env python3
"""Render precise Advanced JSON method contracts from the checked source pin; never execute upstream."""
import argparse
import ast
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import re
import tempfile

from Regenerate import Pin, VerifySource
from RenderWireSchemas import Graph, Sample, Fixtures, FixturesText, FixtureCounts, Encode, Resolve, CatalogText

INDEX = re.compile(r'<code title="([^"]+)">client\.([\w.]+)\.<a href="([^"]+)">([^<]+)</a>(.*?) -> (.*?)</code>')
GROUPS = set("admin beta containers skills webhooks realtime live safety decisions completions".split())
DISPATCH = {f"self._{verb}": verb.upper() for verb in ("get", "post", "patch", "put", "delete")}
DISPATCH["self._get_api_list"] = "GET"
CONDITIONAL = {"ContainersFilesCreate", "SkillsCreate", "SkillsVersionsCreate"}
PAGE_NAMES = {"SyncPage", "SyncCursorPage", "SyncConversationCursorPage", "SyncNextCursorPage", "SyncTokenPage"}

def Methods(source):
    methods = {}
    for file in [source/"api.md", *sorted((source/"src/openai/resources").rglob("api.md"))]:
        for route, group, path, method, _, _ in INDEX.findall(file.read_text(encoding="utf-8")):
            if group.split(".")[0] in GROUPS and not group.startswith("beta.responses"):
                key = f"client.{group}.{method}"
                assert key not in methods, key
                methods[key] = (route, path.removeprefix("./"), method)
    for name in ("sessions", "transcription_sessions"):
        key = f"client.beta.realtime.{name}.create"
        assert key not in methods
        methods[key] = (f"post /realtime/{name}", f"src/openai/resources/beta/realtime/{name}.py", "create")
    return methods

def DictKeys(expr):
    if isinstance(expr, ast.Call) and expr.args:
        expr = expr.args[0]
    assert isinstance(expr, ast.Dict), ast.unparse(expr)
    assert all(isinstance(key,ast.Constant) and isinstance(key.value,str) for key in expr.keys)
    return [key.value for key in expr.keys]

def Project(graph, index, keys, binding):
    node = Resolve(graph.nodes, index)
    if node["kind"]=="union":
        kwargs = {}
        if node.get("discriminator") in keys: kwargs["discriminator"] = node["discriminator"]
        return graph.Node("union", items=[Project(graph, x, keys, binding) for x in node["items"]], **kwargs)
    assert node["kind"]=="object", (binding,node)
    fields = [f.copy() for f in node["fields"] if f["name"] in keys]
    assert fields or not keys, (binding, keys)
    # The published SDK explicitly represents the reference branch, not a raw file encoded as JSON.
    if binding=="ContainersFilesCreate":
        for f in fields:
            if f["name"]=="file_id": f["required"] = True
    return graph.Node("object", fields=fields)

def Annotation(graph, p, expr):
    if isinstance(expr, ast.IfExp):
        return graph.Node("union", items=[Annotation(graph,p,expr.body), Annotation(graph,p,expr.orelse)])
    return graph.Annotation(p,expr)

def Body(graph, p, fn, args, binding):
    expr = args.get("body")
    if expr is None:
        return "none", None, []
    if binding=="RealtimeCallsCreate":
        assert ast.unparse(expr)=="multipart_body" and "files" in args and "content" in args
        return "sdp_or_multipart", None, ["sdp","session"]
    assert isinstance(expr,ast.Call) and ast.unparse(expr.func)=="maybe_transform" and len(expr.args)==2, binding
    body=expr.args[0]
    if binding=="BetaAgentsSessionsCreate":
        helper=next(c for c in ast.walk(fn) if isinstance(c,ast.Call) and ast.unparse(c.func)=="prepare_session_create")
        keys=DictKeys(helper.args[1])
    elif binding in CONDITIONAL:
        helper=next(c for c in ast.walk(fn) if isinstance(c,ast.Call) and ast.unparse(c.func)=="deepcopy_with_paths")
        keys=DictKeys(helper.args[0])
    else:
        keys=DictKeys(body)
    root=Project(graph, Annotation(graph,p,expr.args[1]), keys, binding)
    return ("json_or_multipart" if binding in CONDITIONAL else "json"),root,keys

def Page(graph,p,kind,item,cls):
    itemroot=graph.Annotation(p,item)
    fields=[]
    for a in cls.body:
        if not isinstance(a,ast.AnnAssign) or not isinstance(a.target,ast.Name):continue
        name=a.target.id
        if name=="data":
            assert ast.unparse(a.annotation)=="List[_T]"
            idx=graph.Node("array",items=[itemroot])
        else:
            idx=graph.Annotation("src/openai/pagination.py", a.annotation)
        field={"name":name,"schema":idx,"required":a.value is None}
        if a.value is not None:field.update(defaultKind="literal",defaultValue=ast.literal_eval(a.value))
        fields.append(field)
    assert any(f["name"]=="data" and f["required"] for f in fields),kind
    return graph.Node("object",fields=fields)

def Response(graph,p,fn,args,binding,pages):
    annotation = fn.returns
    if isinstance(annotation,ast.Subscript) and ast.unparse(annotation.value) in PAGE_NAMES:
        name=ast.unparse(annotation.value)
        assert ast.unparse(args["page"])==ast.unparse(annotation),binding
        return "page",Page(graph,p,name,annotation.slice,pages[name]),name
    if isinstance(annotation,ast.Constant) and annotation.value is None:
        return "empty",None,None
    if ast.unparse(annotation)=="_legacy_response.HttpxBinaryResponseContent":
        return "raw",None,None
    if isinstance(annotation,ast.Subscript) and ast.unparse(annotation.value)=="Stream":
        assert ast.unparse(args["stream"])=="True",binding
        return "sse",None,None
    if "stream" in args:
        assert "cast_to" in args and isinstance(annotation,ast.BinOp),binding
        annotation=args["cast_to"]
    return "json",graph.Annotation(p,annotation),None

def SourcePath(expr):
    if isinstance(expr,ast.Call):
        assert ast.unparse(expr.func)=="path_template"
        expr=expr.args[0]
    if isinstance(expr,ast.JoinedStr):
        return "".join(x.value if isinstance(x,ast.Constant) else "{"+ast.unparse(x.value)+"}" for x in expr.values)
    assert isinstance(expr,ast.Constant) and isinstance(expr.value,str)
    return expr.value

def AuditDtoRecords(sdk,rows,catalog):
    """Verify generated operation DTO names, wire keys and omission markers against source roots."""
    records={}
    for path in sorted((sdk/"src/Models/Advanced").glob("*.blood")):
        for name,content in re.findall(r"pub struct (\w+) \{\n(.*?)\n\}",path.read_text(encoding="utf-8"),re.S):
            fields={}
            for attrs,field,annotation in re.findall(r"((?:    @std\.Json\([^\n]*\)\n)?)    pub (\w+): ([^\n]+)",content):
                rename=re.search(r'rename: "([^"]+)"',attrs)
                key=rename[1] if rename else field
                fields[key]={"omitted": "omit_empty" in attrs, "annotation":annotation}
            assert name not in records,name
            records[name]=fields
    nodes=catalog["nodes"]
    def Fields(index):
        root=Resolve(nodes,index)
        if root["kind"]=="union":
            arms=[Fields(i) for i in root["items"]]
            names=set().union(*(set(a) for a in arms))
            return {n:all(a.get(n,False) for a in arms) for n in names}
        assert root["kind"]=="object",root
        return {f["name"]:f["required"] for f in root["fields"]}
    request_count=result_count=factory_defaults=0
    for row in rows:
        c=catalog["operations"][row["binding"]]
        for typ,mode in (("request","bodyMode"),("response","responseMode")):
            if typ=="request" and c[mode]!="json":continue
            if typ=="response" and c[mode] not in ("json","page"):continue
            root=catalog["roots"][c[typ+"Schema"]]
            name=row[typ]
            if typ=="response" and c[mode]=="page":
                root=next(f["schema"] for f in Resolve(nodes,root)["fields"] if f["name"]=="data")
                root=Resolve(nodes,root)["items"][0]
                name=name.removeprefix("AdvancedPage<").removesuffix(">")
            if name=="std.json.Value":continue
            expected=Fields(root)
            actual=records[name]
            assert set(actual)==set(expected),(name,set(actual)^set(expected))
            if typ=="request" and "stream" in expected:
                def StreamArms(index):
                    node=Resolve(nodes,index)
                    if node["kind"]=="union":
                        return [x for arm in node["items"] for x in StreamArms(arm)]
                    assert node["kind"]=="object"
                    return [f["schema"] for f in node["fields"] if f["name"]=="stream"]
                def StreamValues(index):
                    node=Resolve(nodes,index)
                    if node["kind"]=="union":
                        return [x for arm in node["items"] for x in StreamValues(arm)]
                    if node["kind"]=="null":return [None]
                    assert node["kind"]=="literal" and all(type(value) is bool for value in node["literals"])
                    return node["literals"]
                values=[v for arm in StreamArms(root) for v in StreamValues(arm)]
                assert True in values and False in values and not expected["stream"]
                annotation="Option<Option<bool>> = .None" if None in values else "Option<bool> = .None"
                assert actual["stream"]=={"omitted":True,"annotation":annotation},(name,actual["stream"],annotation)
            for key,required in expected.items():
                if actual[key]["omitted"]==required:
                    assert (typ=="response" and "Vaults" in row["binding"] and key=="metadata" and not required
                            and actual[key]["annotation"]=="Map<str, str> = Map.new()"),(name,key,required,actual[key])
                    factory_defaults+=1
            if typ=="request":request_count+=1
            else:result_count+=1
    assert (request_count,result_count,factory_defaults)==(109,288,4),(request_count,result_count,factory_defaults)
    print(f"DTO source audit: {request_count} request, {result_count} result/page item, {factory_defaults} source default-factory exceptions")

def Build(source,sdk):
    graph=Graph(source)
    methods=Methods(source)
    rows=json.loads((sdk/"docs/AdvancedOperations.json").read_text(encoding="utf-8"))
    assert len(rows)==len(methods)==318 and {r["operation"] for r in rows}==set(methods)
    @lru_cache(None)
    def Module(p): return ast.parse((source/p).read_text(encoding="utf-8"))
    pages={c.name:c for c in Module("src/openai/pagination.py").body if isinstance(c,ast.ClassDef) and c.name in PAGE_NAMES}
    contracts={}
    for row in rows:
        binding=row["binding"]
        route,p,method=methods[row["operation"]]
        assert route==row["method"].lower()+" "+row["path"],binding
        fn=[n for c in Module(p).body if isinstance(c,ast.ClassDef) and "SyncAPIResource" in [ast.unparse(b) for b in c.bases] for n in c.body if isinstance(n,ast.FunctionDef) and n.name==method][-1]
        dispatch=[c for c in ast.walk(fn) if isinstance(c,ast.Call) and ast.unparse(c.func) in DISPATCH]
        assert len(dispatch)==1,binding
        call=dispatch[0]
        args={k.arg:k.value for k in call.keywords}
        verb=DISPATCH[ast.unparse(call.func)]
        if "method" in args:verb=ast.literal_eval(args["method"]).upper()
        assert verb==row["method"] and SourcePath(call.args[0])==row["path"],binding
        bmode,broot,bodyfields=Body(graph,p,fn,args,binding)
        rmode,rroot,pagekind=Response(graph,p,fn,args,binding,pages)
        query=[n.value for n in ast.walk(fn) if isinstance(n,ast.keyword) and n.arg=="query"]
        assert len(query)<=1,binding
        qfields=DictKeys(query[0]) if query else []
        contract=dict(operation=row["operation"],source=p,method=verb,path=row["path"],
                      bodyMode=bmode,responseMode=rmode,pathFields=re.findall(r"\{(\w+)\}",row["path"]),
                      bodyFields=bodyfields,queryFields=qfields,streamCapable="stream" in args,pageKind=pagekind,
                      requestSchema=None,responseSchema=None)
        for suffix,root in (("request",broot),("response",rroot)):
            if root is not None:
                name=binding+"."+suffix
                graph.exported[name]=root
                contract[suffix+"Schema"]=name
        contracts[binding]=contract
    allowed={("src/openai/types/skill_create_params.py","FileTypes"),("src/openai/types/skills/version_create_params.py","FileTypes"),("src/openai/types/containers/file_create_params.py","FileTypes")}
    assert set(graph.unsupported)<=allowed,graph.unsupported
    assert all(n["kind"]!="pending" for n in graph.nodes)
    catalog={"format":1,"pin":Pin,"roots":graph.exported,"nodes":graph.nodes,"operations":contracts}
    assert Counter(c["bodyMode"] for c in contracts.values())=={"json":109,"none":205,"json_or_multipart":3,"sdp_or_multipart":1}
    assert Counter(c["responseMode"] for c in contracts.values())=={"json":233,"page":67,"raw":6,"empty":11,"sse":1}
    assert len(graph.exported)==412
    AuditDtoRecords(sdk, rows, catalog)
    return graph,catalog

def Subset(catalog,names):
    roots={}
    indices={}
    def Include(i):
        if i in indices:return
        indices[i]=len(indices)
        n=catalog["nodes"][i]
        for extra in n.get("items",[]):Include(extra)
        for f in n.get("fields",[]):Include(f["schema"])
    operations={n:catalog["operations"][n] for n in names}
    for c in operations.values():
        for k in ("requestSchema","responseSchema"):
            if c[k]:
                root=catalog["roots"][c[k]]
                Include(root)
                roots[c[k]]=indices[root]
    nodes=[]
    for i in indices:
        n=catalog["nodes"][i].copy()
        if "fields" in n:n["fields"]=[{**f,"schema":indices[f["schema"]]} for f in n["fields"]]
        if "items" in n:n["items"]=[indices[a] for a in n["items"]]
        nodes.append(n)
    return {"format":1,"pin":Pin,"roots":roots,"nodes":nodes,"operations":operations}

def OperationCatalogText(catalog):
    # One root, graph node, and method contract per line for reviewable stable diffs.
    graph = CatalogText(catalog).rstrip()
    assert graph.endswith("}")
    return graph[:-1]+',"operations":{\n'+",\n".join(Encode(name)+":"+Encode(value) for name,value in catalog["operations"].items())+'\n}}\n'

def SourceFixtures(catalog):
    tests,excluded=Fixtures(catalog)
    assert not excluded,excluded
    by={f["typeName"]:f for f in tests}
    for binding,c in catalog["operations"].items():
        if c["responseMode"]!="page":continue
        root=catalog["roots"][c["responseSchema"]]
        data=next(f for f in Resolve(catalog["nodes"],root)["fields"] if f["name"]=="data")
        item=Resolve(catalog["nodes"],data["schema"])["items"][0]
        fixture=by[c["responseSchema"]]
        shape=Resolve(catalog["nodes"],item)
        arms=shape["items"] if shape["kind"]=="union" else [item]
        for arm in arms:
            try:
                sample=Sample(catalog["nodes"],arm,(),shape.get("discriminator"))
            except ValueError:continue
            fixture.setdefault("alternatives",[]).append({**fixture["wire"],"data":[sample]})
    return tests,excluded

def Run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--sdk",type=Path,default=Path(__file__).resolve().parents[2])
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check",action="store_true")
    mode.add_argument("--output",type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="OpenaiOperationWire") as tmp:
        source=VerifySource(args.source.resolve(),Path(tmp)/"source")
        graph,catalog=Build(source,args.sdk.resolve())
        fixture,excluded=SourceFixtures(catalog)
        selected=Subset(catalog,["RealtimeClientSecretsCreate","DecisionsCreate","BetaAgentsSessionsArtifactsList","OrgCertificatesActivate","ContainersFilesCreate","SkillsCreate","SkillsVersionsCreate","RealtimeCallsCreate","BetaAgentsSessionsCreate","BetaAgentsSessionsEventsStream","BetaRealtimeTranscriptionSessionsCreate","BetaChatkitThreadsListItems","BetaAgentsSessionsEventsCreate"])
        text=Encode(selected)
        assert '"#' not in text
        files={
            "docs/AdvancedOperationWires.json":OperationCatalogText(catalog),
            "tools/Advanced/Fixtures/OperationWireSamples.json":FixturesText(fixture,excluded),
            "tests/Advanced/OperationWireFixture.blood":'namespace openai\n\npriv fn AdvancedOperationFixtureCatalog() -> AdvancedOperationWireCatalog fails { AdvancedOperationWireError } {\n    AdvancedOperationWireCatalog.New(r#"'+text+'"#)?\n}\n',
        }
        if args.output:
            if args.output.exists() and (not args.output.is_dir() or any(args.output.iterdir())):raise ValueError("Expected a new or empty output directory")
            for path,data in files.items():
                target=args.output/path
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text(data,encoding="utf-8",newline="\n")
        else:
            for path,data in files.items():
                assert (args.sdk/path).read_text(encoding="utf-8")==data,path
        print("Contracts",len(catalog["operations"]),"roots",len(catalog["roots"]),"nodes",len(catalog["nodes"]))
        print("Fixture counts",FixtureCounts(fixture),"unsupported",dict(graph.unsupported))

if __name__=="__main__":Run()
