"""Generate offline Blood fixtures from the pinned public Media resource test arguments."""
from __future__ import annotations
import argparse, ast, hashlib, json, re
from pathlib import Path
from urllib.parse import urlencode
from GenerateMediaDeprecations import ReadNotices
import sys
sys.path.insert(0,str(Path(__file__).parent/"Advanced"))
from PathDiagnosticSource import EmptyPathField,MissingMessage

PIN = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"
SOURCEHASHES = {'tests/api_resources/audio/test_speech.py': '595c0718a64b92e3a9372ef2cef005876a1f5f36263f1ab3b3f6f0023e0649f4', 'tests/api_resources/audio/test_transcriptions.py': '9cb9e89ccf2ddd344cfd2c12af36152e4118a38276b980b6f481428a38583207', 'tests/api_resources/audio/test_translations.py': '20c5179c4517302c41c0dda892e867cee7de36d96e6f54bffaf350e3e9c01b85', 'tests/api_resources/audio/test_voice_consents.py': 'e8016e3354021751e02c76b395b6074a3840267441092f6413306495ec448f0b', 'tests/api_resources/audio/test_voices.py': '1d8aa916e39242bbff3d461bf9254aa943cdf4cb3e9b0098a2226973edffe4e9', 'tests/api_resources/test_content_provenance_checks.py': '59659977aad7c766753e59464ca28792dfe974ab6343cce23f9bfc705e9f3987', 'tests/api_resources/test_files.py': '839d776d460d80d647826b086c7a932b84fb1071204b16da0c94bf0a42ee5eab', 'tests/api_resources/test_images.py': 'a9128415e448411a986965085d0c2b52c62951683e8eebff7d58d02a6f9bd863', 'tests/api_resources/test_uploads.py': '33ad15c5ea2e3bebff7f7a1a2313f83c334ffeb0a5a111bad797c4c72cb7249a', 'tests/api_resources/test_videos.py': 'c857cf011dee1d3df0482a738fb3d3dbe20d858f56c1af8722c7c9d47abdf9f3', 'tests/api_resources/uploads/test_parts.py': 'f5aed98690d8555292bb4914d253e15b0040c6dc804db0ffcc8fc271704b4da4'}
def Raw(value):
    return 'r#"' + json.dumps(value, separators=(",", ":"), ensure_ascii=False) + '"#'
def Literal(s):
    return json.dumps(s,ensure_ascii=False)
def OptionalValue(x):
    return ".None" if x is None else f".Some({Literal(x)})"
def Dto(kind, body):
    return f"std.json.decode<{kind}>({Raw(body)})?"
def Flatten(k,v):
    if isinstance(v,dict):
        return [item for key,val in v.items() for item in Flatten(f"{k}[{key}]" if k else key,val)]
    if isinstance(v,list):
        return [item for val in v for item in Flatten(k+"[]",val)]
    if v is None:return []
    if isinstance(v,bytes):raise ValueError("file must be extracted")
    return [(k,str(v).lower() if isinstance(v,bool) else str(v))]
