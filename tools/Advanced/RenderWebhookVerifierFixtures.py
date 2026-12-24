#!/usr/bin/env python3
"""Render offline webhook behavior fixtures with independent HMAC from pinned public synthetic cases."""
import argparse
import ast
import base64
import hashlib
import hmac
import json
from pathlib import Path
import tarfile

Pin="3e432ed070623e8b2ea7e131d06b297ca0d36b73"
ArchiveDigest="8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949"
Target="tests/Advanced/WebhookVerifierTests.blood"
def Constants(archive,rel,names):
    file=archive.extractfile(f"openai-python-{Pin}/{rel}")
    values={}
    for node in ast.parse(file.read().decode("utf-8")).body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in names:
            values[node.targets[0].id]=ast.literal_eval(node.value)
    assert set(values)==set(names),rel
    return values

def Q(s):return json.dumps(s,ensure_ascii=False)
def Raw(s):
    assert '"#' not in s
    return 'r#"'+s+'"#'
def Sign(payload,timestamp,key,identifier):
    data=payload.encode() if isinstance(payload,str) else payload
    return base64.b64encode(hmac.new(key, f"{identifier}.{timestamp}.".encode()+data,hashlib.sha256).digest()).decode()

def Render(source):
    assert hashlib.sha256(source.read_bytes()).hexdigest()==ArchiveDigest
    with tarfile.open(source,"r:gz") as archive:
        # Parse only literal public synthetic fixture constants; do not import upstream.
        signature=Constants(archive,"tests/lib/test_webhook_signature.py",{"NOW","PAYLOAD","WEBHOOK_ID","RAW_SECRET"})
        webhook=Constants(archive,"tests/lib/test_webhooks.py",{"TEST_SECRET","TEST_PAYLOAD","TEST_TIMESTAMP","TEST_WEBHOOK_ID","TEST_SIGNATURE","SIP_EVENT_TYPES","SIP_MEDIA_SECURITY_VALUES"})
    now=signature["NOW"];payload=signature["PAYLOAD"];identifier=signature["WEBHOOK_ID"]
    rawSecret=signature["RAW_SECRET"];key=rawSecret.encode();prefixSecret="whsec_"+base64.b64encode(key).decode()
    signed=Sign(payload,str(now),key,identifier)
    lines=['namespace openai','','// Independent signatures are computed from the public pinned synthetic test constants.',
           f'priv fn WebhookParityPayload() -> str {{ {Raw(payload)} }}',
           f'priv fn WebhookParityRawSecret() -> str {{ {Q(rawSecret)} }}',
           f'priv fn WebhookParityPrefixedSecret() -> str {{ {Q(prefixSecret)} }}',
           f'''priv fn WebhookParityHeaders(timestamp: str, signature: str, id: str = {Q(identifier)}) -> http.ClientHeaders fails {{ http.InvalidHeader }} {{
    let headers=http.ClientHeaders.new()
    headers.append("WEBHOOK-SIGNATURE",signature)?
    headers.append("Webhook-Timestamp",timestamp)?
    headers.append("webhook-ID",id)?
    headers
}}''','']
    lines += [f'''test "Webhook parity raw and prefixed secret encodings text bytes and all signature header forms" {{
    let verifier=WebhookVerifier.New()
    let payload=WebhookParityPayload()
    let bytes=std.bytes.of_str(payload)
    for secret in [WebhookParityRawSecret(),WebhookParityPrefixedSecret()] {{
        for form in [{Q("v1,"+signed)},{Q(signed)},{Q("v1,invalid\t"+signed+" v1,also-invalid")}] {{
            let headers=WebhookParityHeaders("{now}",form)?
            assert verifier.MatchesAt(payload,headers,{now}i64,.Some(secret.clone()))?
            assert verifier.MatchesBytesAt(bytes.view_of(),headers,{now}i64,.Some(secret.clone()))?
            verifier.VerifyAt(payload,headers,{now}i64,.Some(secret.clone()))?
            verifier.VerifyBytesAt(bytes.view_of(),headers,{now}i64,.Some(secret.clone()))?
        }}
    }}
}}'''.replace('\\t','\\t'),'']
    replay=[(0,0,None),(-300,300,None),(300,300,None),(-301,300,"TimestampTooOld"),(301,300,"TimestampTooNew"),(-1,0,"TimestampTooOld"),(1,0,"TimestampTooNew"),(0,-1,"TimestampTooOld")]
    vectors=[]
    for delta,tolerance,error in replay:
        ts=str(now+delta)
        vectors.append(f'        ({Q(ts)},{Q("v1,"+Sign(payload,ts,key,identifier))},{tolerance}i64,{".None" if error is None else ".Some(."+error+")"}),')
    lines += ['test "Webhook parity exact positive negative and zero tolerance replay boundaries" {',
              '    let verifier=WebhookVerifier.New(.Some(WebhookParityRawSecret()))',
              '    let cases:Vec<(str,str,i64,Option<WebhookVerifyFailure>)>=[',*vectors,'    ]',
              '    for (timestamp,signature,tolerance,expected) in cases {',
              '        let headers=WebhookParityHeaders(timestamp,signature)?',
              f'        let actual:Option<WebhookVerifyFailure>=try {{verifier.VerifyAt(WebhookParityPayload(),headers,{now}i64,.None,tolerance)?;.None}} catch {{e=>.Some(e)}}',
              '        assert actual==expected',
              '    }',
              f'    assert try {{WebhookVerifierWindow(9223372036854775807i64,-9223372036854775807i64-1,9223372036854775807i64)?;false}} catch {{WebhookVerifyFailure.TimestampTooOld=>true,other=>fail other}}',
              f'    assert try {{WebhookVerifierWindow(-9223372036854775807i64-1,9223372036854775807i64,9223372036854775807i64)?;false}} catch {{WebhookVerifyFailure.TimestampTooNew=>true,other=>fail other}}',
              '}','']
    vectors=[]
    for ts in [f"0{now}",f"+{now}",f" {now} "]:
        vectors.append(f'        ({Q(ts)},{Q("v1,"+Sign(payload,ts,key,identifier))}),')
    lines += ['test "Webhook parity signs original timestamp text after bounded decimal parsing" {',
              '    let verifier=WebhookVerifier.New(.Some(WebhookParityPrefixedSecret()))',
              '    let cases:Vec<(str,str)>=[',*vectors,'    ]',
              '    for (timestamp,signature) in cases {',
              f'        verifier.VerifyAt(WebhookParityPayload(),WebhookParityHeaders(timestamp,signature)?,{now}i64)?',
              f'        assert try {{verifier.VerifyAt(WebhookParityPayload(),WebhookParityHeaders("{now}",signature)?,{now}i64)?;false}} catch {{WebhookVerifyFailure.SignatureMismatch=>true,other=>fail other}}',
              '    }','}','','test "Webhook parity invalid timestamps including present empty header fail distinctly" {',
              '    let verifier=WebhookVerifier.New(.Some(WebhookParityRawSecret()))',
              '    for ts in ["","not-a-timestamp","1.5","9223372036854775808","-9223372036854775809"] {',
              f'        assert try {{verifier.VerifyAt(WebhookParityPayload(),WebhookParityHeaders(ts,"v1,invalid")?,{now}i64)?;false}} catch {{WebhookVerifyFailure.InvalidTimestamp=>true,other=>fail other}}',
              '    }','}','','test "Webhook parity required header extraction order and missing explicit secret" {',
              '    let verifier=WebhookVerifier.New(.Some(WebhookParityRawSecret()))',
              '    let headers=http.ClientHeaders.new()',
              f'    assert try {{verifier.VerifyAt(WebhookParityPayload(),headers,{now}i64)?;false}} catch {{WebhookVerifyFailure.MissingSignatureHeader=>true,other=>fail other}}',
              '    headers.append("WEBHOOK-SIGNATURE","invalid")?',
              f'    assert try {{verifier.VerifyAt(WebhookParityPayload(),headers,{now}i64)?;false}} catch {{WebhookVerifyFailure.MissingTimestampHeader=>true,other=>fail other}}',
              f'    headers.append("webhook-timestamp","{now}")?',
              f'    assert try {{verifier.VerifyAt(WebhookParityPayload(),headers,{now}i64)?;false}} catch {{WebhookVerifyFailure.MissingIdHeader=>true,other=>fail other}}',
              f'    assert try {{WebhookVerifier.New().VerifyAt(WebhookParityPayload(),headers,{now}i64)?;false}} catch {{WebhookVerifyFailure.MissingSecret=>true,other=>fail other}}',
              '}','',f'''test "Webhook parity explicit empty override rejects despite valid configured default" {{
    let verifier=WebhookVerifier.New(.Some(WebhookParityPrefixedSecret()))
    let headers=WebhookParityHeaders("{now}",{Q("v1,"+signed)})?
    verifier.VerifyAt(WebhookParityPayload(),headers,{now}i64)?
    assert !"$verifier".contains(WebhookParityPrefixedSecret())
    for secret in ["","whsec_","whsec_!!!"] {{
        assert try {{verifier.VerifyAt(WebhookParityPayload(),headers,{now}i64,.Some(secret.clone()))?;false}} catch {{WebhookVerifyFailure.EmptySigningKey=>true,other=>fail other}}
    }}
    assert try {{verifier.VerifyAt(WebhookParityPayload(),headers,{now}i64,.Some("whsec_a"))?;false}} catch {{WebhookVerifyFailure.MalformedSigningKey=>true,other=>fail other}}
}}''','',f'''test "Webhook parity boolean mismatch empty and multiple invalid signatures with typed verify failure" {{
    let verifier=WebhookVerifier.New(.Some(WebhookParityRawSecret()))
    for header in ["","v1,invalid","invalid v1,also-invalid"] {{
        let headers=WebhookParityHeaders("{now}",header)?
        assert !verifier.MatchesAt(WebhookParityPayload(),headers,{now}i64)?
        assert try {{verifier.VerifyAt(WebhookParityPayload(),headers,{now}i64)?;false}} catch {{WebhookVerifyFailure.SignatureMismatch=>true,other=>fail other}}
    }}
    let headers=WebhookParityHeaders("{now}",{Q("v1,"+signed)})?
    assert try {{verifier.VerifyAt(WebhookParityPayload(),headers,{now}i64,.Some("wrong-fixture-secret"))?;false}} catch {{WebhookVerifyFailure.SignatureMismatch=>true,other=>fail other}}
}}''','',f'''test "Webhook parity raw invalid UTF8 and ordered nonASCII comparison fail without decoding" {{
    let verifier=WebhookVerifier.New(.Some(WebhookParityRawSecret()))
    let headers=WebhookParityHeaders("{now}",{Q("v1,"+signed)})?
    let malformed:Vec<Vec<u8>>=[[255u8],[195u8]]
    for bytes in malformed {{
        assert try {{verifier.VerifyBytesAt(bytes.view_of(),headers,{now}i64)?;false}} catch {{WebhookVerifyFailure.InvalidPayload=>true,other=>fail other}}
    }}
    assert try {{verifier.VerifyAt(WebhookParityPayload(),WebhookParityHeaders("{now}","v1,é")?,{now}i64)?;false}} catch {{WebhookVerifyFailure.NonAsciiSignature=>true,other=>fail other}}
    verifier.VerifyAt(WebhookParityPayload(),WebhookParityHeaders("{now}",{Q("v1,invalid v1,"+signed+" v1,é")})?,{now}i64)?
    assert try {{verifier.VerifyAt(WebhookParityPayload(),WebhookParityHeaders("{now}",{Q("v1,é v1,"+signed)})?,{now}i64)?;false}} catch {{WebhookVerifyFailure.NonAsciiSignature=>true,other=>fail other}}
}}''','']
    large="a"+"é"*(2*1024*1024)
    largeSig=Sign(large,str(now),key,identifier)
    lines += [f'''test "Webhook parity four MiB Unicode source body verifies text and original bytes" {{
    let verifier=WebhookVerifier.New(.Some(WebhookParityRawSecret()))
    let built=std.bytes.Bytes.new()
    built.push_byte(97u8)
    for _ in 0..2097152u64 {{built.push_str("é")}}
    assert built.len()==4194305
    let headers=WebhookParityHeaders("{now}",{Q("v1,"+largeSig)})?
    verifier.VerifyBytesAt(built.view_of(),headers,{now}i64)?
    verifier.VerifyAt(built.to_str()?,headers,{now}i64)?
}}''','']
    standardSecret=webhook["TEST_SECRET"];standardKey=base64.b64decode(standardSecret.removeprefix("whsec_"))
    wt=webhook["TEST_TIMESTAMP"];wid=webhook["TEST_WEBHOOK_ID"];wp=webhook["TEST_PAYLOAD"]
    assert "v1,"+Sign(wp,str(wt),standardKey,wid)==webhook["TEST_SIGNATURE"]
    lines += [f'''test "Webhook parity standard signed event unwraps with explicit and default secrets" {{
    let payload={Raw(wp)}
    let headers=WebhookParityHeaders("{wt}",{Q(webhook["TEST_SIGNATURE"])},{Q(wid)})?
    let plain=WebhookVerifier.New()
    let explicit=plain.UnwrapAt(payload,headers,{wt}i64,.Some({Q(standardSecret)}))?
    let configured=WebhookVerifier.New(.Some({Q(standardSecret)}))
    let defaulted=configured.UnwrapBytesAt(std.bytes.of_str(payload).view_of(),headers,{wt}i64)?
    assert explicit.id=="evt_685c059ae3a481909bdc86819b066fb6" && explicit.createdAt=={wt}i64
    assert defaulted.id==explicit.id && defaulted.createdAt==explicit.createdAt
    plain.VerifyAt(payload,headers,{wt}i64,.Some({Q(standardSecret)}))?
    plain.VerifyBytesAt(std.bytes.of_str(payload).view_of(),headers,{wt}i64,.Some({Q(standardSecret)}))?
    assert try {{let _=plain.UnwrapAt(payload,headers,{wt}i64)?;false}} catch {{WebhookVerifyFailure.MissingSecret=>true,other=>fail other}}
    assert try {{plain.VerifyAt(payload,headers,{wt}i64,.None)?;false}} catch {{WebhookVerifyFailure.MissingSecret=>true,other=>fail other}}
    assert try {{plain.VerifyAt(payload,headers,{wt}i64,.Some("invalid_secret"))?;false}} catch {{WebhookVerifyFailure.SignatureMismatch=>true,other=>fail other}}
    configured.VerifyAt(payload,headers,{wt+120}i64,.None,300)?
    assert try {{configured.VerifyAt(payload,WebhookParityHeaders("{wt-400}","v1,dummy_signature",{Q(wid)})?,{wt}i64)?;false}} catch {{WebhookVerifyFailure.TimestampTooOld=>true,other=>fail other}}
    assert try {{configured.VerifyAt(payload,WebhookParityHeaders("{wt+400}","v1,dummy_signature",{Q(wid)})?,{wt}i64)?;false}} catch {{WebhookVerifyFailure.TimestampTooNew=>true,other=>fail other}}
    assert try {{configured.VerifyAt(payload,WebhookParityHeaders("{wt-400}","v1,dummy_signature",{Q(wid)})?,{wt}i64,.None,600)?;false}} catch {{WebhookVerifyFailure.SignatureMismatch=>true,other=>fail other}}
    assert try {{configured.VerifyAt(payload,WebhookParityHeaders("{wt}","v1,dummy_signature",{Q(wid)})?,{wt}i64)?;false}} catch {{WebhookVerifyFailure.SignatureMismatch=>true,other=>fail other}}
    configured.VerifyAt(payload,WebhookParityHeaders("{wt}",{Q("v1,invalid_signature "+webhook["TEST_SIGNATURE"])},{Q(wid)})?,{wt}i64)?
    assert try {{configured.VerifyAt(payload,WebhookParityHeaders("{wt}","v1,invalid_signature1 v1,invalid_signature2",{Q(wid)})?,{wt}i64)?;false}} catch {{WebhookVerifyFailure.SignatureMismatch=>true,other=>fail other}}
}}''','']
    groups=[
        ("Webhook parity authenticated safety event type and tampered payload cases", [("safety.warning_issued","SafetyWarningIssued","evt_safety_test","case_test"),
         ("safety.deactivation_issued","SafetyDeactivationIssued","evt_safety_test","case_test")]),
        ("Webhook parity authenticated Agent environment lifecycle event variants", [("agent.environment.suspended","AgentEnvironmentSuspended","evt_agent_environment_test","ccarenv_test"),("agent.environment.expired","AgentEnvironmentExpired","evt_agent_environment_test","ccarenv_test")]),
    ]
    for name,cases in groups:
        lines += [f'test "{name}" {{',f'    let verifier=WebhookVerifier.New(.Some({Q(standardSecret)}))']
        for event,variant,eid,dataid in cases:
            p=json.dumps({"id":eid,"object":"event","created_at":wt,"type":event,"data":{"id":dataid}})
            sign="v1,"+Sign(p,str(wt),standardKey,wid)
            lines += ['    {',f'        let payload={Raw(p)}',f'        let headers=WebhookParityHeaders("{wt}",{Q(sign)},{Q(wid)})?',
                      f'        let envelope=verifier.UnwrapPreservedAt(payload,headers,{wt}i64)?',
                      f'        let .{variant} {{value}}=envelope.event else {{fail WebhookVerifyFailure.InvalidPayload}}',
                      f'        assert value.typeValue=={Q(event)} && value.data.id=={Q(dataid)}',
                      '        assert envelope.raw==std.json.Value.parse(payload)?']
            if event.startswith("safety."):
                tampered=p.replace("case_test","case_tampered")
                for bad in (tampered,"{"):
                    lines.append(f'        assert try {{let _=verifier.UnwrapTypedAt({Raw(bad)},headers,{wt}i64)?;false}} catch {{WebhookVerifyFailure.SignatureMismatch=>true,other=>fail other}}')
                lines.append(f'        assert try {{let _=verifier.UnwrapTypedAt(payload,headers,{wt}i64,.Some("wrong_safety_webhook_secret"))?;false}} catch {{WebhookVerifyFailure.SignatureMismatch=>true,other=>fail other}}')
            lines.append('    }')
        lines+=['}','']
    lines += ['test "Webhook parity every SIP event media-security omitted known and future cases" {',
              f'    let verifier=WebhookVerifier.New(.Some({Q(standardSecret)}))']
    for event in webhook["SIP_EVENT_TYPES"]:
        variant={"live.call.incoming":"LiveCallIncoming","live.transport.incoming":"LiveTransportIncoming","realtime.call.incoming":"RealtimeCallIncoming"}[event]
        for security in webhook["SIP_MEDIA_SECURITY_VALUES"]:
            keyName="call_id" if event=="realtime.call.incoming" else "session_id"
            data={keyName:"rtc_test" if keyName=="call_id" else "live_test","sip_headers":[{"name":"X-Test","value":"example"}]}
            if event=="live.transport.incoming":data["type"]="sip"
            if security is not None:data["sip_media_security"]=security
            p=json.dumps({"id":"evt_sip_test","object":"event","created_at":wt,"type":event,"data":data})
            sign="v1,"+Sign(p,str(wt),standardKey,wid)
            expected=".None" if security is None else ".Some("+Q(security)+")"
            lines += ['    {',f'        let payload={Raw(p)}',f'        let headers=WebhookParityHeaders("{wt}",{Q(sign)},{Q(wid)})?',
                      f'        let envelope=verifier.UnwrapPreservedAt(payload,headers,{wt}i64)?',
                      f'        let .{variant} {{value}}=envelope.event else {{fail WebhookVerifyFailure.InvalidPayload}}',
                      f'        assert value.typeValue=={Q(event)} && value.data.sipMediaSecurity=={expected}',
                      '        assert envelope.raw==std.json.Value.parse(payload)?','    }']
    lines += ['}','']
    return "\n".join(lines).rstrip()+"\n"

def Main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output",type=Path);mode.add_argument("--check",type=Path)
    args=p.parse_args();fixture=Render(args.source.resolve())
    if args.check:
        assert (args.check/Target).read_text()==fixture
    else:
        target=args.output/Target;target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():raise ValueError("Refusing to overwrite generated fixture")
        target.write_text(fixture,encoding="utf-8",newline="\n")
    print("Pinned synthetic webhook behavior fixture:",Target)

if __name__=="__main__":Main()
