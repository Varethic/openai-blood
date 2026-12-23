#!/usr/bin/env python3
"""Build the strict advanced JSON annotation catalog from the verified source pin."""
import argparse
import ast
from collections import Counter
import json
from pathlib import Path
import tempfile

from NestedModels import Nested
from Regenerate import Pin, VerifySource

class Graph:
    def __init__(self, root):
        self.res = Nested(root, None, None, None, None, None, None)
        self.nodes=[]; self.intern={}; self.named={};self.exported={};self.unsupported=Counter();self.metadata=Counter()
    def Node(self,kind,**kw):
        row={'kind':kind,**kw}
        key=json.dumps(row,sort_keys=True,separators=(',',':'))
        if key not in self.intern:
            self.intern[key]=len(self.nodes);self.nodes.append(row)
        return self.intern[key]
    def Unknown(self,p,name):
        self.unsupported[(p,name)]+=1
        return self.Node('unsupported',reason=name)
    def Annotation(self,p,n):
        n=self.res.unwrap(n)
        if n is None:return self.Unknown(p,'<none>')
        if isinstance(n,ast.BinOp) and isinstance(n.op,ast.BitOr):
            return self.Node('union',items=[self.Annotation(p,x) for x in (n.left,n.right)])
        if isinstance(n,ast.Subscript):
            op=self.res.bare(n.value).rsplit('.',1)[-1]; args=self.res.args(n)
            if op in {'Required','NotRequired','Annotated'}:
                if op=='Annotated':
                    disc=next((x.value.value for x in ast.walk(n) if isinstance(x,ast.keyword) and x.arg=='discriminator' and isinstance(x.value,ast.Constant) and isinstance(x.value.value,str)),None)
                    for extra in args[1:]: self.metadata[ast.unparse(extra).split('(')[0]]+=1
                    if disc and isinstance(args[0],ast.Subscript) and self.res.bare(args[0].value).split('.')[-1]=='Union':
                        return self.Node('union',items=[self.Annotation(p,x) for x in self.res.args(args[0])],discriminator=disc)
                return self.Annotation(p,args[0])
            if op=='Optional': return self.Node('union',items=[self.Annotation(p,args[0]),self.Node('null')])
            if op=='Union':
                arms=[self.Annotation(p,x) for x in args if self.res.bare(x) not in ('Omit','NotGiven')]
                return self.Node('union',items=arms)
            if op=='Literal' and all(isinstance(x,ast.Constant) and (type(x.value) in (str,int,bool,float) or x.value is None) for x in args):
                return self.Node('literal',literals=[x.value for x in args])
            if op in {'List','list','Iterable','Sequence','SequenceNotStr','Collection','Set','set'} and len(args)==1:
                return self.Node('array',items=[self.Annotation(p,args[0])])
            if op=='Tuple':
                if len(args)==2 and isinstance(args[1],ast.Constant) and args[1].value is Ellipsis:return self.Node('array',items=[self.Annotation(p,args[0])])
                return self.Node('tuple',items=[self.Annotation(p,x) for x in args])
            if op in {'Dict','dict','Mapping','MutableMapping'} and len(args)==2 and self.res.bare(args[0])=='str':
                return self.Node('map',items=[self.Annotation(p,args[1])])
            # Generic paginated result models not present in actual canonical classes.
            return self.Unknown(p,self.res.bare(n))
        name=self.res.bare(n)
        prim={'str':'string','StrictStr':'string','int':'integer','StrictInt':'integer','float':'number','StrictFloat':'number','bool':'boolean','StrictBool':'boolean','object':'any','builtins.object':'any','Any':'any','None':'null','NoneType':'null','dict':'object','Dict':'object','list':'array','List':'array','JSON':'any'}
        if name in prim:
            kind=prim[name]
            if kind=='object':return self.Node('map',items=[self.Node('any')])
            if kind=='array':return self.Node('array',items=[self.Node('any')])
            return self.Node(kind)
        b=self.res.bound(p,name)
        if b:return self.Define(b)
        return self.Unknown(p,name)
    def IsTypedDict(self,p,cls,active=()):
        if (p,cls.name) in active:return False
        for base in cls.bases:
            if self.res.bare(base).split('.')[-1]=='TypedDict':return True
            b=self.res.bound(p,self.res.bare(base))
            if b and b[2]=='class' and self.IsTypedDict(b[0],b[3],active+((p,cls.name),)):return True
        return False
    def Record(self,p,cls,active=()):
        by={}
        if (p,cls.name) in active:return by
        for base in cls.bases:
            b=self.res.bound(p,self.res.bare(base))
            if b and b[2]=='class': by.update(self.Record(b[0],b[3],active+((p,cls.name),)))
        td=self.IsTypedDict(p,cls)
        total=not any(x.arg=='total' and isinstance(x.value,ast.Constant) and x.value.value is False for x in cls.keywords)
        for a in cls.body:
            if not isinstance(a,ast.AnnAssign) or not isinstance(a.target,ast.Name):continue
            key=a.target.id
            if key.startswith('_') or key=='model_config':continue
            n=a.annotation;w=key
            for x in list(ast.walk(n))+(list(ast.walk(a.value)) if a.value is not None else []):
                if isinstance(x,ast.keyword) and x.arg=='alias' and isinstance(x.value,ast.Constant) and isinstance(x.value.value,str):w=x.value.value
            defaultKind=None
            defaultValue=None
            if td:
                outer=n
                while isinstance(outer,ast.Subscript) and self.res.bare(outer.value).split('.')[-1]=='Annotated':
                    outer=self.res.args(outer)[0]
                kind=self.res.bare(outer.value).split('.')[-1] if isinstance(outer,ast.Subscript) else ''
                required=kind=='Required' or (total and kind!='NotRequired')
            else:
                default=a.value
                required=default is None
                if isinstance(default,ast.Call) and self.res.bare(default.func).split('.')[-1] in ('Field','FieldInfo'):
                    fieldCall=default
                    factories=[x.value for x in fieldCall.keywords if x.arg=='default_factory']
                    default=next((x.value for x in fieldCall.keywords if x.arg=='default'),None)
                    if fieldCall.args:default=fieldCall.args[0]
                    if factories:
                        defaultKind='factory';defaultValue=ast.unparse(factories[0]);required=False
                    else:
                        required=default is None or (isinstance(default,ast.Constant) and default.value is Ellipsis)
                if not required and defaultKind is None and default is not None:
                    try:
                        defaultKind='literal';defaultValue=ast.literal_eval(default)
                        json.dumps(defaultValue)
                    except (ValueError,TypeError):
                        defaultKind='expression';defaultValue=ast.unparse(default)
            field={'name':w,'schema':self.Annotation(p,n),'required':required}
            if defaultKind is not None:
                field['defaultKind']=defaultKind;field['defaultValue']=defaultValue
            by[w]=field
        return by
    def Define(self,b):
        p,n,k,x=b;key=(p,n)
        if key in self.named:return self.named[key]
        nid=len(self.nodes);self.named[key]=nid;self.nodes.append({'kind':'pending'})
        if k=='class':
            fields=list(self.Record(p,x).values())
            row={'kind':'object','fields':fields}
        elif k=='alias':
            row={'kind':'ref','items':[self.Annotation(p,x)]}
        else: raise ValueError(key)
        self.nodes[nid]=row
        return nid