FILE = dict(id="file_id",bytes=12,created_at=1,filename="upload",object="file",purpose="assistants",status="processed")
UPLOAD = dict(id="upload_abc123",bytes=0,created_at=1,expires_at=2,filename="filename",object="upload",purpose="assistants",status="completed")
VOICE = dict(id="voice_id",created_at=1,name="x",object="audio.voice",type="prompt")
CONSENT = dict(id="consent_id",created_at=1,name="name",language="language",object="audio.voice_consent")
VIDEO = dict(id="video_123",created_at=1,model="sora-2",object="video",progress=100,seconds="4",size="720x1280",status="completed")
IMAGES = dict(created=1,data=[dict(b64_json="eA==")])
def PlanFor(group,op,args,kw):
    body=kw.copy(); files=[]; path=""; query={}; verb="Post"; plan=""; t=""; kind=""; paged=False; binary=False; sse=None
    def RemoveFile(key):
        assert isinstance(body.pop(key),bytes)
        files.append(key)
        return "ParitySample()?"
    def Identifier(name):
        return args[0] if args else body.pop(name)
    def FieldsOrQuery():
        nonlocal query,body
        query,body=body,{}
    if group=="test_files":
        t,kind,response="ExactMediaFileObject","FileObject",FILE
        if op=="create":
            f=RemoveFile("file");exp=body.get("expires_after");path="/files"
            plan=f'PrepareCreateFile({f},{Literal(body["purpose"])},{".None" if exp is None else f".Some({Dto("UploadExpiry",exp)})"})?'
        elif op=="list":
            path="/files";verb="Get";plan="PrepareListFiles(FileListOptions {"+",".join(k+":"+OptionalValue(v) for k,v in body.items())+"})?";FieldsOrQuery();paged=True
        else:
            idValue=Identifier("file_id");path=f"/files/{idValue}";verb="Get"
            if op=="retrieve":plan=f"PrepareRetrieveFile({Literal(idValue)})?"
            elif op=="delete":
                verb="Delete";plan=f"PrepareDeleteFile({Literal(idValue)})?";t,kind,response="ExactMediaFileDeleted","FileDeleted",dict(id=idValue,deleted=True,object="file")
            else:
                path+="/content";binary=True;plan=f'Prepare{"FileContent" if op=="content" else "RetrieveFileContent"}({Literal(idValue)})?'
                response={"foo":"bar"}
    elif group=="test_uploads":
        t,kind,response="ExactMediaUpload","Upload",dict(UPLOAD,status={"create":"pending","cancel":"cancelled","complete":"completed"}[op])
        if op=="create":
            path="/uploads";plan=f"PrepareCreateUpload({Dto('UploadCreateRequest',body)})?"
        else:
            idValue=Identifier("upload_id");path=f"/uploads/{idValue}/{op}"
            if op=="cancel":plan=f"PrepareCancelUpload({Literal(idValue)})?"
            else:plan=f"PrepareCompleteUpload({Literal(idValue)},{Dto('UploadCompleteRequest',body)})?"
    elif group=="test_parts":
        idValue=Identifier("upload_id");f=RemoveFile("data");path=f"/uploads/{idValue}/parts";plan=f"PrepareCreateUploadPart({Literal(idValue)},{f})?";t,kind,response="ExactMediaUploadPart","UploadPart",dict(id="part_1",created_at=1,object="upload.part",upload_id=idValue)
    elif group=="test_content_provenance_checks":
        f=RemoveFile("file");path="/content_provenance_checks";plan=f"PrepareCreateContentProvenanceCheck({f})?";t,kind,response="ExactMediaProvenanceCheck","ContentProvenanceCheck",dict(created_at=1,object="content_provenance_check",results=[])
    elif group=="test_speech":
        path="/audio/speech";plan=f"PrepareCreateSpeech({Dto('SpeechRequest',body)})?";binary=True;response={"foo":"bar"}
    elif group in ("test_transcriptions","test_translations"):
        f=RemoveFile("file");trans=group=="test_transcriptions";path="/audio/"+("transcriptions" if trans else "translations");plan=f"PrepareCreate{'Transcription' if trans else 'Translation'}({f},{Dto('TranscriptionRequest' if trans else 'TranslationRequest',body)})?"
        t,kind,response=("ExactMediaAudioTranscription","TranscriptionCreateResponse",dict(text="synthetic")) if trans else ("AudioTranslation","TranslationCreateResponse",dict(text="synthetic"))
        if body.get("stream"):sse="Transcription";t="ExactMediaTranscriptionEvent"
    elif group=="test_voice_consents":
        path="/audio/voice_consents";t,kind,response="ExactMediaVoiceConsent","VoiceConsent",CONSENT
        if op=="create":
            f=RemoveFile("recording");plan=f"PrepareCreateVoiceConsent({Literal(body['language'])},{Literal(body['name'])},{f})?"
        elif op=="list":
            plan=f"PrepareListVoiceConsents({OptionalValue(body.get('after'))},{OptionalValue(body.get('limit'))})?";verb="Get";paged=True;FieldsOrQuery()
        else:
            idValue=Identifier("consent_id");path+=f"/{idValue}"
            if op=="retrieve":verb="Get";plan=f"PrepareRetrieveVoiceConsent({Literal(idValue)})?"
            elif op=="update":plan=f"PrepareUpdateVoiceConsent({Literal(idValue)},{Dto('VoiceConsentUpdateRequest',body)})?"
            else:verb="Delete";plan=f"PrepareDeleteVoiceConsent({Literal(idValue)})?";t,kind,response="ExactMediaVoiceConsentDeleted","VoiceConsentDeleted",dict(id=idValue,deleted=True,object="audio.voice_consent")
    elif group=="test_voices":
        path="/audio/voices";t,kind,response="ExactMediaVoice","Voice",VOICE.copy()
        if op=="delete":
            verb="Delete";idValue=Identifier("voice_id");path+=f"/{idValue}";plan=f"PrepareDeleteVoice({Literal(idValue)})?";t,kind,response="ExactMediaVoiceDeleted","VoiceDeleted",dict(id=idValue,deleted=True,object="audio.voice.deleted")
        elif "audio_sample" in body:
            f=RemoveFile("audio_sample");plan=f'PrepareCreateVoiceSample({Literal(body["name"])},{Literal(body["consent"])},{f},{str("type" in body).lower()})?';response["type"]="audio_sample"
        else:
            plan=f'PrepareCreateVoice({Literal(body["name"])},.Prompt {{prompt:{Literal(body["prompt"])},model:{OptionalValue(body.get("model"))},scriptHint:{OptionalValue(body.get("script_hint"))}}})?'
    elif group=="test_images":
        t,kind,response="ExactMediaImagesResponse","ImagesResponse",IMAGES
        if op=="create_variation":
            f=RemoveFile("image");path="/images/variations";plan=f"PrepareCreateImageVariation({f},{Dto('ImageVariationOptions',body)})?"
        elif op=="generate":
            path="/images/generations";plan=f"PrepareGenerateImages({Dto('ImageGenerationRequest',body)})?"
            if body.get("stream"):sse="GeneratedImage";t="ExactMediaGeneratedImageEvent"
        else:
            path="/images/edits";attachments=[]
            for key in ("image","mask","markup"):
                if key in body:
                    f=RemoveFile(key)
                    attachments.append(f'images:[{f}]' if key=="image" else f'{key}:.Some({f})')
            plan=f"PrepareEditImages({Dto('ImageEditRequest',body)}"+(",ImageEditFiles {"+",".join(attachments)+"}" if attachments else "")+")?"
            if body.get("stream"):sse="EditedImage";t="ExactMediaEditedImageEvent"
    elif group=="test_videos":
        t,kind,response="ExactMediaVideo","Video",VIDEO
        if op=="create":
            path="/videos";has="input_reference" in body;f=RemoveFile("input_reference") if has else "";plan=f"PrepareCreateVideo({Dto('VideoCreateOptions',body)}"+(f",.Some(.File {{file:{f}}})" if has else "")+")?"
        elif op=="list":
            path="/videos";verb="Get";plan=f"PrepareListVideos({OptionalValue(body.get('after'))},{OptionalValue(body.get('limit'))},{OptionalValue(body.get('order'))})?";paged=True;FieldsOrQuery()
        elif op in ("retrieve","delete","remix","download_content"):
            idValue=Identifier("video_id");path=f"/videos/{idValue}";verb="Get"
            if op=="retrieve":plan=f"PrepareRetrieveVideo({Literal(idValue)})?"
            elif op=="delete":verb="Delete";plan=f"PrepareDeleteVideo({Literal(idValue)})?";t,kind,response="ExactMediaVideoDeleted","VideoDeleteResponse",dict(id=idValue,deleted=True,object="video.deleted")
            elif op=="remix":verb="Post";path+="/remix";plan=f"PrepareRemixVideo({Literal(idValue)},{Dto('VideoRemixRequest',body)})?"
            else:path+="/content";plan=f"PrepareDownloadVideoContent({Literal(idValue)},{OptionalValue(body.get('variant'))})?";binary=True;response={"foo":"bar"};FieldsOrQuery()
        elif op in ("create_character","get_character"):
            t,kind,response="VideoCharacter","VideoCreateCharacterResponse" if op=="create_character" else "VideoGetCharacterResponse",dict(id="char_123",created_at=1,name="x")
            path="/videos/characters"
            if op=="create_character":
                f=RemoveFile("video");plan=f"PrepareCreateVideoCharacter({Literal(body['name'])},{f})?"
            else:verb="Get";idValue=Identifier("character_id");path+=f"/{idValue}";plan=f"PrepareGetVideoCharacter({Literal(idValue)})?"
        elif op in ("edit","extend"):
            f=RemoveFile("video");path="/videos/edits" if op=="edit" else "/videos/extensions"
            plan=f'Prepare{"Edit" if op=="edit" else "Extend"}Video({Literal(body["prompt"])},'+(f'{Literal(body["seconds"])},' if op=="extend" else "")+f'.File {{file:{f}}})?'
    else:raise ValueError(group)
    assert plan and path
    # These operations intentionally use no body; create/edit video, voice prompt multipart even if no attachment.
    form=bool(files) or group=="test_voices" and op=="create" or group=="test_videos" and op in ("create","edit","extend","create_character")
    if group=="test_images" and op=="edit" and not files:form=False
    url="https://media.example.test/v1"+path+("?" + urlencode(query) if query else "")
    if paged:response=dict(object="list",data=[response],has_more=False)
    if sse:reply=Literal("data: [DONE]\n\n")
    else:reply=Raw(response)
    fields="["+"," .join(f"({Literal(k)},{Literal(v)})" for k,v in Flatten("",body))+"]" if form else "[]"
    attachmentNames="["+ ",".join(Literal(k) for k in files)+"]"
    accept="application/octet-stream" if group=="test_speech" else "application/binary" if (group=="test_files" and op=="content") or (group=="test_videos" and op=="download_content") else "application/json"
    expected=("ParityWire {method:."+verb+",url:"+Literal(url)+",accept:"+Literal(accept)+",fields:"+fields+",fileNames:"+attachmentNames+
              (",jsonBody:.Some("+Raw(body)+")" if body and not form else "")+",multipart:"+str(form).lower()+"}")
    return plan,t,kind,paged,binary,sse,reply,expected

