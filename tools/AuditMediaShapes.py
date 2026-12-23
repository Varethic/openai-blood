#!/usr/bin/env python3
"""Re-audit the pinned media wire declarations using only Python stdlib AST and SDK source."""
import argparse
import ast
import hashlib
import json
import re
from pathlib import Path

PIN = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"
# public reference, source relative to openai/types, canonical symbol, normal binding, exact/strict binding
PUBLIC = [
    ("AudioModel", "audio_model", "AudioModel", "KnownAudioModel", ""),
    ("AudioResponseFormat", "audio_response_format", "AudioResponseFormat", "KnownAudioResponseFormat", ""),
    ("ContentProvenanceCheck", "content_provenance_check", "ContentProvenanceCheck", "ContentProvenanceCheck", "ExactMediaProvenanceCheck"),
    ("FileContent", "file_content", "FileContent", "RetrieveFileContent (str); FileContent (binary)", ""),
    ("FileDeleted", "file_deleted", "FileDeleted", "FileDeleted", "ExactMediaFileDeleted"),
    ("FileObject", "file_object", "FileObject", "FileObject", "ExactMediaFileObject"),
    ("FilePurpose", "file_purpose", "FilePurpose", "KnownFilePurpose", ""),
    ("Image", "image", "Image", "MediaImage", ""),
    ("ImageEditCompletedEvent", "image_edit_completed_event", "ImageEditCompletedEvent", "MediaEditedImageEvent.Completed", "ExactMediaEditedImageEvent.Completed"),
    ("ImageEditPartialImageEvent", "image_edit_partial_image_event", "ImageEditPartialImageEvent", "MediaEditedImageEvent.Partial", "ExactMediaEditedImageEvent.Partial"),
    ("ImageEditStreamEvent", "image_edit_stream_event", "ImageEditStreamEvent", "MediaEditedImageEvent", "ExactMediaEditedImageEvent"),
    ("ImageGenCompletedEvent", "image_gen_completed_event", "ImageGenCompletedEvent", "MediaGeneratedImageEvent.Completed", "ExactMediaGeneratedImageEvent.Completed"),
    ("ImageGenPartialImageEvent", "image_gen_partial_image_event", "ImageGenPartialImageEvent", "MediaGeneratedImageEvent.Partial", "ExactMediaGeneratedImageEvent.Partial"),
    ("ImageGenStreamEvent", "image_gen_stream_event", "ImageGenStreamEvent", "MediaGeneratedImageEvent", "ExactMediaGeneratedImageEvent"),
    ("ImageInputReferenceParam", "image_input_reference_param", "ImageInputReferenceParam", "ImageInputReferenceParam", ""),
    ("ImageModel", "image_model", "ImageModel", "KnownImageModel", ""),
    ("ImagesResponse", "images_response", "ImagesResponse", "ImagesResponse", "ExactMediaImagesResponse"),
    ("Upload", "upload", "Upload", "Upload", "ExactMediaUpload"),
    ("Video", "video", "Video", "VideoObject", "ExactMediaVideo"),
    ("VideoCreateCharacterResponse", "video_create_character_response", "VideoCreateCharacterResponse", "VideoCharacter", ""),
    ("VideoCreateError", "video_create_error", "VideoCreateError", "MediaVideoError", "ExactMediaVideoError"),
    ("VideoDeleteResponse", "video_delete_response", "VideoDeleteResponse", "VideoDeleted", "ExactMediaVideoDeleted"),
    ("VideoGetCharacterResponse", "video_get_character_response", "VideoGetCharacterResponse", "VideoCharacter", ""),
    ("VideoModel", "video_model", "VideoModel", "KnownVideoModel + str", ""),
    ("VideoSeconds", "video_seconds", "VideoSeconds", "KnownVideoSeconds", ""),
    ("VideoSize", "video_size", "VideoSize", "KnownVideoSize", ""),
    ("audio.SpeechModel", "audio/speech_model", "SpeechModel", "KnownSpeechModel", ""),
    ("audio.Transcription", "audio/transcription", "Transcription", "AudioTranscription", "ExactMediaAudioTranscription"),
    ("audio.TranscriptionCreateResponse", "audio/transcription_create_response", "TranscriptionCreateResponse", "TranscriptionResult", "ExactMediaTranscriptionResult"),
    ("audio.TranscriptionDiarized", "audio/transcription_diarized", "TranscriptionDiarized", "AudioTranscriptionDiarized", "ExactMediaAudioTranscriptionDiarized"),
    ("audio.TranscriptionDiarizedSegment", "audio/transcription_diarized_segment", "TranscriptionDiarizedSegment", "AudioDiarizedSegment", "ExactMediaAudioDiarizedSegment"),
    ("audio.TranscriptionInclude", "audio/transcription_include", "TranscriptionInclude", "KnownTranscriptionInclude", ""),
    ("audio.TranscriptionLanguage", "audio/transcription_language", "TranscriptionLanguage", "MediaAudioLanguage", ""),
    ("audio.TranscriptionSegment", "audio/transcription_segment", "TranscriptionSegment", "AudioSegment", ""),
    ("audio.TranscriptionStreamEvent", "audio/transcription_stream_event", "TranscriptionStreamEvent", "MediaTranscriptionEvent", "ExactMediaTranscriptionEvent"),
    ("audio.TranscriptionTextDeltaEvent", "audio/transcription_text_delta_event", "TranscriptionTextDeltaEvent", "MediaTranscriptionEvent.Delta", "ExactMediaTranscriptionEvent.Delta"),
    ("audio.TranscriptionTextDoneEvent", "audio/transcription_text_done_event", "TranscriptionTextDoneEvent", "MediaTranscriptionEvent.Done", "ExactMediaTranscriptionEvent.Done"),
    ("audio.TranscriptionTextSegmentEvent", "audio/transcription_text_segment_event", "TranscriptionTextSegmentEvent", "MediaTranscriptionEvent.Segment", "ExactMediaTranscriptionEvent.Segment"),
    ("audio.TranscriptionVerbose", "audio/transcription_verbose", "TranscriptionVerbose", "AudioTranscriptionVerbose", "ExactMediaAudioTranscriptionVerbose"),
    ("audio.TranscriptionWord", "audio/transcription_word", "TranscriptionWord", "AudioWord", ""),
    ("audio.Translation", "audio/translation", "Translation", "AudioTranslation", ""),
    ("audio.TranslationCreateResponse", "audio/translation_create_response", "TranslationCreateResponse", "TranslationResult", ""),
    ("audio.TranslationVerbose", "audio/translation_verbose", "TranslationVerbose", "AudioTranslationVerbose", ""),
    ("audio.Voice", "audio/voice", "Voice", "MediaVoice", "ExactMediaVoice"),
    ("audio.VoiceConsent", "audio/voice_consent", "VoiceConsent", "MediaVoiceConsent", "ExactMediaVoiceConsent"),
    ("audio.VoiceConsentDeleted", "audio/voice_consent_deleted", "VoiceConsentDeleted", "MediaDeleted", "ExactMediaVoiceConsentDeleted"),
    ("audio.VoiceDeleted", "audio/voice_deleted", "VoiceDeleted", "MediaDeleted", "ExactMediaVoiceDeleted"),
    ("uploads.UploadPart", "uploads/upload_part", "UploadPart", "UploadPart", "ExactMediaUploadPart"),
]