def Build(root, sdk):
    definitions = {r["blood"]:r["python"] for r in json.loads((sdk / "docs/AdvancedModels.json").read_text())}
    for r in json.loads((sdk / "docs/AdvancedPublicShapes.json").read_text()):
        assert r["blood"] not in definitions
        definitions[r["blood"]] = r["canonical"].removeprefix("openai.")
    graph = Graph(root)
    for name, ref in sorted(definitions.items()):
        module, klass = ref.rsplit(".", 1)
        p = "src/openai/" + module.replace(".", "/") + ".py"
        binding = graph.res.bound(p, klass)
        if not binding:
            raise ValueError(ref)
        graph.exported[name] = graph.Define(binding)
    permitted = {("src/openai/types/skill_create_params.py","FileTypes"),
                 ("src/openai/types/skills/version_create_params.py","FileTypes"),
                 ("src/openai/types/containers/file_create_params.py","FileTypes")}
    assert set(graph.unsupported) <= permitted, graph.unsupported
    assert all(x["kind"] != "pending" for x in graph.nodes)
    report = {"format":1,"pin":Pin,"roots":graph.exported,"nodes":graph.nodes}
    return graph, report

def Sample(nodes, i, active=(), discriminator=None):
    if i in active:
        raise ValueError("recursive required field")
    node = nodes[i]
    active = active + (i,)
    kind = node["kind"]
    if kind in ("any", "null"):
        return None
    if kind == "string":
        return "fixture"
    if kind == "integer":
        return 1
    if kind == "number":
        return 1.25
    if kind == "boolean":
        return True
    if kind == "literal":
        return node["literals"][0]
    if kind == "object":
        result = {}
        for f in node["fields"]:
            if f["required"] or f["name"] == discriminator:
                result[f["name"]] = Sample(nodes, f["schema"], active)
        if discriminator and discriminator not in result:
            raise ValueError("discriminator missing")
        return result
    if kind == "array":
        return []
    if kind == "map":
        return {}
    if kind == "tuple":
        return [Sample(nodes, c, active) for c in node["items"]]
    if kind == "ref":
        return Sample(nodes, node["items"][0], active, discriminator)
    if kind == "union":
        for c in node["items"]:
            try:
                return Sample(nodes, c, active, node.get("discriminator", discriminator))
            except ValueError:
                continue
    raise ValueError("unsupported required annotation")

def Encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"))

def CatalogText(catalog):
    return '{"format":1,"pin":' + Encode(catalog["pin"]) + ',"roots":{\n' + ",\n".join(Encode(k)+":"+str(i) for k,i in catalog["roots"].items()) + '\n},"nodes":[\n' + ",\n".join(Encode(n) for n in catalog["nodes"]) + '\n]}\n'

def Resolve(nodes, i):
    seen=set()
    while nodes[i]["kind"]=="ref":
        if i in seen:
            raise ValueError("recursive alias")
        seen.add(i)
        i=nodes[i]["items"][0]
    return nodes[i]

def Nullability(nodes, i, active=()):
    if i in active:
        return None
    node=nodes[i]; kind=node["kind"]
    if kind in ("null","any"):
        return True
    if kind=="literal":
        return None in node["literals"]
    if kind=="unsupported":
        return None
    if kind in ("union","ref"):
        children=[Nullability(nodes,c,active+(i,)) for c in node["items"]]
        if True in children:
            return True
        return None if None in children else False
    return False

def Fixtures(catalog):
    tests, excluded = [], []
    nodes=catalog["nodes"]
    for name, i in catalog["roots"].items():
        try:
            wire=Sample(nodes,i)
        except ValueError as err:
            excluded.append({"typeName":name,"reason":str(err)})
            continue
        test={"typeName":name,"wire":wire}
        shape=Resolve(nodes,i)
        if shape["kind"]=="object":
            test["record"]=True
            test["mustPresent"]=[f["name"] for f in shape["fields"] if f["required"]]
            nullable,nonnullable=[],[]
            for f in shape["fields"]:
                canNull=Nullability(nodes,f["schema"])
                if canNull is True:nullable.append(f["name"])
                elif canNull is False:nonnullable.append(f["name"])
            test["allowsNull"]=nullable;test["rejectNull"]=nonnullable
        if shape["kind"]=="union":
            alternatives=[]
            for child in shape["items"]:
                try:
                    alternatives.append(Sample(nodes,child,(),shape.get("discriminator")))
                except ValueError:
                    continue
            test["alternatives"]=alternatives
            if shape.get("discriminator"):
                test["discriminator"]=shape["discriminator"]
        tests.append(test)
    return tests,excluded

