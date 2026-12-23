"""Generate strict, source-pinned Common AI wire codecs; never execute upstream."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
from dataclasses import replace
from GenerateTypedResponses import Catalog, Source, Pascal, Type, Op, Args, Write, Pin, Reserved

Reserved.add("region")

ArchiveSha = "8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949"

class CommonCatalog(Catalog):
    def Reference(self,module,name,kind,node,force=False):
        # The response and parameter map aliases in this exact pin have
        # identical structural definitions. Reuse rather than creating
        # nominal duplicate wrappers for aliases.
        if module.startswith("openai.types.shared_params.") and name in ("Metadata","FunctionParameters"):
            shared=self.source.Resolve(module.replace(".shared_params.",".shared."),name)
            if not shared or kind!="alias" or shared[2]!="alias" or ast.dump(node)!=ast.dump(shared[3]):
                raise ValueError("Shared/request map alias drift: "+name)
            return super().Reference(*shared,force=force)
        return super().Reference(module,name,kind,node,force=force)

    def Name(self,module,name,key):
        stem=Pascal(module.split(".")[-1])
        text=name if stem.lower()==name.lower() or name.lower().startswith(stem.lower()) else stem+name
        return self.Unique("CommonTyped"+Pascal(text),key)

    def Union(self,spec,module,nodes):
        # A known model/voice string still deserves a typed arm even when
        # provider-specific strings are also accepted. Decode stricter arms
        # first while retaining the unrestricted extension for unknown values.
        stripped=[self.Strip(node) for node in nodes]
        literals=[node for node in stripped if Op(node)=="Literal" and all(isinstance(ast.literal_eval(x),str) for x in Args(node))]
        openString=any(ast.unparse(node)=="str" for node in stripped)
        super().Union(spec,module,nodes)
        if openString and literals and spec.mode in ("union","transparent"):
            for i,node in enumerate(literals):
                known=self.Annotation(module,node,spec.name+"Known"+str(i+1),spec.key+".known"+str(i+1))
                if spec.mode=="transparent":
                    spec.mode="union"
                    spec.arms=[("Str",spec.inner)]
                    spec.inner=None
                spec.arms.append(("Known"+str(i+1),known))
        if spec.mode=="union" and any(t.blood=="str" for _,t in spec.arms):
            spec.arms.sort(key=lambda arm:arm[1].blood=="str")

    def CopyType(self,t,trail=None):
        if t.blood in ("i64","u64","f64","bool"): return True
        past=self.past.get(t.key)
        if past: return past["mode"]=="literal"
        spec=self.specs.get(t.key)
        if not spec: return False
        trail=set() if trail is None else trail
        if spec.key in trail: return False
        return self.CopyShape(spec,trail|{spec.key})

    def ApproxCopyBytes(self,t):
        if t.blood=="bool": return 1
        if t.blood in ("i64","u64","f64"): return 8
        prior=self.past.get(t.key)
        if prior and prior["mode"]=="literal": return 8
        spec=self.specs.get(t.key)
        if spec and spec.mode=="literal": return 8
        if spec and spec.mode=="record": return sum(self.ApproxCopyBytes(f["type"])+(8 if not f["required"] or f["type"].nullable else 0) for f in spec.fields)
        if spec and spec.mode=="transparent": return self.ApproxCopyBytes(spec.inner)+(8 if spec.inner.nullable else 0)
        return 65

    def CopyShape(self,spec,trail):
        if spec.mode=="literal": return True
        if spec.mode=="record": return bool(spec.fields) and all(self.CopyType(f["type"],trail) for f in spec.fields) and sum(self.ApproxCopyBytes(f["type"])+(8 if not f["required"] or f["type"].nullable else 0) for f in spec.fields)<=64
        if spec.mode=="transparent": return self.CopyType(spec.inner,trail)
        return False

    def CopyRecord(self,spec):
        return self.CopyShape(spec,{spec.key})

    def Record(self,spec):
        lines=super().Record(spec)
        if self.NeedsImpl(spec):
            if self.CopyRecord(spec):
                lines.insert(0,"@derive(Copy)")
                lines=[line.replace("@derive(std.Json)","@derive(std.Json, Copy)") if line=="@derive(std.Json)" else line for line in lines]
            for f in spec.fields:
                if self.CopyType(f["type"]) and not self.Presence(f):
                    lines=[line.replace("x."+f["name"]+".clone()","x."+f["name"]) for line in lines]
            if all(self.Presence(f) for f in spec.fields):
                # Retain v0.13 Common's originally verified two-pass JSON
                # reader for presence-only records. The shared Responses
                # generator independently optimized this case. A scoped
                # compatibility adapter keeps Common regeneration byte-exact,
                # while either normalizer retains the same wire semantics.
                original=[
                    "        let _wire = "+spec.name+"Wire.from_json_at(bytes, mut at, depth)?",
                    "        let scanAt = start",
                    "        let obj = std.json.Value.from_json_at(bytes, mut scanAt, depth)?",
                ]
                optimized=[
                    "        let obj = std.json.Value.from_json_at(bytes, mut at, depth)?",
                    '        if !obj.is_object() { fail std.json.Bad { at: start, expected: "'+spec.name+'", found: .Other } }',
                ]
                positions=[i for i in range(len(lines)-1) if lines[i:i+2]==optimized]
                if positions:
                    if len(positions)!=1: raise ValueError("Ambiguous presence-only reader "+spec.name)
                    i=positions[0]
                    lines[i:i+2]=original
                else:
                    lines=[line.replace("let wire = "+spec.name+"Wire.from_json_at","let _wire = "+spec.name+"Wire.from_json_at") for line in lines]
                    if not any(lines[i:i+3]==original for i in range(len(lines)-2)):
                        raise ValueError("Presence-only reader changed; re-audit "+spec.name)
        return lines

    def Render(self,spec):
        lines=super().Render(spec)
        if spec.mode=="transparent" and self.CopyShape(spec,{spec.key}):
            lines=[line.replace("@derive(std.Json)","@derive(std.Json, Copy)") if line=="@derive(std.Json)" else line for line in lines]
        return lines

    def Tests(self,spec):
        # Keep large literal catalogs below the Blood 0.0.20 resolver
        # depth limit. Every literal still has an exact roundtrip test.
        if spec.mode=="literal" and len(spec.values)>12:
            result=[]
            for i in range(0,len(spec.values),12):
                lines=super().Tests(replace(spec,values=spec.values[i:i+12]))
                result += [line.replace(spec.name+"Codec",spec.name+"Codec"+str(i//12+1)).replace(spec.name+"RejectUnknown",spec.name+"RejectUnknown"+str(i//12+1)) if line.startswith("test ") else line for line in lines]
            return result
        return super().Tests(spec)

    def Tags(self,value):
        # Base generator dispatches on wire 'type'. Chat message unions
        # discriminate on required closed 'role' fields during arm decoding;
        # keep structural matching rather than treating them as 'type'.
        return super().Tags(value)

def Existing(source):
    """Reuse already native-tested exact SDK types instead of duplicating them."""
    result=[]
    known=[("openai.types.shared","ChatModel","ChatModel"),("openai.types","EmbeddingModel","EmbeddingModel"),("openai.types","ModerationModel","ModerationModel"),("openai.types.chat","ChatCompletionRole","ChatRole"),("openai.types.chat","ChatCompletionModality","ChatModality")]
    for module,name,blood in known:
        owner,ident,kind,node=source.Resolve(module,name)
        if kind!="alias" or Op(node)!="Literal": raise ValueError(name)
        literals=[ast.literal_eval(x) for x in Args(node)]
        result.append({"key":owner+"."+ident,"blood":blood,"mode":"literal","sample":literals[0],"literals":literals,"wireTags":[]})
    owner,ident,kind,node=source.Resolve("openai.types","ModelDeleted")
    fields=[source.FieldInfo(m,d,f) for m,d,f in source.Classes(owner,node)]
    if {wire:ast.unparse(ann) for wire,ann,_,req in fields if req}!={"id":"str","object":"str","deleted":"bool"}: raise ValueError("ModelDeleted wire shape drift")
    result.append({"key":owner+"."+ident,"blood":"ModelDeleted","mode":"record","sample":{"id":"fixture","object":"model","deleted":True},"wireTags":[]})
    return result

def Main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--archive',required=True,type=Path)
    cli.add_argument('--roots',required=True,type=Path)
    cli.add_argument('--output',required=True,type=Path)
    args=cli.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest()!=ArchiveSha:
        raise ValueError("Expected the pinned public upstream archive SHA256")
    if args.output.exists() and any(args.output.iterdir()):
        raise ValueError("Use a new or empty output directory")
    roots=json.loads(args.roots.read_text())
    source=Source(args.archive)
    reused=Existing(source)
    catalog=CommonCatalog(source,reused)
    indexed=[]; additional=[]
    for ref in roots:
        m,n=ref.rsplit('.',1)
        d=source.Resolve(m,n)
        if not d:
            raise ValueError(f"Unresolved root {ref}")
        t=catalog.Reference(*d,force=True)
        row={"upstream":ref,"canonical":d[0]+'.'+d[1],"binding":t.blood,"mode":"existing exact wire codec" if t.key in catalog.past else "direct typed codec"}
        if m in ('openai.types','openai.types.chat'):
            indexed.append(row)
        else:
            additional.append(row)
    specs=list(catalog.specs.values())
    for start in range(0,len(specs),24):
        shard=specs[start:start+24]
        label=str(start//24+1)
        models=['namespace openai','']; tests=['namespace openai','']
        for spec in shard:
            models+=catalog.Render(spec)
            tests+=catalog.Tests(spec)
        Write(args.output,Path('src/Models/CommonTypedAI'+label+'.blood'),'\n'.join(models))
        Write(args.output,Path('tests/CommonTypedAI'+label+'Tests.blood'),'\n'.join(tests))
    doc={"upstreamCommit":Pin,"scope":"Strict typed wire codecs for the pinned Common AI schemas. Request presence/nullable validation is field-specific; raw user schema values remain dynamic. Existing simpler endpoint models remain compatible.","publicReferences":indexed,"additionalRequestModels":additional,"models":[catalog.Entry(s) for s in specs],"reusedModels":reused,"fallbacks":catalog.fallbacks}
    Write(args.output,Path('docs/CommonTypedAI.json'),json.dumps(doc,ensure_ascii=False,indent=2))
    print(f'{len(indexed)} indexed roots, {len(additional)} route-specific roots, {len(specs)} declarations, {len(catalog.fallbacks)} explicit fallbacks')

if __name__=='__main__': Main()