# Independently inventoried nested source classes; multiple canonical shapes may share a Blood representation.
NESTED = [
    ("content_provenance_check", "ResultC2PA", "ExactMediaProvenanceDetection.C2pa"),
    ("content_provenance_check", "ResultSynthID", "ExactMediaProvenanceDetection.SynthId"),
    ("images_response", "SvgUsage", "ImageSvgUsage"),
    ("images_response", "UsageInputTokensDetails", "ImageTokenDetails"),
    ("images_response", "UsageOutputTokensDetails", "ImageTokenDetails"),
    ("images_response", "Usage", "ImageTokenUsage"),
    ("image_gen_completed_event", "UsageInputTokensDetails", "ImageTokenDetails"),
    ("image_gen_completed_event", "Usage", "ExactMediaImageEventUsage"),
    ("image_edit_completed_event", "UsageInputTokensDetails", "ImageTokenDetails"),
    ("image_edit_completed_event", "Usage", "ExactMediaImageEventUsage"),
    ("audio/transcription", "Logprob", "MediaAudioLogprob"),
    ("audio/transcription", "UsageTokensInputTokenDetails", "AudioTokenDetails"),
    ("audio/transcription", "UsageTokens", "MediaAudioUsage.Tokens"),
    ("audio/transcription", "UsageDuration", "MediaAudioUsage.Duration"),
    ("audio/transcription_diarized", "UsageTokensInputTokenDetails", "AudioTokenDetails"),
    ("audio/transcription_diarized", "UsageTokens", "MediaAudioUsage.Tokens"),
    ("audio/transcription_diarized", "UsageDuration", "MediaAudioUsage.Duration"),
    ("audio/transcription_text_done_event", "Logprob", "MediaAudioStreamLogprob"),
    ("audio/transcription_text_done_event", "UsageInputTokenDetails", "AudioTokenDetails"),
    ("audio/transcription_text_done_event", "Usage", "ExactMediaAudioTokenUsage"),
    ("audio/transcription_text_delta_event", "Logprob", "MediaAudioStreamLogprob"),
    ("audio/transcription_verbose", "Usage", "ExactMediaAudioDurationUsage"),
    ("video_create_error", "MisalignmentSteer", "VideoMisalignmentSteer"),
    ("video_create_error", "Misalignment", "VideoMisalignment"),
]