def TestCatalog(catalog):
    names = [
        "AdvSharedDecisionQuestionInputPart", "AdvSharedDecisionQuestionInputImage",
        "AdvSharedParamsDecisionQuestionInputImage", "AdvSharedDecisionInputJSON",
        "AdvBetaAgentSessionRequiredActionSessionRequiredActionResourceFunctionCall",
        "AdvBetaAgentsVaultsCredential", "AdvAdminOrganizationCostQuantityUnit",
        "AdvBetaAgentsAutomationMetadataParam", "AdvLiveDecisionJSONObject",
        "AdvRealtimeRealtimeToolsConfig", "AdvRealtimeClientSecretCreateParams",
        "AdvRealtimeClientSecretCreateResponse", "AdvSkillCreateParams",
    ]
    nodes = catalog["nodes"]
    selected={}
    def Include(i):
        if i in selected:return
        selected[i]=len(selected)
        for child in nodes[i].get("items", []):Include(child)
        for field in nodes[i].get("fields", []):Include(field["schema"])
    for name in names:Include(catalog["roots"][name])
    sample=[]
    for i in selected:
        node=dict(nodes[i])
        if "items" in node:node["items"]=[selected[j] for j in node["items"]]
        if "fields" in node:node["fields"]=[{**x,"schema":selected[x["schema"]]} for x in node["fields"]]
        sample.append(node)
    return {"format":1,"pin":Pin,"roots":{k:selected[catalog["roots"][k]] for k in names},"nodes":sample}

def TestCatalogText(catalog):
    value=Encode(TestCatalog(catalog))
    # Raw string literal prevents escapes becoming a second JSON encoding.
    assert '"#' not in value
    return 'namespace openai\n\npriv fn AdvancedWireTestRegistry() -> AdvancedWireRegistry fails { AdvancedWireError } {\n    AdvancedWireRegistry.New(r#"'+value+'"#)?\n}\n'

def FixturesText(tests,excluded):
    return '{"valid":[\n' + ",\n".join(Encode(f) for f in tests) + '\n],"excluded":'+Encode(excluded)+'}\n'

def Run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,required=True, help="Verified local archive or clean pinned checkout")
    parser.add_argument("--sdk",type=Path,default=Path(__file__).resolve().parents[2])
    output=parser.add_mutually_exclusive_group(required=True)
    output.add_argument("--check",action="store_true")
    output.add_argument("--output",type=Path,help="New or empty directory only")
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="OpenaiWireSource") as tmp:
        source=VerifySource(args.source.resolve(),Path(tmp)/"source")
        graph,catalog=Build(source,args.sdk.resolve())
        valid,excluded=Fixtures(catalog)
        files={"docs/AdvancedWireSchemas.json":CatalogText(catalog),
              "tools/Advanced/Fixtures/WireSchemaSamples.json":FixturesText(valid,excluded),
               "tests/Advanced/WireValidationFixture.blood":TestCatalogText(catalog)}
        if args.output:
            directory=args.output.resolve()
            if directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
                raise ValueError("Output directory must be new or empty")
            for path,data in files.items():
                target=directory/path;target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text(data,encoding="utf-8",newline="\n")
        else:
            for path,data in files.items():
                actual=(args.sdk/path).read_text(encoding="utf-8")
                if actual!=data:raise ValueError("Wire schema catalog or fixtures differ: "+path)
        print(f"{len(catalog['roots'])} named wire schemas, {len(catalog['nodes'])} nodes, {len(valid)} positive fixtures, {len(excluded)} excluded multipart-only/unsupported fixtures")
        print("Unsupported JSON annotations:", dict(graph.unsupported))

if __name__=="__main__":
    Run()
