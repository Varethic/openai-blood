#!/usr/bin/env python3
# Generate strict native model definitions from the already verified data contract graph.
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

REFERENCE = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"
FINGERPRINT = "bbacb482237a61a549badbb1ec62d27cc3f7febec6ce29911a101ec6c3fbec62"
PRIMITIVES = {"string":"str","integer":"i64","number":"f64","boolean":"bool","any":"std.json.Value"}
REUSEDRECORDS = {
    "openai.types.BatchRequestCounts":"BatchRequestCounts",
    "openai.types.batch_usage.BatchUsage":"BatchUsage",
    "openai.types.batch_usage.InputTokensDetails":"BatchInputTokensDetails",
    "openai.types.batch_usage.OutputTokensDetails":"BatchOutputTokensDetails",
    "openai.types.evals.EvalAPIError":"EvalAPIError",
    "openai.types.static_file_chunking_strategy.StaticFileChunkingStrategy":"DataStaticChunk",
    "openai.types.vector_store.FileCounts":"VectorStoreFileCounts",
}
REUSEDLITERALS = {
    ("validating","failed","in_progress","finalizing","completed","expired","cancelling","cancelled"):"DataBatchStatus",
    ("batch",):"DataBatchObject",
    ("24h",):"DataBatchWindow",
    ("created_at",):"DataBatchExpiryAnchor",
    ("none","minimal","low","medium","high","xhigh","max"):"ChatReasoningEffort",
    ("default","low","medium","high"):"DataTrainingReasoningEffort",
    ("eq","ne","like","ilike"):"DataGraderComparison",
    ("cosine","fuzzy_match","bleu","gleu","meteor","rouge_1","rouge_2","rouge_3","rouge_4","rouge_5","rouge_l"):"DataGraderSimilarity",
    ("mp3","wav"):"DataGraderAudioFormat",
    ("none","auto","default-2024-11-15"):"DataVectorRanker",
    ("validating_files","queued","running","succeeded","failed","cancelled"):"DataTrainingJobStatus",
    ("in_progress","completed","cancelled","failed"):"DataFileJobStatus",
}
PUBLICNAMES = {
    "EvalCreateResponse":"Eval","EvalRetrieveResponse":"Eval","EvalListResponse":"Eval","EvalUpdateResponse":"Eval",
    "RunCreateResponse":"EvalRun","RunRetrieveResponse":"EvalRun","RunListResponse":"EvalRun","RunCancelResponse":"EvalRun",
    "OutputItemListResponse":"EvalOutputItem","OutputItemRetrieveResponse":"EvalOutputItem",
    "PermissionCreateResponse":"CheckpointPermission","PermissionListResponse":"CheckpointPermission",
    "PermissionRetrieveResponse":"CheckpointPermissions","PermissionDeleteResponse":"DeletedCheckpointPermission",
    "GraderRunResponse":"GraderRunResult","GraderValidateResponse":"GraderValidation",
    "VectorStoreSearchResponse":"VectorStoreSearchHit","FileContentResponse":"VectorStoreFileContent",
}
RESERVED = {"type":"wireType","object":"objectType","async":"isAsync","static":"staticSettings",
            "class":"className","match":"matchValue","default":"defaultValue","from":"fromValue","region":"regionName"}

def Compact(value):
    return json.dumps(value,ensure_ascii=True,separators=(",",":"),sort_keys=True)

def Pascal(value):
    result="".join(p[:1].upper()+p[1:] for p in re.split(r"[^a-zA-Z0-9]+",value) if p)
    if not result or not result[0].isalpha():
        result="N"+result
    return result

def FieldName(value):
    if value in RESERVED:
        return RESERVED[value]
    name=Pascal(value)
    return name[:1].lower()+name[1:]

def ReadWithin(root,path):
    p=(root/path).resolve(strict=True)
    if not p.is_relative_to(root) or not p.is_file() or p.stat().st_size>8*1024*1024:
        raise ValueError(f"Unsafe source path {path}")
    return p.read_text(encoding="utf-8")