TaggedUnions = [
    ("content_provenance_check", "Result", "ExactMediaProvenanceDetection", [("content_provenance_check","ResultC2PA"),("content_provenance_check","ResultSynthID")]),
    ("image_gen_stream_event", "ImageGenStreamEvent", "ExactMediaGeneratedImageEvent", [("image_gen_partial_image_event","ImageGenPartialImageEvent"),("image_gen_completed_event","ImageGenCompletedEvent")]),
    ("image_edit_stream_event", "ImageEditStreamEvent", "ExactMediaEditedImageEvent", [("image_edit_partial_image_event","ImageEditPartialImageEvent"),("image_edit_completed_event","ImageEditCompletedEvent")]),
    ("audio/transcription_stream_event", "TranscriptionStreamEvent", "ExactMediaTranscriptionEvent", [("audio/transcription_text_segment_event","TranscriptionTextSegmentEvent"),("audio/transcription_text_delta_event","TranscriptionTextDeltaEvent"),("audio/transcription_text_done_event","TranscriptionTextDoneEvent")]),
    ("audio/transcription", "Usage", "MediaAudioUsage", [("audio/transcription","UsageTokens"),("audio/transcription","UsageDuration")]),
    ("audio/transcription_diarized", "Usage", "MediaAudioUsage", [("audio/transcription_diarized","UsageTokens"),("audio/transcription_diarized","UsageDuration")]),
]

# Request DTOs mapped before transport. Attachments are explicit function arguments/variant fields.
# A pair with a suffix class inherits its base fields in the pinned TypedDict definition.
REQUEST = [
    ("file_list_params", "FileListParams", "FileListOptions", {}, ""),
    ("file_create_params", "ExpiresAfter", "UploadExpiry", {}, ""),
    ("upload_create_params", "UploadCreateParams", "UploadCreateRequest", {}, ""),
    ("upload_create_params", "ExpiresAfter", "UploadExpiry", {}, ""),
    ("upload_complete_params", "UploadCompleteParams", "UploadCompleteRequest", {}, ""),
    ("image_generate_params", "ImageGenerateParamsNonStreaming", "ImageGenerationRequest", {}, ""),
    ("image_generate_params", "ImageGenerateParamsStreaming", "ImageGenerationRequest", {}, "stream=True branch selected by helper; common struct stream is optional"),
    ("image_generate_params", "Svg", "ImageSvgOptions", {}, ""),
    ("image_generate_params", "SvgReasoning", "ImageSvgReasoning", {}, ""),
    ("image_edit_params", "ImageEditParamsNonStreaming", "ImageEditRequest", {"image":"ImageEditFiles.images/ImageEditSequence", "markup":"ImageEditFiles.markup","mask":"ImageEditFiles.mask"}, ""),
    ("image_edit_params", "ImageEditParamsStreaming", "ImageEditRequest", {"image":"ImageEditFiles.images/ImageEditSequence","markup":"ImageEditFiles.markup","mask":"ImageEditFiles.mask"}, "stream=True branch selected by helper; common struct stream is optional"),
    ("image_edit_params", "Image", "ImageReference", {}, ""),
    ("image_edit_params", "Svg", "ImageEditSvg", {}, ""),
    ("image_edit_params", "SvgReasoning", "ImageSvgReasoning", {}, ""),
    ("image_create_variation_params", "ImageCreateVariationParams", "ImageVariationOptions", {"image":"PrepareCreateImageVariation(file, options)"}, ""),
    ("audio/transcription_create_params", "TranscriptionCreateParamsNonStreaming", "TranscriptionRequest", {"file":"PrepareCreateTranscription(file,request)"}, ""),
    ("audio/transcription_create_params", "TranscriptionCreateParamsStreaming", "TranscriptionRequest", {"file":"PrepareCreateTranscription(file,request)"}, "stream=True branch selected by helper; common struct stream is optional"),
    ("audio/transcription_create_params", "ChunkingStrategyVadConfig", "AudioVadOptions", {}, ""),
    ("audio/translation_create_params", "TranslationCreateParams", "TranslationRequest", {"file":"PrepareCreateTranslation(file,request)"}, ""),
    ("audio/speech_create_params", "SpeechCreateParams", "SpeechRequest", {}, ""),
    ("audio/voice_consent_update_params", "VoiceConsentUpdateParams", "VoiceConsentUpdateRequest", {}, ""),
    ("video_create_params", "VideoCreateParams", "VideoCreateOptions", {"input_reference":"VideoInputReference/ImageInputReferenceParam"}, ""),
    ("video_remix_params", "VideoRemixParams", "VideoRemixRequest", {}, ""),
]