def CallKey(call):
    name=ast.unparse(call.func).replace("async_client.","client.")
    name=name.replace(".with_raw_response.",".").replace(".with_streaming_response.",".")
    return name,[ast.literal_eval(v) for v in call.args],{k.arg:ast.literal_eval(k.value) for k in call.keywords}

def DeprecationFor(fn,call,notices):
    name=CallKey(call)[0]
    warns=[n for n in ast.walk(fn) if isinstance(n,ast.Call) and ast.unparse(n.func)=="pytest.warns"]
    if any(len(w.args)!=1 or ast.unparse(w.args[0])!="DeprecationWarning" or w.keywords for w in warns):
        raise ValueError("Unexpected pinned warning assertion: "+fn.name)
    message=notices.get(name)
    if bool(warns)!=(message is not None):
        raise ValueError("Pinned resource decorator/test warning mismatch: "+name+" "+fn.name)
    return name,message

def SplitInvalidPlan(plan,prefix="pathArg"):
    # An invalid required path is the only expected failure; decode valid
    # fixture parameters/file before capturing the actual planner error.
    expression=plan.rstrip("?")
    pattern=r'std\.json\.decode<[^>]+>\(r#".*?"#\)\?|ParitySample\(\)\?'
    setup=[]
    def Bind(match):
        raw=match.group(0);name=prefix+str(len(setup))
        setup.append(f"let {name}={raw}")
        return "move "+name if raw.startswith("ParitySample") else name
    expression=re.sub(pattern,Bind,expression,flags=re.DOTALL)
    return setup,expression