def Load(root):
    raw=ReadWithin(root,"src/Models/DataContractCatalog.blood")
    data=json.loads(raw.split('r#"')[1].rsplit('"#',1)[0])
    if data["reference"]!=REFERENCE or data["sourceSha256"]!=FINGERPRINT:
        raise ValueError("Recheck contract pin before regenerating native models")
    return data

class ModelGenerator:
    def __init__(self,data):
        self.data=data
        self.rules=data["rules"]
        self.entries={name:self.Key(i) for name,i in data["entries"].items()}
        self.candidates={}
        self.names={}
        self.owners={}
        self.reused={}
        self.usedReused=set()
        self.defs={}
        self.public=set(data["indexedPublicRefs"])
        for name,key in self.entries.items():
            leaf=name.rsplit(".",1)[-1]
            if name in self.public:
                rank=0
                preferred=PUBLICNAMES.get(leaf,leaf)
            else:
                rank=1
                mod=Pascal(name.split(".")[-2])
                preferred=leaf if leaf.lower().startswith(mod.lower()) else mod+leaf
            self.candidates.setdefault(key,[]).append((rank,len(preferred),preferred,name))
        for ref,name in REUSEDRECORDS.items():
            self.reused[self.entries[ref]]=name
        for values,name in REUSEDLITERALS.items():
            self.reused[("literal",tuple(sorted(values)))]=name
        self.reused[("union",(("literal",("auto",)),("integer",))) ]="DataAutoInt"
        self.reused[("union",(("literal",("auto",)),("number",))) ]="DataAutoFloat"

    @lru_cache(None)
    def Key(self,index):
        rule=self.rules[index]
        kind=rule["kind"]
        if kind=="reference":
            return self.Key(rule["child"])
        if kind=="record":
            return (kind,tuple(sorted((f["name"],f["required"],self.Key(f["rule"])) for f in rule["fields"])))
        if kind=="literal":
            return (kind,tuple(sorted(rule["values"])))
        if kind in {"map","array"}:
            return (kind,self.Key(rule["child"]))
        if kind=="union":
            choices=[]
            for child in rule["choices"]:
                key=self.Key(child)
                for branch in key[1] if key[0]=="union" else [key]:
                    if branch not in choices:
                        choices.append(branch)
            return choices[0] if len(choices)==1 else (kind,tuple(choices))
        return (kind,)

    def Nullable(self,key):
        if key[0] in {"any","null"}:
            return True
        return key[0]=="union" and any(self.Nullable(k) for k in key[1])

    def StripNull(self,key):
        if key[0]!="union":
            return key
        remaining=tuple(branch for branch in key[1] if branch[0]!="null")
        if len(remaining)==1:
            return remaining[0]
        if not remaining:
            return ("null",)
        return ("union",remaining)

    def Name(self,key,hint):
        if key in self.names:
            return self.names[key]
        choice=min(self.candidates.get(key,[(9,len(hint),hint,"")]))
        base="DataExact"+Pascal(choice[2]).removeprefix("DataExact")
        digest=hashlib.sha256(repr(key).encode()).hexdigest()[:10]
        if len(base)>105:
            base=base[:94]+digest
        if base in self.owners and self.owners[base]!=key:
            base=base[:116]+digest
        self.names[key]=base
        self.owners[base]=key
        return base

    def Type(self,key,hint):
        kind=key[0]
        if key in self.reused:
            self.usedReused.add(self.reused[key])
            return self.reused[key]
        if kind in PRIMITIVES:
            return PRIMITIVES[kind]
        if kind=="null":
            return "DataExactNull"
        if kind=="array":
            return f"Vec<{self.Type(key[1],hint+'Item')}>"
        if kind=="map":
            return f"Map<str,{self.Type(key[1],hint+'Value')}>"
        if kind=="union" and any(branch[0]=="null" for branch in key[1]):
            return f"DataRequiredNullable<{self.Type(self.StripNull(key),hint)}>"
        name=self.Name(key,hint)
        if key not in self.defs:
            self.defs[key]=(name,"")
            if kind=="record":
                rendered=self.Record(name,key)
            elif kind=="literal":
                rendered=self.Literal(name,key)
            elif kind=="union":
                rendered=self.Union(name,key)
            else:
                raise ValueError(f"Unsupported canonical node {kind}")
            self.defs[key]=(name,rendered)
        return name

    def IsCopy(self,key):
        if key in self.reused:
            return self.reused[key] in (set(REUSEDRECORDS.values())-{"EvalAPIError"})|set(REUSEDLITERALS.values())|{"DataAutoInt","DataAutoFloat"}
        kind=key[0]
        if kind in {"integer","number","boolean","literal","null"}:
            return True
        if kind=="record":
            return all(self.IsCopy(field[2]) for field in key[1])
        if kind=="union":
            return all(self.IsCopy(arm) for arm in key[1])
        return False

    def Literal(self,name,key):
        entries=[]
        seen=set()
        for value in key[1]:
            arm=Pascal(value)
            if arm in seen:
                arm+=hashlib.sha256(value.encode()).hexdigest()[:6]
            seen.add(arm)
            entries.append(f"    @std.Json(rename:{json.dumps(value)})\n    {arm},")
        return "@derive(std.Json,Copy,std.Eq)\npub enum "+name+" {\n"+"\n".join(entries)+"\n}\n"

    def Record(self,name,key):
        declarations=[]
        writes=[]
        reads=[]
        fields=set()
        for wire,required,rule in key[1]:
            field=FieldName(wire)
            if field in fields:
                field+=hashlib.sha256(wire.encode()).hexdigest()[:6]
            fields.add(field)
            hint=name+" "+Pascal(wire)
            if required:
                typ=self.Type(rule,hint)
                declarations.append(f"    pub {field}: {typ}")
                writes.append(f"        ExactWriteField(mut out,mut at,mut first,{json.dumps(wire)},x.{field})")
                reads.append(f"            {field}:ExactReadRequired<{typ}>(obj,{json.dumps(wire)})?,")
            elif self.Nullable(rule):
                typ=self.Type(self.StripNull(rule),hint)
                declarations.append(f"    pub {field}: DataOptionalField<{typ}> = .Missing")
                writes.append(f"        ExactWriteNullable(mut out,mut at,mut first,{json.dumps(wire)},x.{field})")
                reads.append(f"            {field}:ReadDataField<{typ}>(obj,{json.dumps(wire)})?,")
            else:
                typ=self.Type(rule,hint)
                declarations.append(f"    pub {field}: Option<{typ}> = .None")
                writes.append(f"        ExactWriteOptional(mut out,mut at,mut first,{json.dumps(wire)},x.{field})")
                reads.append(f"            {field}:ExactReadOptional<{typ}>(obj,{json.dumps(wire)})?,")
        derive="@derive(Copy)\n" if self.IsCopy(key) else ""
        return (derive+f"pub struct {name} {{\n"+"\n".join(declarations)+"\n}\n"
                f"impl std.Json for {name} {{\n"
                "    fn to_json(x:Self,mut out:[u8],mut at:u64) {\n"
                '        std.json.put(mut out,mut at,"{")\n        let first:bool = true\n'
                +"\n".join(writes)+'\n        std.json.put(mut out,mut at,"}")\n    }\n'
                f"    fn from_json(bytes:[u8],mut at:u64) -> Self fails {{std.json.Bad}} {{ {name}.from_json_at(bytes,mut at,0)? }}\n"
                "    fn from_json_at(bytes:[u8],mut at:u64,depth:u64) -> Self fails {std.json.Bad} {\n"
                "        let obj = ExactReadObject(bytes,mut at,depth)?\n"
                f"        {name} {{\n"+"\n".join(reads)+"\n        }\n    }\n"
                '    fn absent() -> Self fails {std.json.Bad} { fail std.json.Bad {at:0,expected:"required object",found:.Missing} }\n}\n')

    def Union(self,name,key):
        arms=[]
        encodes=[]
        decodes=[]
        seen=set()
        for n,branch in enumerate(key[1]):
            typ=self.Type(branch,name+" Alternative"+str(n+1))
            if branch[0] in PRIMITIVES:
                arm={"string":"Text","integer":"Integer","number":"Number","boolean":"Boolean","any":"Json"}[branch[0]]
            elif branch[0]=="array":
                arm="Items"
            elif branch[0]=="map":
                arm="Map"
            elif branch[0]=="literal" and len(branch[1])==1:
                arm=Pascal(branch[1][0])
            else:
                arm=Pascal(typ.removeprefix("DataExact"))
            if len(arm)>105:
                arm=arm[:94]+hashlib.sha256(arm.encode()).hexdigest()[:10]
            if arm in seen:
                arm+=str(n+1)
            seen.add(arm)
            arms.append(f"    {arm}({typ}),")
            encodes.append(f"            .{arm}(v) => v.to_json(mut out,mut at),")
            decodes.append(f"        if (try std.json.decode<{typ}>(raw)) is .Ok(v) {{ return .{arm}(move v) }}")
        derive="@derive(Copy)\n" if self.IsCopy(key) else ""
        return (derive+f"pub enum {name} {{\n"+"\n".join(arms)+"\n}\n"
                f"impl std.Json for {name} {{\n"
                "    fn to_json(x:Self,mut out:[u8],mut at:u64) {\n        match x {\n"
                +"\n".join(encodes)+"\n        }\n    }\n"
                f"    fn from_json(bytes:[u8],mut at:u64) -> Self fails {{std.json.Bad}} {{ {name}.from_json_at(bytes,mut at,0)? }}\n"
                "    fn from_json_at(bytes:[u8],mut at:u64,depth:u64) -> Self fails {std.json.Bad} {\n"
                "        let begin = at\n        let value = std.json.Value.from_json_at(bytes,mut at,depth)?\n"
                "        let raw = std.json.encode(value)\n"
                +"\n".join(decodes)+'\n        fail std.json.Bad {at:begin,expected:"one pinned union alternative",found:.Other}\n    }\n'
                '    fn absent() -> Self fails {std.json.Bad} { fail std.json.Bad {at:0,expected:"required union value",found:.Missing} }\n}\n')

    def Sample(self,key,fields="required"):
        kind=key[0]
        if kind=="record":
            out={}
            for name,required,child in key[1]:
                if required:
                    out[name]=self.Sample(child)
                elif fields!="required":
                    out[name]=None if fields=="nulls" and self.Nullable(child) else self.Sample(child)
            return out
        if kind=="array":
            return [self.Sample(key[1])]
        if kind=="map":
            return {"fixture-key":self.Sample(key[1])}
        if kind=="union":
            nonnull=[arm for arm in key[1] if arm[0]!="null"]
            return self.Sample(nonnull[0] if nonnull else ("null",))
        if kind=="literal":
            return key[1][0]
        return {"string":"fixture","integer":1,"number":0.5,"boolean":True,
                "null":None,"any":{}}[kind]

    def Build(self):
        mapped={}
        for name,key in sorted(self.entries.items(),key=lambda pair:(pair[0] not in self.public,pair[0])):
            mapped[name]=self.Type(key,Pascal(name.rsplit(".",1)[-1]))
        routes={}
        for route in self.data["routes"]:
            key=self.Key(route["responseRule"])
            routes[route["name"]]=self.Type(key,Pascal(route["name"]+"Page"))
        return mapped,routes

    def RenderModels(self):
        rows=sorted(self.defs.values())
        if any(not source for _,source in rows):
            raise ValueError("Unfinished native model")
        return ["namespace openai\n\n// Generated distinct native data wire declarations.\n\n"
                +"\n".join(source for _,source in rows[start:start+30])
                for start in range(0,len(rows),30)]

    def Qualify(self,typ):
        names=set(self.reused.values())|set(self.names.values())|{"DataRequiredNullable","DataExactNull"}
        return re.sub(r"\b[A-Za-z][A-Za-z0-9]*\b",lambda m:"openai."+m[0] if m[0] in names else m[0],typ)

    def RenderTests(self,mapping,routes):
        rows=[]
        modelKeys={typ:key for key,(typ,_) in self.defs.items()}
        for name,key in self.entries.items():
            modelKeys.setdefault(mapping[name],key)
        for route in self.data["routes"]:
            modelKeys.setdefault(routes[route["name"]],self.Key(route["responseRule"]))
        count=0
        testBindings=[]
        for typ,key in sorted(modelKeys.items()):
            kind=key[0]
            sample=self.Sample(key)
            cases=[sample]
            if kind=="union":
                for arm in key[1]:
                    case=self.Sample(arm)
                    if case not in cases:
                        cases.append(case)
            if kind=="literal":
                cases=list(key[1])
            if kind=="record":
                for full in [self.Sample(key,"nulls"),self.Sample(key,"values")]:
                    if full not in cases:
                        cases.append(full)
            invalid=[]
            if kind=="record":
                required=[name for name,req,_ in key[1] if req]
                optionalNonNull=[name for name,req,arm in key[1] if not req and not self.Nullable(arm)]
                if required:
                    invalid.append({k:v for k,v in sample.items() if k!=required[0]})
                if optionalNonNull:
                    invalid.append(sample|{optionalNonNull[0]:None})
            qualified=self.Qualify(typ)
            lines=[f'test "ExactModel{count+1}" {{']
            for value in cases:
                raw=Compact(value)
                lines.append(f'    CheckExact<{qualified}>(r#"{raw}"#)?')
            for value in invalid:
                lines.append(f'    assert (try std.json.decode<{qualified}>(r#"{Compact(value)}"#)) is .Err(_)')
            lines.append("}\n")
            rows.append("\n".join(lines))
            testBindings.append({"test":"exactmodels.ExactModel"+str(count+1),"nativeType":typ,"positiveCases":len(cases),"negativeCases":len(invalid)})
            count+=1
        return ["namespace exactmodels\n\n"+"\n".join(rows[start:start+35])
                for start in range(0,len(rows),35)],count,testBindings