ArgumentOnly = [
    ("file_create_params", "FileCreateParams", {"file":"MediaFile", "purpose":"str/KnownFilePurpose.Wire()", "expires_after":"UploadExpiry"}, "PrepareCreateFile"),
    ("uploads/part_create_params", "PartCreateParams", {"data":"MediaFile"}, "PrepareCreateUploadPart"),
    ("content_provenance_check_create_params", "ContentProvenanceCheckCreateParams", {"file":"MediaFile"}, "PrepareCreateContentProvenanceCheck"),
    ("audio/voice_consent_create_params", "VoiceConsentCreateParams", {"language":"str","name":"str","recording":"MediaFile"}, "PrepareCreateVoiceConsent"),
    ("audio/voice_consent_list_params", "VoiceConsentListParams", {"after":"Option<str>","limit":"Option<u64>"}, "PrepareListVoiceConsents"),
    ("audio/voice_create_params", "CreateVoiceRequestAudioSample", {"audio_sample":"MediaVoiceSource.AudioSample.sample","consent":"MediaVoiceSource.AudioSample.consent","name":"name argument","type":"audio_sample"}, "PrepareCreateVoice"),
    ("audio/voice_create_params", "CreateVoiceRequestPrompt", {"name":"name argument","prompt":"MediaVoiceSource.Prompt.prompt","type":"prompt","model":"MediaVoiceSource.Prompt.model","script_hint":"MediaVoiceSource.Prompt.scriptHint"}, "PrepareCreateVoice"),
    ("audio/speech_create_params", "VoiceID", {"id":"SpeechVoiceChoice.Custom.id"}, "EncodeSpeechVoiceChoice"),
    ("video_list_params", "VideoListParams", {"after":"Option<str>","limit":"Option<u64>","order":"Option<str>"}, "PrepareListVideos"),
    ("video_download_content_params", "VideoDownloadContentParams", {"variant":"Option<str>"}, "PrepareDownloadVideoContent"),
    ("video_create_character_params", "VideoCreateCharacterParams", {"name":"str","video":"MediaFile"}, "PrepareCreateVideoCharacter"),
    ("video_edit_params", "VideoEditParams", {"prompt":"str","video":"VideoSource"}, "PrepareEditVideo"),
    ("video_edit_params", "VideoVideoReferenceInputParam", {"id":"VideoSource.Id.id"}, "PrepareEditVideo"),
    ("video_extend_params", "VideoExtendParams", {"prompt":"str","seconds":"str/KnownVideoSeconds.Wire()","video":"VideoSource"}, "PrepareExtendVideo"),
    ("video_extend_params", "VideoVideoReferenceInputParam", {"id":"VideoSource.Id.id"}, "PrepareExtendVideo"),
]

BloodSources = (
    "src/Models/FileTypes.blood", "src/Models/ImageTypes.blood", "src/Models/AudioTypes.blood",
    "src/Models/VideoTypes.blood", "src/Models/MediaVariants.blood", "src/Models/MediaLiterals.blood",
    "src/Models/MediaExactTypes.blood", "src/Resources/MediaFiles.blood", "src/Resources/MediaAudio.blood",
    "src/Resources/MediaPlanFiles.blood", "src/Resources/MediaPlanAudio.blood", "src/Resources/MediaPlanVideos.blood",
    "src/Resources/MediaExact.blood", "src/Resources/MediaVariants.blood", "src/Resources/MediaPlanImages.blood",
)

