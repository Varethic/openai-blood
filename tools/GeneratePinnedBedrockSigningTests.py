"""Render exact public synthetic upstream Bedrock SigV4 vectors, without network."""
from pathlib import Path
import argparse,base64,datetime,hashlib,json,tarfile

Pin="3e432ed070623e8b2ea7e131d06b297ca0d36b73"
ArchiveSha="8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949"
CasesPath="tests/fixtures/bedrock_auth/v1/cases.json"
SharedPath="tests/fixtures/bedrock/v1/sigv4.json"
def Read(archive):
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==ArchiveSha
    with tarfile.open(archive,"r:gz") as t:
        def exact(path):
            p=t.getmember("openai-python-"+Pin+"/"+path);assert p.isfile()
            return json.loads(t.extractfile(p).read())
        return exact(CasesPath),exact(SharedPath)
def Str(x):return json.dumps(x,ensure_ascii=False)
def Option(x):return ".None" if x is None else ".Some("+Str(x)+")"
def Date(value):return datetime.datetime.fromisoformat(value.replace("Z","+00:00")).strftime("%Y%m%dT%H%M%SZ")
def Case(name,region,service,credentials,request,body,date,payload,canonical,auth,session):
    from urllib.parse import urlsplit
    url=request["url"];parsed=urlsplit(url)
    assert parsed.scheme=="https" and parsed.hostname and parsed.netloc==parsed.hostname and service=="bedrock-mantle"
    assert request["method"]=="POST" and hashlib.sha256(body).hexdigest()==payload
    assert len(credentials[0])>0 and len(credentials[1])>0
    assert not parsed.username and not parsed.password
    headerRows="".join(f"        req=req.with_header({Str(k)},{Str(v)})?\n" for k,v in request["headers"].items())
    if "content-length" in request["headers"]:assert request["headers"]["content-length"]==str(len(body))
    return f'''    {{
        let body:Vec<u8>=[{",".join(str(x) for x in body)}]
        let req=http.ClientRequest.new(.Post,{Str(url)}).with_bytes_body(body)
{headerRows}        let scope=BedrockSigningScope {{origin:{Str(parsed.scheme+"://"+parsed.netloc)},awsRegion:{Str(region)},endpoint:.Mantle,service:{Str(service)}}}
        let credentials=BedrockAwsCredentials {{accessKeyId:{Str(credentials[0])},secretAccessKey:{Str(credentials[1])},sessionToken:{Option(session)}}}
        AssertPinnedBedrockSigning(req,scope,credentials,{Str(date)},{Str(payload)},{Str(canonical)},{Str(auth)},{Option(session)})?
    }}
'''
def Main():
    p=argparse.ArgumentParser();p.add_argument("--archive",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    cases,shared=Read(a.archive)
    synth=[]
    req=shared["request"];cred=shared["credentials"];expected=shared["expected"];from urllib.parse import urlsplit
    sharedReq={"url":req["url"],"method":req["method"],"headers":{"content-type":req["contentType"],"host":urlsplit(req["url"]).hostname}}
    synth.append(Case("shared",shared["region"],shared["service"],(cred["accessKeyId"],cred["secretAccessKey"]),sharedReq,req["body"].encode(),Date(shared["signingDate"]),expected["payloadHash"],expected["canonicalRequestHash"],expected["authorization"],cred["sessionToken"]))
    for case in cases["cases"]:
        if case["kind"]!="sigv4":continue
        g=case["given"];c=g["credentials"];expected=case["expected"];headers=expected["headers"]
        synth.append(Case(case["id"],g["signing"]["region"],g["signing"]["service"],(c["access_key_id"],c["secret_access_key"]),g["request"],base64.b64decode(g["request"]["body_base64"],validate=True),Date(g["signing"]["timestamp"]),expected["payload_sha256"],expected["canonical_request_sha256"],headers["authorization"],c.get("session_token")))
        assert headers["x-amz-date"]==Date(g["signing"]["timestamp"]) and headers["x-amz-content-sha256"]==expected["payload_sha256"] and headers.get("x-amz-security-token")==c.get("session_token")
    assert len(synth)==3
    text='''namespace openai

// Exact public synthetic upstream fixture credentials, not real credentials.
priv fn AssertPinnedBedrockSigning(req:http.ClientRequest,scope:BedrockSigningScope,credentials:BedrockAwsCredentials,date:str,expectedPayload:str,expectedCanonical:str,expectedAuth:str,expectedSession:Option<str>) fails {SdkError} {
    let signed=SignBedrockRequest(req,scope,credentials,date)?
    assert signed.contentSha256==expectedPayload && signed.amzDate==date && signed.authorization==expectedAuth && signed.sessionToken==expectedSession
    let payload=BedrockPayloadHash(req.body)
    let (canonicalHeaders,signedNames)=AwsCanonicalHeaders(req,scope,date,payload,credentials.sessionToken)?
    let parsed=try {http.parse_url(req.url)?} catch {_=>fail SdkError.InvalidRequest}
    let canonical="${http.method_name(req.method)}\\n${AwsCanonicalPath(parsed.target)?}\\n\\n$canonicalHeaders\\n$signedNames\\n$payload"
    assert std.enc.hex_str(std.crypto.sha256(std.bytes.of_str(canonical)))==expectedCanonical
    assert "$credentials"=="AWS credentials ([redacted])" && "$signed"=="Bedrock signature ([redacted])"
}
test "PinnedBedrockAllThreePublicSyntheticSigV4VectorsExactPayloadCanonicalHashAndAuthorization" {
'''+''.join(synth)+'''}

test "PinnedBedrockExplicitBufferedContentLengthSignedOnlyWhenExactAndUnambiguous" {
    let scope=BedrockSigningScope {origin:"https://bedrock-mantle.us-east-1.api.aws",awsRegion:"us-east-1",endpoint:.Mantle,service:"bedrock-mantle"}
    let creds=BedrockAwsCredentials {accessKeyId:"FixtureAccess",secretAccessKey:"synthetic-fixture-only"}
    let req=http.ClientRequest.post("https://bedrock-mantle.us-east-1.api.aws/openai/v1/responses").with_bytes_body([0u8,255u8,65u8])
    let date="20260615T010203Z"
    let signed=SignBedrockRequest(req.clone().with_header("Content-Length","3")?,scope,creds,date)?
    assert signed.authorization.contains("content-length;") && signed.contentSha256==BedrockPayloadHash(req.body)
    for value in ["2","4","03","3, 3"] {assert (try SignBedrockRequest(req.clone().with_header("Content-Length",value)?,scope,creds,date)) is .Err(SdkError.InvalidRequest)}
    let duplicate=req.clone();duplicate.headers.append("Content-Length","3")?;duplicate.headers.append("Content-Length","3")?
    assert (try SignBedrockRequest(duplicate,scope,creds,date)) is .Err(.InvalidRequest)
    for bad in ["Content_Length","X_Amz_Date","Transfer-Encoding","API_KEY","X_API_KEY","PROXY_AUTHORIZATION"] {
        let request=req.clone().with_header(bad,"3")?
        assert (try SignBedrockRequest(request,scope,creds,date)) is .Err(.InvalidRequest)
    }
    let host=req.clone();host.headers.append("Host","bedrock-mantle.us-east-1.api.aws")?;host.headers.append("Host","bedrock-mantle.us-east-1.api.aws")?
    assert (try SignBedrockRequest(host,scope,creds,date)) is .Err(.InvalidRequest)
}
'''
    a.output.write_text(text,encoding="utf-8",newline="\n")
    print("Three exact public synthetic signature vectors")
if __name__=="__main__":Main()