def AllCaseMap(upstream,files,mapping,notices):
    canonical={(row["upstream"].split("::")[0],row["mode"]):row for row in mapping}
    result=[]
    for path in files:
        relative=path.relative_to(upstream).as_posix()
        for cls in ast.parse(path.read_text()).body:
            if not isinstance(cls,ast.ClassDef):continue
            for fn in cls.body:
                if not isinstance(fn,(ast.FunctionDef,ast.AsyncFunctionDef)) or not fn.name.startswith("test_"):continue
                mode=fn.name.replace("test_raw_response_","test_method_",1).replace("test_streaming_response_","test_method_",1)
                row=canonical[(relative,mode)]
                target=next(n for n in ast.walk(fn) if isinstance(n,ast.Call) and ast.unparse(n.func).startswith(("client.","async_client.")) and ".mock" not in ast.unparse(n.func))
                canonicalCall=ast.parse(row["input"],mode="eval").body
                if CallKey(target)!=CallKey(canonicalCall):raise ValueError(f"Different pinned arguments: {relative}::{cls.name}::{fn.name}")
                calls=[n for n in ast.walk(fn) if isinstance(n,ast.Call)]
                name,message=DeprecationFor(fn,target,notices)
                if name!=row["noticeOperation"] or message!=row["noticeMessage"]:
                    raise ValueError("Pinned warning differs between method/raw/open/task declaration: "+name)
                result.append({"upstream":f"{relative}::{cls.name}::{fn.name}","bloodTest":row["test"],"input":ast.unparse(target),"asynchronous":isinstance(fn,ast.AsyncFunctionDef),"assertions":[ast.unparse(n.test) for n in ast.walk(fn) if isinstance(n,ast.Assert)],"typeAssertions":[ast.unparse(n.args[0]) for n in calls if ast.unparse(n.func)=="assert_matches_type"],"expectsDeprecation":message is not None,"noticeOperation":name,"noticeMessage":message,"expectsException":any(ast.unparse(n.func)=="pytest.raises" for n in calls)})
                if row.get("pathDiagnostic"):
                    field=EmptyPathField(fn,target);assert row["pathDiagnostic"]=={"parameter":field,"message":MissingMessage(field)}
                    result[-1]["pathDiagnostic"]=row["pathDiagnostic"]
    if len(result)!=298 or len({r["upstream"] for r in result})!=298 or set(r["bloodTest"] for r in result)!=set(row["test"] for row in mapping):raise ValueError("Pinned generated case inventory changed")
    if sum(row["expectsDeprecation"] for row in result)!=100:raise ValueError("Pinned deprecation assertion inventory changed")
    return result