# Alias names whose literal branches are closed in the canonical source.
# For open Union[str, Literal[...]], named-known literals are still audited separately.
ALIASES = {
    "VideoSize":"video_size", "VideoSeconds":"video_seconds", "VideoModel":"video_model",
    "VideoModelParam":"video_model_param", "FilePurpose":"file_purpose", "AudioModel":"audio_model",
    "AudioResponseFormat":"audio_response_format", "SpeechModel":"audio/speech_model",
    "TranscriptionInclude":"audio/transcription_include", "ImageModel":"image_model",
}
# Required response shape comparisons use exact representations. The older convenience
# models deliberately accept future literal strings and broader usage records.
DECL = re.compile(r"\bpub\s+(struct|enum)\s+(\w+)(?:<[^{}]*>)?\s*\{")
ATTR = r"@std\.Json\((?P<attrs>[^)]*)\)\s*"
FIELD = re.compile(r"(?:" + ATTR + r")?(?:\bpub\s+)?(?P<name>\w+)\s*:\s*(?P<type>[A-Za-z0-9_.]+)")
REN = re.compile(r'rename\s*:\s*"([^"]+)"')
ARM = re.compile(r'@std\.Json\(rename\s*:\s*"([^"]+)"\)\s*(\w+)(\s*\{)?')

def Sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def Block(text, start):
    depth = 1
    i = start
    string = False
    escaped = False
    while i < len(text):
        ch = text[i]
        if string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                string = False
        elif ch == '"':
            string = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start:i]
        i += 1
    raise ValueError("unbalanced Blood declaration")

def Declarations(repo):
    result = {}
    for path in BloodSources:
        text = (repo / path).read_text(encoding="utf-8")
        for d in DECL.finditer(text):
            kind, name = d.groups()
            if name in result:
                raise ValueError(f"duplicate {name}")
            body = Block(text, d.end())
            result[name] = (kind, body, path)
    return result

def BloodVariant(decls, binding):
    name, _, arm = binding.partition(".")
    kind, body, path = decls[name]
    if arm:
        for m in ARM.finditer(body):
            wire, armName, payload = m.groups()
            if armName == arm and payload:
                # One canonical discriminator is carried by the enclosing tagged enum.
                return Block(body, m.end()), path, wire
        raise ValueError(f"branch not found: {binding}")
    if kind != "struct":
        raise ValueError(f"record expected for {binding}")
    return body, path, None

def BloodFields(decls, binding):
    body, path, tag = BloodVariant(decls, binding)
    result = {}
    for m in FIELD.finditer(body):
        attrs, member, typ = m.groups()
        alias = REN.search(attrs or "")
        wire = alias.group(1) if alias else member
        end = m.end("type")
        if end < len(body) and body[end] == "<":
            depth = 0
            for i in range(end, len(body)):
                if body[i] == "<":
                    depth += 1
                elif body[i] == ">":
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
            if depth != 0:
                raise ValueError("unbalanced Blood generic field")
            typ = body[m.start("type"):end]
        typ = typ.replace(" ", "")
        if wire in result:
            raise ValueError(f"duplicate wire member: {binding}.{wire}")
        result[wire] = {"member":member,"type":typ,"required":not typ.startswith("Option<")}
    if tag is not None:
        result["type"] = {"member":"enum tag","type":"literal:"+tag,"required":True}
    return result, path

def LiteralArms(decls, binding):
    kind, body, _ = decls[binding]
    if kind != "enum":
        raise ValueError(f"literal enum expected: {binding}")
    return sorted({m.group(1) for m in ARM.finditer(body) if not m.group(3)})

def ExprName(node):
    return ast.unparse(node).split(".")[-1]

def Args(node):
    return node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]

def Unwrap(node):
    while isinstance(node, ast.Subscript) and ExprName(node.value) in ("Required","NotRequired","Annotated"):
        node = Args(node)[0]
    return node

def Nullable(node):
    node = Unwrap(node)
    if isinstance(node, ast.Subscript):
        name = ExprName(node.value)
        if name == "Optional":
            return True
        if name == "Union":
            return any(isinstance(a, ast.Constant) and a.value is None for a in Args(node))
    return isinstance(node, ast.Constant) and node.value is None

def LiteralInfo(node, loadAlias):
    node = Unwrap(node)
    if isinstance(node, ast.Name) and node.id in ALIASES:
        return LiteralInfo(loadAlias(ALIASES[node.id], node.id), loadAlias)
    if isinstance(node, ast.Subscript):
        name = ExprName(node.value)
        if name == "Literal":
            return [a.value for a in Args(node) if isinstance(a,ast.Constant)], False
        if name == "Optional":
            return LiteralInfo(Args(node)[0], loadAlias)
        if name == "Union":
            vals, isOpen = [], False
            for a in Args(node):
                if isinstance(a,ast.Constant) and a.value is None:
                    continue
                sub, wide = LiteralInfo(a,loadAlias)
                vals += sub
                isOpen = isOpen or wide
            return list(dict.fromkeys(vals)), isOpen
    return [], True

