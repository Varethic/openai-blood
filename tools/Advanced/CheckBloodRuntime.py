#!/usr/bin/env python3
"""Compare Blood/runtime API signatures used by the advanced SDK; no network or credentials."""
import argparse
import json
from pathlib import Path
import subprocess

# Includes methods invoked via inferred Blood receiver types, not just literal tokens.
# Revisit these groups when adding/deleting dependencies. It is not an inventory of all Blood.
Groups = {
    "HTTP request and streaming lifecycle": (
        ["src/Resources/Advanced/PreparedCall.blood", "src/Resources/Advanced/PreparedBridge.blood"],
        "http.Client http.Client.execute http.Client.open http.Client.read_body http.Client.close_body_quiet http.OpenedResponse.into_parts http.OpenedResponse.close http.ClientHeaders.get http.ClientHeaders.append http.SseParser.new http.SseParser.step http.ClientResponse.text http.ClientResponse.json http.ClientRequest.with_timeout http.ClientRequest.with_max_response_bytes"),
    "Realtime, Live and Responses WebSockets": (
        ["src/Resources/Advanced/Sockets.blood", "src/Resources/Advanced/Socket", "src/Resources/Advanced/SocketLifecycle.blood"],
        "http.WsConn http.WsConn.connect http.WsConn.next_event http.WsConn.send_text http.WsConn.send_binary http.WsConn.close http.WsConn.abort http.WsClose.normal http.WsClosed http.WsEvent http.WsMessage std.sys.Random.bytes std.sys.Clock.sleep http.WsDialConfig http.HostLookup std.sys.TlsRoots std.sys.Net std.sys.Poll std.sys.Random"),
    "Request and response models, unions and JSON": (
        ["src/Models/Advanced/Schema", "src/Models/Advanced/Choices", "src/Models/Advanced/Variants", "src/Models/Advanced/Common.blood"],
        "std.json.Value std.json.Value.parse std.json.Value.get std.json.Value.get_view std.json.Value.encode std.json.decode std.json.encode std.Json std.NotFound std.json.Bad"),
    "Webhook verification and event dispatch": (
        ["src/Resources/Advanced/WebhookVerification.blood", "src/Resources/Advanced/TypedEvents.blood"],
        "std.crypto.HmacSha256.new std.crypto.HmacSha256.update std.crypto.HmacSha256.finish std.crypto.ct_eq std.enc.base64_decode_vec std.enc.base64_str std.mem.volatile_zero_slice std.num.parse_u64 std.sys.Clock.wall std.text.split_whitespace"),
    "Session event streaming and polling": (
        ["src/Resources/Advanced/AgentTurns.blood", "src/Resources/Advanced/RunPolling.blood", "src/Resources/Advanced/AgentResults.blood"],
        "http.SseParser.step http.Client.read_body http.Client.close_body_quiet http.OpenedResponse.close std.sys.Clock.sleep std.sys.Clock.wall std.json.Value.parse std.json.decode std.num.min std.Map.get std.Map.insert std.Map.entries std.Vec.sort_by"),
    "Pinned directory snapshots": (
        ["src/Resources/Advanced/AgentDirectory.blood", "tools/Advanced/VerifyDirectory.py"],
        "std.os.Libc std.os.DirFd std.os.DirFd.open_dir_nofollow std.os.DirFd.open_dir_at_nofollow std.os.DirFd.fstatat std.os.DirFd.open_at_bytes std.os.DirFd.close_quiet std.os.DirCursor.new std.os.DirCursor.next std.os.RawDirent std.os.AT_SYMLINK_NOFOLLOW std.os.O_RDONLY std.os.O_NONBLOCK std.os.O_CLOEXEC std.os.o_nofollow std.sys.stat_meta std.sys.stat_nlink std.sys.Fs.stat std.sys.Fs.stat_fd std.sys.Stat.file_id std.os.Fd.borrow std.Vec.read_from_borrowed_fd_upto std.os.close_quiet std.bytes.Bytes.new std.text.from_utf8_slice"),
}
def collect(compiler, sdk):
    symbols=sorted({n for _, (_, group) in Groups.items() for n in group.split()})
    res=subprocess.run([compiler, "--json", "show", "--sig", *symbols], cwd=sdk, capture_output=True, text=True)
    try:
        report=json.loads(res.stdout)
    except (ValueError, OSError) as e:
        raise SystemExit("Blood could not describe this checkout; run blood check first.") from e
    found={x["name"]: {"signature":" ".join(x["text"].split()), "definitionHash":x["hash"]} for x in report.get("items", [])}
    version=subprocess.check_output([compiler, "-V"], cwd=sdk, text=True).strip()
    return {"format":1,"compiler":version,"symbols":{n:found.get(n) for n in symbols},
            "areas":{name:{"files":paths,"symbols":syms.split()} for name,(paths,syms) in Groups.items()}}
def compare(before, after):
    changes=[]
    for name in sorted(before['symbols'].keys() | after['symbols'].keys()):
        old=before['symbols'].get(name);new=after['symbols'].get(name)
        if old==new: continue
        if old is None: tag='newly resolved'
        elif new is None: tag='removed or unresolvable'
        elif old['signature']!=new['signature']:tag='signature changed'
        else:tag='definition changed (signature unchanged)'
        areas={g for matrix in (before,after) for g,x in matrix['areas'].items() if name in x['symbols']}
        files=sorted({p for matrix in (before,after) for g,x in matrix['areas'].items() if g in areas for p in x['files']})
        changes.append({"symbol":name,"change":tag,"before":old,"after":new,"areas":sorted(areas),"review":files})
    return changes
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blood",default="blood")
    parser.add_argument("--sdk",type=Path,default=Path(__file__).resolve().parents[2])
    parser.add_argument("--baseline",type=Path,default=Path(__file__).with_name("RuntimeBaseline.json"))
    parser.add_argument("--capture",type=Path,help="Write a new candidate baseline; existing files are never overwritten")
    parser.add_argument("--json",action="store_true",help="Output machine-readable changes")
    args=parser.parse_args()
    actual=collect(args.blood,args.sdk.resolve())
    if args.capture:
        with args.capture.open("x",encoding="utf-8") as f:
            json.dump(actual,f,indent=2,ensure_ascii=False); f.write("\n")
        print(f"Captured {len(actual['symbols'])} symbols for {actual['compiler']}")
        return
    base=json.loads(args.baseline.read_text())
    changes=compare(base,actual)
    if args.json:
        print(json.dumps({"baselineCompiler":base["compiler"],"candidateCompiler":actual["compiler"],"changes":changes},indent=2))
    else:
        print(f"{base['compiler']} -> {actual['compiler']}: {len(changes)} change(s), {len(actual['symbols'])} symbols checked")
        for row in changes:
            print(row["symbol"]+": "+row["change"]+"; review "+", ".join(row["review"]))
    if changes: raise SystemExit(1)
if __name__=="__main__":
    main()