def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blood-sdk",type=Path,required=True)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    try:
        root=args.blood_sdk.resolve(strict=True)
        gen=ModelGenerator(Load(root))
        mapping,routes=gen.Build()
        files={}
        for n,source in enumerate(gen.RenderModels(),1):
            files[f"src/Models/DataExact/Shapes{n}.blood"]=source
        chunks,testCount,testBindings=gen.RenderTests(mapping,routes)
        for n,source in enumerate(chunks,1):
            files[f"tests/DataExactShapes{n}Tests.blood"]=source
        report={"reference":REFERENCE,"sourceSha256":FINGERPRINT,
                "bindings":mapping,"routeResponses":routes,
                "publicReferences":{name:mapping[name] for name in sorted(gen.public)},
                "nativeDeclarations":len(gen.defs),"nativeTests":testCount,"codecTests":testBindings,
                "positiveCodecCases":sum(row["positiveCases"] for row in testBindings),
                "negativeCodecCases":sum(row["negativeCases"] for row in testBindings),
                "reused":sorted(gen.usedReused),
                "kindCounts":{kind:sum(k[0]==kind for k in gen.defs) for kind in ("record","union","literal")}}
        files["docs/DataExactBindings.json"]=json.dumps(report,indent=2,sort_keys=True)+"\n"
        print(Compact({key:report[key] for key in ("nativeDeclarations","nativeTests","kindCounts","positiveCodecCases","negativeCodecCases")}))
        for relative,source in files.items():
            path=root/relative
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                raise ValueError(f"Unsafe generated target {relative}")
            if args.check:
                if path.read_bytes()!=source.encode():
                    return 1
            else:
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(source.encode())
        return 0
    except (ValueError,OSError,KeyError) as err:
        print(f"Cannot generate exact data models: {err}",file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(Main())