def SourceFields(tree, cls, seen=None):
    seen = set() if seen is None else seen
    if cls.name in seen:
        raise ValueError("cyclic Python class")
    seen.add(cls.name)
    local = {n.name:n for n in tree.body if isinstance(n,ast.ClassDef)}
    fields = {}
    for b in cls.bases:
        name = ExprName(b)
        if name in local:
            fields.update(SourceFields(tree,local[name],seen))
    isTyped = any(k.arg=="total" and isinstance(k.value,ast.Constant) and k.value.value is False for k in cls.keywords)
    isTyped = isTyped or any(ExprName(b)=="TypedDict" or ExprName(b) in local and any(k.arg=="total" and isinstance(k.value,ast.Constant) and k.value.value is False for k in local[ExprName(b)].keywords) for b in cls.bases)
    for n in cls.body:
        if not isinstance(n,ast.AnnAssign) or not isinstance(n.target,ast.Name):
            continue
        annotation = n.annotation
        explicitRequired = isinstance(annotation,ast.Subscript) and ExprName(annotation.value)=="Required"
        required = explicitRequired or (not isTyped and n.value is None)
        fields[n.target.id] = (annotation,required,Nullable(annotation))
    seen.remove(cls.name)
    return fields

def StripOption(typ):
    return typ[7:-1] if typ.startswith("Option<") and typ.endswith(">") else typ

def ShapeFamily(node, loadAlias):
    node = Unwrap(node)
    if isinstance(node,ast.Subscript):
        kind = ExprName(node.value)
        if kind == "Optional":
            return ShapeFamily(Args(node)[0],loadAlias)
        if kind in ("List","Sequence","SequenceNotStr","Iterable"):
            return "sequence"
        if kind in ("Dict","Mapping"):
            return "map"
        if kind == "Literal":
            return "literal"
        if kind == "Union":
            literals, wide = LiteralInfo(node,loadAlias)
            parts = [a for a in Args(node) if not (isinstance(a,ast.Constant) and a.value is None)]
            if len(parts)==1:
                return ShapeFamily(parts[0], loadAlias)
            if literals and not wide:
                return "literal"
            if literals and wide and any(isinstance(a,ast.Name) and a.id=="str" for a in parts):
                return "string"
            return "union"
    if isinstance(node,ast.Name):
        if node.id in ALIASES:
            literals, wide = LiteralInfo(node,loadAlias)
            return "string" if wide else "literal" if literals else "record"
        return {"str":"string","int":"integer","float":"float","bool":"boolean","FileTypes":"attachment"}.get(node.id,"record")
    return "record"

def CompareShape(family, typ, decls):
    inner=StripOption(typ)
    if inner.startswith("literal:"):
        return "tag" if family=="literal" else "alternate"
    if family=="string":
        return "match" if inner=="str" else "alternate"
    if family=="integer":
        return "boundedInteger" if inner in ("u64","i64","u32","i32") else "alternate"
    if family=="float":
        return "match" if inner in ("f64","f32") else "alternate"
    if family=="boolean":
        return "match" if inner=="bool" else "alternate"
    if family=="sequence":
        return "sequence" if inner.startswith("Vec<") else "alternate"
    if family=="map":
        return "map" if inner.startswith("Map<") else "alternate"
    if family=="literal":
        return "literalEnum" if inner in decls and decls[inner][0]=="enum" else "openString" if inner=="str" else "alternate"
    if family=="union":
        return "typedUnion" if inner in decls and decls[inner][0]=="enum" else "dynamicJson" if inner=="std.json.Value" else "alternate"
    return "mappedRecord" if inner in decls else "dynamicJson" if inner=="std.json.Value" else "alternate"