def Main():
    parser=argparse.ArgumentParser();parser.add_argument("--upstream",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);parser.add_argument("--mapping",type=Path,required=True);parser.add_argument("--all-mapping",type=Path);parser.add_argument("--deprecation-mapping",type=Path);a=parser.parse_args()
    notices=ReadNotices(a.upstream)
    r=a.upstream/"tests/api_resources"
    files=sorted([r/f'test_{n}.py' for n in ('files','uploads','images','videos','content_provenance_checks')]+list((r/'audio').glob('test_*.py'))+list((r/'uploads').glob('test_*.py')))
    for path in files:
        relative=path.relative_to(a.upstream).as_posix()
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if SOURCEHASHES.get(relative)!=digest:raise ValueError(f"Unexpected pinned test source: {relative}")
    if len(files)!=len(SOURCEHASHES):raise ValueError("Pinned media test inventory changed")
    lines=["namespace openai","",f"// Exact test call inputs generated from openai-python {PIN}; synthetic responses, offline effects.",""]
    mapping=[]
    for path in files:
        cls=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.ClassDef))
        for fn in cls.body:
            if not isinstance(fn,ast.FunctionDef) or not fn.name.startswith(("test_method_","test_path_params_")): continue
            target=next(n for n in ast.walk(fn) if isinstance(n,ast.Call) and ast.unparse(n.func).startswith("client.") and ".mock" not in ast.unparse(n.func))
            args=[ast.literal_eval(v) for v in target.args]
            kw={k.arg:ast.literal_eval(k.value) for k in target.keywords}
            stem=path.stem.removeprefix("test_")
            mode=fn.name
            op=re.sub(r"_overload_\d+$","",mode.removeprefix("test_method_").removeprefix("test_path_params_")).replace("_with_all_params","")
            label="MediaPinnedGenerated"+"".join(x.capitalize() for x in (stem+"_"+mode.removeprefix("test_")).split("_"))
            plan,t,kind,paged,binary,sse,reply,expected=PlanFor(path.stem,op,args,kw)
            name,message=DeprecationFor(fn,target,notices)
            nameLiteral=Literal(name)
            messageLiteral=OptionalValue(message)
            verifyRoute=f"ParityMediaNoticeMatches(MediaRouteDeprecation({nameLiteral}),{nameLiteral},{messageLiteral})"
            verifyPlan=f"ParityMediaNoticeMatches(plan.DeprecationNotice(),{nameLiteral},{messageLiteral})"
            verifyWorker=f"ParityMediaNoticeMatches(workerPlan.DeprecationNotice(),{nameLiteral},{messageLiteral})"
            row={"upstream":path.relative_to(a.upstream).as_posix()+"::"+cls.name+"::"+fn.name,"test":label,"op":op,"mode":mode,"input":ast.unparse(target),"noticeOperation":name,"noticeMessage":message}
            mapping.append(row)
            if mode.startswith("test_path_params_"):
                setup,invalid=SplitInvalidPlan(plan)
                detailSetup,detailed=SplitInvalidPlan(plan,"detailArg")
                detailed=re.sub(r'^(Prepare\w+)\(',r'\1PathChecked(',detailed,count=1)
                field=EmptyPathField(fn,target);diag={"parameter":field,"message":MissingMessage(field)};row["pathDiagnostic"]=diag
                detailLines=[f"let diagnostic=try {detailed}",f"let matched=if diagnostic is .Err(SdkPathPlanFailure.Missing {{diagnostic:issue}}) {{issue.parameter=={Literal(field)} && issue.message=={Literal(diag['message'])}}} else {{false}}"]
                reject=f"(try {invalid}) is .Err(SdkError.InvalidRequest)"
                taskSetup="; ".join(setup+detailSetup+detailLines)
                worker=(f"let outcome:Option<bool>=try {{{taskSetup}; matched && {reject}}}; outcome==.Some(true)" if setup or detailSetup else f"{taskSetup}; matched && {reject}")
                lines += [f'test "{label}" {{',"    provide {http.Client.Stub(http.ClientStubConfig.empty()),std.tasks.Tasks=std.tasks.PoolTasks} {",
                    f"        assert {verifyRoute}",*[f"        {line}" for line in setup+detailSetup+detailLines],"        assert matched",f"        assert {reject}",
                    f"        let results=std.tasks.for_n_bounded<bool>(1,1,|_:u64|->bool {{if !{verifyRoute} {{return false}}; {worker}}})",
                    "        assert results==[true] && http.ClientStubCtrl.request_count()==0 && http.ClientStubCtrl.open_body_count()==0","    }","}",""]
                continue
            probe = f"ProbeParitySse<{t}>(client,op,.{sse})" if sse else ("ProbeParityBinary(client,op,reply)" if binary else f"ProbeParityJson<{('DataPage<'+t+'>') if paged else t}>(client,op,.{kind},{str(paged).lower()},reply)")
            actualType="std.json.Value" if binary or sse else ("DataPage<"+t+">" if paged else t)
            workerProbe=probe.replace("client,op","client,workerOp")
            lines += [f'test "{label}" {{',f"    assert {verifyRoute}",f"    let plan={plan}",f"    assert {verifyPlan}",f"    let expected={expected}",
                "    // Explicit content-negotiation compatibility; ordinary stream plans use text/event-stream.",
                "    plan.accept=expected.accept.clone()",
                "    let client=NewSdkClient(SdkConfig {apiKey:\"fixture\",baseUrl:\"https://media.example.test/v1\"})?",
                f"    let op=plan.Prepared<{actualType}>()?", "    assert VerifyParityWire(client.Build(op)?,expected)?",
                f"    let reply={reply}","    let headers=http.ClientHeaders.new()",
                f'    headers.set("Content-Type","{"text/event-stream" if sse else "application/json"}")?',
                "    headers.set(\"x-request-id\",\"fixture-media\")?",
                "    let route=http.StubRoute.ok(expected.method,.Url {url:expected.url.clone()},200,headers,std.bytes.of_str(reply))",
                "    provide {http.Client.Stub(http.ClientStubConfig.empty().with_route(move route)),std.sys.Clock.Live,std.tasks.Tasks=std.tasks.PoolTasks} {",
                f"        assert {probe}?",
                "        let openCheck=client.Open(op)?",
                "        assert http.ClientStubCtrl.open_body_count()==1",
                "        http.OpenedResponse.close_quiet(move openCheck)",
                "        assert http.ClientStubCtrl.open_body_count()==0",
                "        let results=std.tasks.for_n_bounded<bool>(1,1,|_:u64|->bool {",
                f"            if !{verifyRoute} {{return false}}",
                "            let outcome:Option<bool>=try {",
                f"                let workerPlan={plan}",
                f"                if !{verifyWorker} {{return false}}",
                "                workerPlan.accept=expected.accept.clone()",
                f"                let workerOp=workerPlan.Prepared<{actualType}>()?",
                "                if !VerifyParityWire(client.Build(workerOp)?,expected)? {return false}",
                f"                {workerProbe}?",
                "            }",
                "            outcome==.Some(true)",
                "        })",
                "        assert results==[true] && http.ClientStubCtrl.open_body_count()==0",
                "        let requests=http.ClientStubCtrl.requests()",
                f"        assert requests.len()=={5 if sse else 7}",
                "        for request in requests {assert VerifyParityWire(request,expected)?}",
                "    }","}",""]
    a.output.write_text("\n".join(lines))
    a.mapping.write_text(json.dumps(mapping,indent=2)+"\n")
    cases=AllCaseMap(a.upstream,files,mapping,notices)
    if a.all_mapping is not None:a.all_mapping.write_text(json.dumps(cases,indent=2)+"\n")
    if a.deprecation_mapping is not None:
        a.deprecation_mapping.write_text(json.dumps({"pin":PIN,"notices":notices,"cases":[row for row in cases if row["expectsDeprecation"]]},indent=2)+"\n")
if __name__=="__main__":Main()
