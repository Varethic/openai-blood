#!/usr/bin/env python3
"""Generate opt-in pinned media request validators from the official TypedDict sources."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

PIN="3e432ed070623e8b2ea7e131d06b297ca0d36b73"
Roots=[
    ("FileCreate","file_create_params","FileCreateParams"),
    ("FileList","file_list_params","FileListParams"),
    ("UploadCreate","upload_create_params","UploadCreateParams"),
    ("UploadComplete","upload_complete_params","UploadCompleteParams"),
    ("UploadPartCreate","uploads/part_create_params","PartCreateParams"),
    ("ContentProvenanceCheck","content_provenance_check_create_params","ContentProvenanceCheckCreateParams"),
    ("ImageGenerate","image_generate_params","ImageGenerateParams"),
    ("ImageEdit","image_edit_params","ImageEditParams"),
    ("ImageVariation","image_create_variation_params","ImageCreateVariationParams"),
    ("AudioTranscription","audio/transcription_create_params","TranscriptionCreateParams"),
    ("AudioTranslation","audio/translation_create_params","TranslationCreateParams"),
    ("AudioSpeech","audio/speech_create_params","SpeechCreateParams"),
    ("VoiceCreate","audio/voice_create_params","VoiceCreateParams"),
    ("VoiceConsentCreate","audio/voice_consent_create_params","VoiceConsentCreateParams"),
    ("VoiceConsentList","audio/voice_consent_list_params","VoiceConsentListParams"),
    ("VoiceConsentUpdate","audio/voice_consent_update_params","VoiceConsentUpdateParams"),
    ("VideoCreate","video_create_params","VideoCreateParams"),
    ("VideoEdit","video_edit_params","VideoEditParams"),
    ("VideoExtend","video_extend_params","VideoExtendParams"),
    ("VideoRemix","video_remix_params","VideoRemixParams"),
    ("VideoList","video_list_params","VideoListParams"),
    ("VideoDownloadContent","video_download_content_params","VideoDownloadContentParams"),
    ("VideoCharacterCreate","video_create_character_params","VideoCreateCharacterParams"),
]

Imports={
    "FilePurpose":"file_purpose",
    "ImageModel":"image_model",
    "AudioModel":"audio_model",
    "AudioResponseFormat":"audio_response_format",
    "SpeechModel":"audio/speech_model",
    "TranscriptionInclude":"audio/transcription_include",
    "VideoModelParam":"video_model_param",
    "VideoSeconds":"video_seconds",
    "VideoSize":"video_size",
    "ImageInputReferenceParam":"image_input_reference_param",
}

def LoadAudit():
    spec=importlib.util.spec_from_file_location("mediaShapeAudit",Path(__file__).with_name("AuditMediaShapes.py"))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def BloodString(value):
    return json.dumps(value,ensure_ascii=False)

class Generator:
    def __init__(self,upstream):
        self.types=upstream/"src/openai/types"
        self.audit=LoadAudit()
        self.trees={}
        self.hashes={}
        self.depthLimit=30

    def Tree(self,module):
        if module not in self.trees:
            source=self.types/(module+".py")
            data=source.read_bytes()
            self.trees[module]=ast.parse(data.decode("utf-8"))
            self.hashes[module]=hashlib.sha256(data).hexdigest()
        return self.trees[module]

    def Symbol(self,module,name):
        for node in self.Tree(module).body:
            if isinstance(node,ast.ClassDef) and node.name==name:
                return module,node
            if isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name) and node.target.id==name:
                return module,node.value
            if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
                return module,node.value
        if name in Imports and module!=Imports[name]:
            return self.Symbol(Imports[name],name)
        raise ValueError(f"unmapped canonical request type: {module}:{name}")

    def Choice(self,choices):
        # Flattened equivalent alternatives are harmless (for example open str plus known model literals).
        unique=list(dict.fromkeys(choices))
        if len(unique)==1:
            return unique[0]
        return ".Alternative {choices:["+", ".join(unique)+"]}"

    def Node(self,module,node,depth=0):
        if depth>=self.depthLimit:
            raise ValueError("recursive request type")
        if isinstance(node,ast.ClassDef):
            members=[]
            for name,(annotation,required,_) in self.audit.SourceFields(self.Tree(module),node).items():
                rule=self.Node(module,annotation,depth+1)
                members.append("MediaSchemaMember {name:"+BloodString(name)+",required:"+str(required).lower()+",rule:"+rule+"}")
            return ".Object {fields:["+", ".join(members)+"]}"
        if isinstance(node,ast.Name):
            primitive={"str":".Text","int":".Integer","float":".Number","bool":".Boolean","None":".Null","FileTypes":".Attachment"}
            if node.id in primitive:
                return primitive[node.id]
            source,symbol=self.Symbol(module,node.id)
            return self.Node(source,symbol,depth+1)
        if isinstance(node,ast.Constant) and node.value is None:
            return ".Null"
        if isinstance(node,ast.BinOp) and isinstance(node.op,ast.BitOr):
            return self.Choice([self.Node(module,node.left,depth+1),self.Node(module,node.right,depth+1)])
        if isinstance(node,ast.Subscript):
            name=self.audit.ExprName(node.value)
            values=self.audit.Args(node)
            if name in ("Required","NotRequired","Annotated"):
                return self.Node(module,values[0],depth+1)
            if name=="Optional":
                return self.Choice([self.Node(module,values[0],depth+1),".Null"])
            if name=="Union":
                return self.Choice([self.Node(module,v,depth+1) for v in values])
            if name=="Literal":
                encoded=[]
                for value in values:
                    if not isinstance(value,ast.Constant):
                        raise ValueError(f"nonconstant literal {ast.unparse(value)}")
                    encoded.append(BloodString(json.dumps(value.value,ensure_ascii=False,separators=(",",":"))))
                return ".Literal {encoded:["+", ".join(encoded)+"]}"
            if name in ("List","Sequence","SequenceNotStr","Iterable"):
                return ".Array {item:["+self.Node(module,values[0],depth+1)+"]}"
        raise ValueError(f"unsupported canonical request annotation {module}:{ast.unparse(node)}")

    def Source(self):
        funcs=[]
        for kind,module,name in Roots:
            path,node=self.Symbol(module,name)
            rule=self.Node(path,node)
            funcs.append("priv fn MediaSchema"+kind+"() -> MediaSchemaRule {\n    "+rule+"\n}")
        sourceHash=hashlib.sha256(json.dumps(self.hashes,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        enum="@derive(std.Eq,Copy)\npub enum PinnedMediaRequestKind {\n    "+",\n    ".join(x[0] for x in Roots)+",\n}"
        dispatch="priv fn PinnedMediaRequestSchema(kind:PinnedMediaRequestKind) -> MediaSchemaRule {\n    match kind {\n"+''.join("        ."+kind+" => MediaSchema"+kind+"(),\n" for kind,_,_ in Roots)+"    }\n}"
        return "namespace openai\n\n// Generated from openai-python "+PIN+" by tools/GenerateMediaRequestSchemas.py.\n// Canonical request-source fingerprint: "+sourceHash+"\n"+enum+"\n\n"+"\n\n".join(funcs)+"\n\n"+dispatch+"\n"

def VerifyPinnedSources(manifest,sourceHashes):
    if manifest.get("pinnedOpenaiPython")!=PIN:
        raise ValueError("media shape audit pin differs from request generator pin")
    expected=manifest["sourceHashes"]
    for module,digest in sourceHashes.items():
        path="src/openai/types/"+module+".py"
        if expected.get(path)!=digest:
            raise ValueError(f"canonical request source hash differs from reviewed media audit: {path}")

def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream",type=Path,required=True)
    parser.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    generator=Generator(args.upstream)
    source=generator.Source()
    VerifyPinnedSources(json.loads((args.repo/"docs/MediaTypeBindings.json").read_text(encoding="utf-8")),generator.hashes)
    target=args.repo/"src/Models/MediaRequestSchemas.blood"
    if args.write:
        target.write_text(source,encoding="utf-8")
    elif not target.is_file() or target.read_text(encoding="utf-8")!=source:
        raise SystemExit("Pinned media request schema output differs; inspect upstream changes first")
    print(f"{len(Roots)} request roots, {len(generator.hashes)} canonical source files")

if __name__=="__main__":
    Main()