def Build(repo, upstream):
    types = upstream/"src/openai/types"
    if not (upstream/"api.md").is_file():
        raise ValueError("expected the pinned openai-python checkout/extracted source")
    decls=Declarations(repo)
    trees={}
    sourceHashes={}
    def GetTree(path):
        if path not in trees:
            p=types/(path+".py")
            trees[path]=ast.parse(p.read_text(encoding="utf-8"))
            sourceHashes[path+".py"]=Sha(p)
        return trees[path]
    def GetSymbol(path,name):
        for n in GetTree(path).body:
            if isinstance(n,ast.ClassDef) and n.name==name:
                return n
            if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id==name:
                return n.value
            if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets):
                return n.value
        raise ValueError(f"missing pinned source symbol {path}:{name}")

    def Shape(path, symbol, binding, cohort, external=None, note=""):
        node=GetSymbol(path,symbol)
        assert isinstance(node,ast.ClassDef),(path,symbol)
        source=SourceFields(GetTree(path),node)
        fields,bloodPath=BloodFields(decls,binding)
        external=external or {}
        if set(source)!=set(fields)|set(external):
            raise ValueError(f"wire-name mismatch {symbol}: missing={set(source)-set(fields)-set(external)} extra={set(fields)-set(source)}")
        result=[]
        for name,(annotation,required,isNullable) in source.items():
            literals,wide=LiteralInfo(annotation,GetSymbol)
            row={"wire":name,"upstreamAnnotation":ast.unparse(annotation),"upstreamRequired":required,"upstreamNullable":isNullable}
            if name in external:
                row.update({"representation":"explicitArgument","binding":external[name]})
            else:
                member=fields[name]
                inner=StripOption(member["type"])
                present=member["required"]==required
                if not present and not ("stream=True" in note and name=="stream"):
                    raise ValueError(f"requiredness mismatch {path}:{symbol}.{name}: {member}")
                family=ShapeFamily(annotation,GetSymbol)
                representation=CompareShape(family,member["type"],decls)
                row.update({"member":member["member"],"bloodType":member["type"],"bloodRequired":member["required"],
                            "requiredness":"match" if present else "streamBranchAdapter",
                            "representation":representation})
                if literals:
                    row["upstreamLiterals"]=literals
                    row["openUnion"]=wide
                    if inner.startswith("literal:"):
                        actual=[inner.split(":",1)[1]]
                    elif inner in decls and decls[inner][0]=="enum":
                        actual=LiteralArms(decls,inner)
                    else:
                        actual=None
                    if actual is not None:
                        if set(map(str,actual))!=set(map(str,literals)):
                            raise ValueError(f"literal set mismatch {path}:{symbol}.{name}: {actual} vs {literals}")
                        row["literalVerification"]="exact"
                    else:
                        row["literalVerification"]="openField" if representation=="openString" or wide else "runtimeOrDynamic"
                if cohort!="request" and row["representation"] in ("openString","dynamicJson","alternate"):
                    # Keep these visible, not falsely counted as strict primitive/union checks.
                    row["limitation"]="Permissive or shared alternative representation; inspect annotation and raw JSON."
            result.append(row)
        return {"source":f"src/openai/types/{path}.py","symbol":symbol,"binding":binding,"bloodFile":bloodPath,
                "cohort":cohort,"note":note,"wireFields":result}

    public=[]
    shapes=[]
    for ref,path,symbol,normal,exact in PUBLIC:
        declared=GetSymbol(path,symbol)
        direct=normal==symbol and symbol in decls
        row={"reference":"openai.types."+ref,"source":f"src/openai/types/{path}.py","symbol":symbol,
             "classification":"direct" if direct else "alternate","binding":normal}
        if exact:
            row["exactBinding"]=exact
        if isinstance(declared,ast.ClassDef):
            target=exact or normal
            cohort="request" if symbol=="ImageInputReferenceParam" else "response"
            detail=Shape(path,symbol,target,cohort)
            shapes.append(detail)
            row["wireFieldCount"]=len(detail["wireFields"])
            row["evidence"]="struct or tagged branch: field names, requiredness, modeled literal/primitive families"
        else:
            row["sourceAlias"]=ast.unparse(declared)
            literals,wide=LiteralInfo(declared,GetSymbol)
            if literals and normal.startswith("Known"):
                name=normal.split(" ")[0]
                actual=LiteralArms(decls,name)
                if set(actual)!=set(literals):
                    raise ValueError(f"alias literal mismatch: {ref}")
                row["literals"]=actual
                row["openString"]=wide
                row["evidence"]="literal names verified; open string union kept in regular fields if applicable"
            else:
                target=exact or normal
                if symbol=="FileContent":
                    row["evidence"]="UTF-8 text compatibility call or exact binary response; not a named type alias"
                else:
                    if target not in decls:
                        raise ValueError(f"union missing: {target}")
                    row["evidence"]="union variant representation; member record bindings separately audited"
                    row["additionalTextVariant"]=symbol in ("TranscriptionCreateResponse","TranslationCreateResponse")
        public.append(row)

    for path,symbol,binding in NESTED:
        shapes.append(Shape(path,symbol,binding,"nestedResponse"))
    for path,symbol,binding,external,note in REQUEST:
        shapes.append(Shape(path,symbol,binding,"request",external,note))
    arguments=[]
    joined="\n".join((repo/p).read_text(encoding="utf-8") for p in BloodSources)
    for path,symbol,fields,binding in ArgumentOnly:
        source=SourceFields(GetTree(path),GetSymbol(path,symbol))
        if set(source)!=set(fields):
            raise ValueError(f"argument-only wire names mismatch: {symbol}")
        if not re.search(r"\bpub\s+fn\s+"+re.escape(binding)+r"\b",joined):
            raise ValueError(f"argument binding missing: {binding}")
        arguments.append({"source":f"src/openai/types/{path}.py","symbol":symbol,"binding":binding,
                          "evidence":"wire-field argument crosswalk and operation fixtures; not AST proof of encoding",
                          "wireFields":[{"wire":k,"upstreamAnnotation":ast.unparse(a),"upstreamRequired":req,
                                         "upstreamNullable":null,"binding":fields[k]} for k,(a,req,null) in source.items()]})

    unions=[]
    for aliasPath,aliasName,binding,members in TaggedUnions:
        alias=GetSymbol(aliasPath,aliasName)
        if not isinstance(alias,ast.Subscript) or ExprName(alias.value)!="Annotated":
            raise ValueError(f"expected tagged upstream alias {aliasName}")
        union=Args(alias)[0]
        if not isinstance(union,ast.Subscript) or ExprName(union.value)!="Union":
            raise ValueError(f"expected union payload {aliasName}")
        expectedNames={name for _,name in members}
        if {ExprName(n) for n in Args(union)}!=expectedNames or "discriminator='type'" not in ast.unparse(alias):
            raise ValueError(f"upstream tagged members changed for {aliasName}")
        tags=[]
        for path,name in members:
            fields=SourceFields(GetTree(path),GetSymbol(path,name))
            literals,wide=LiteralInfo(fields["type"][0],GetSymbol)
            if wide or len(literals)!=1:
                raise ValueError(f"expected one tag for {name}")
            tags+=literals
        kind,body,path=decls[binding]
        actual=sorted(m.group(1) for m in ARM.finditer(body) if m.group(3))
        if kind!="enum" or sorted(tags)!=actual:
            raise ValueError(f"tagged union wire variants mismatch {binding}")
        unions.append({"source":f"src/openai/types/{aliasPath}.py","symbol":aliasName,"binding":binding,"bloodFile":path,
                       "discriminator":"type","validatedTags":actual,"verified":"exact member and discriminator sets"})
    counts={"publicReferences":len(public),"direct":sum(r["classification"]=="direct" for r in public),
            "alternate":sum(r["classification"]=="alternate" for r in public),
            "responseRecords":sum(s["cohort"]=="response" for s in shapes),
            "nestedResponseRecords":sum(s["cohort"]=="nestedResponse" for s in shapes),
            "requestRecords":sum(s["cohort"]=="request" for s in shapes),
            "argumentOnlyRecords":len(arguments),
            "fieldOccurrences":sum(len(s["wireFields"]) for s in shapes),
            "taggedUnions":len(unions),"closedLiteralOccurrences":sum(f.get("literalVerification")=="exact" for s in shapes for f in s["wireFields"])}
    return {"pinnedOpenaiPython":PIN,"counts":counts,"publicReferences":public,"shapeBindings":shapes,"argumentBindings":arguments,"taggedUnionBindings":unions,
            "sourceHashes":{f"src/openai/types/{k}":sourceHashes[k] for k in sorted(sourceHashes)},
            "limitations":[
                "Checked fields and requiredness are source-level declarations, not all server constraints or coercions.",
                "Python integers are unbounded; Blood integer fields use their declared machine range.",
                "Request Option fields omit absent values; explicit nullable/raw extensions may use extraBody. Python TypedDict presence semantics are not identical.",
                "Known literal request models keep explicit open string fields for provider extensibility; strict response models opt in to closed literal decoding.",
                "Argument-only mappings rely on recorded operation fixtures, not an AST verification of every serialization path.",
                "Raw JSON presence distinguishes missing and null independently of typed Option fields. Unknown fields remain available via raw JSON/response.",
                "No native/live transport, Python runtime reflection, Pydantic coercion, or Python async equivalence claim."
            ]}

def Main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--upstream",type=Path,required=True)
    p.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument("--write",action="store_true",help="regenerate the pinned manifest after reviewing deliberate changes")
    options=p.parse_args()
    output=options.repo/"docs"/"MediaTypeBindings.json"
    actual=Build(options.repo,options.upstream)
    expected=json.dumps(actual,ensure_ascii=False,indent=2)+"\n"
    if options.write:
        output.write_text(expected,encoding="utf-8")
    elif not output.is_file() or json.loads(output.read_text(encoding="utf-8"))!=actual:
        raise SystemExit("Media shape manifest differs; inspect pinned source/bindings before regenerating")
    print(json.dumps(actual["counts"],sort_keys=True))

if __name__=="__main__":
    Main()
