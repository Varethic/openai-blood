#!/usr/bin/env python3
"""Opt-in synthetic localhost TLS/WSS smoke; never accesses real credentials."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import socketserver
import ssl
import struct
import subprocess
import tempfile
import threading
from pathlib import Path
import shutil


def MakeCertificate(folder: Path) -> None:
    # Fresh one-day fixture CA and leaf, confined to temporary directory.
    # Private keys are not logged, copied into SDK code, or trusted by the OS.
    cmds = [
        ["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1",
         "-nodes", "-subj", "/CN=Blood local fixture CA", "-days", "1", "-keyout", "ca.key",
         "-out", "ca.pem", "-addext", "basicConstraints=critical,CA:TRUE", "-addext", "keyUsage=critical,keyCertSign,cRLSign"],
        ["openssl", "req", "-new", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1",
         "-nodes", "-subj", "/CN=sdk.fixture.test", "-keyout", "leaf.key", "-out", "leaf.csr"],
        ["openssl", "x509", "-req", "-in", "leaf.csr", "-CA", "ca.pem", "-CAkey", "ca.key",
         "-CAcreateserial", "-days", "1", "-out", "leaf.pem", "-extfile", "leaf.ext"],
    ]
    (folder / "leaf.ext").write_text("subjectAltName=DNS:sdk.fixture.test\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\n")
    for cmd in cmds:
        subprocess.run(cmd, cwd=folder, check=True, capture_output=True, timeout=20)


def ExactRead(sock: ssl.SSLSocket, count: int) -> bytes:
    buf = bytearray()
    while len(buf) < count:
        item = sock.recv(count - len(buf))
        if not item:
            raise EOFError("short local fixture frame")
        buf.extend(item)
    return bytes(buf)


def ReadFrame(sock: ssl.SSLSocket) -> tuple[int, bytes]:
    first, second = ExactRead(sock, 2)
    if not first & 128 or not second & 128:
        raise ValueError("expected a final masked client frame")
    size = second & 127
    if size == 126:
        size = struct.unpack("!H", ExactRead(sock, 2))[0]
    elif size == 127:
        size = struct.unpack("!Q", ExactRead(sock, 8))[0]
    if size > 4096:
        raise ValueError("fixture frame exceeded limit")
    mask = ExactRead(sock, 4)
    payload = ExactRead(sock, size)
    return first & 15, bytes(b ^ mask[i % 4] for i, b in enumerate(payload))


class LocalServer(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = False


def Main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--blood", default="blood")
    args = parser.parse_args()
    sdk = args.sdk.resolve()
    with tempfile.TemporaryDirectory(prefix="BloodSdkLoopback") as tmp:
        folder = Path(tmp)
        MakeCertificate(folder)
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.minimum_version = ssl.TLSVersion.TLSv1_3
        tls.maximum_version = ssl.TLSVersion.TLSv1_3
        tls.set_alpn_protocols(["http/1.1"])
        tls.load_cert_chain(folder / "leaf.pem", folder / "leaf.key")
        lock = threading.Lock()
        traces: list[str] = []
        problems: list[str] = []

        class Handler(socketserver.BaseRequestHandler):
            def handle(self) -> None:
                self.request.settimeout(6)
                try:
                    sock = tls.wrap_socket(self.request, server_side=True)
                except (ssl.SSLError, OSError):
                    # Invalid hostname/untrusted CA may abort before HTTP bytes.
                    return
                try:
                    head = bytearray()
                    while not head.endswith(b"\r\n\r\n"):
                        b = sock.recv(1)
                        if not b:
                            return
                        head.extend(b)
                        if len(head) > 16384:
                            raise ValueError("oversized fixture HTTP head")
                    lines = bytes(head).decode("ascii").split("\r\n")
                    method, target, _ = lines[0].split(" ")
                    headers = dict(tuple(x.split(": ", 1)) for x in lines[1:] if x)
                    headers = {k.lower(): v for k, v in headers.items()}
                    if method != "GET" or headers.get("authorization") != "Bearer fixture-only":
                        raise ValueError("unexpected fixture method or synthetic authorization")
                    if headers.get("host") != f"sdk.fixture.test:{server.server_address[1]}":
                        raise ValueError("incorrect localhost fixture Host")
                    if target == "/v1/models?filter=a%20b":
                        with lock:
                            traces.append("HTTPS")
                        body = b'{"object":"list","data":[]}'
                        sock.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nX-Request-ID: fixture-local\r\n"
                                     + f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode() + body)
                    elif target == "/v1/realtime?model=fixture-model":
                        if headers.get("upgrade", "").lower() != "websocket" or headers.get("openai-beta") != "realtime=v1":
                            raise ValueError("incorrect SDK websocket upgrade plan")
                        accept = base64.b64encode(hashlib.sha1((headers["sec-websocket-key"] + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest())
                        sock.sendall(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + accept + b"\r\n\r\n")
                        message = b'{"type":"session.created"}'
                        sock.sendall(bytes([129, len(message)]) + message)
                        if ReadFrame(sock) != (1, b'{"type":"fixture.reply"}'):
                            raise ValueError("wrong native masked frame")
                        opcode, close = ReadFrame(sock)
                        if opcode != 8 or len(close) > 125:
                            raise ValueError("missing client close")
                        sock.sendall(bytes([136, len(close)]) + close)
                        with lock:
                            traces.append("WSS")
                    elif target.startswith("/v1/responses?probe="):
                        probe = target.removeprefix("/v1/responses?probe=")
                        if headers.get("upgrade", "").lower() != "websocket" or not headers.get("sec-websocket-key"):
                            raise ValueError("incorrect diagnostic upgrade")
                        if probe not in ("400", "401", "403", "404", "409", "418", "422", "429", "500", "502", "504", "302", "malformed"):
                            raise ValueError("unexpected diagnostic probe")
                        with lock:
                            traces.append("WSSReject:" + probe)
                        if probe == "malformed":
                            sock.sendall(b"HTTP/1.1 101 Switching Protocols\r\nConnection: close\r\n\r\n")
                        else:
                            # The native runtime exposes status, not this response body
                            # or headers. Do not assert the unavailable information.
                            body = b'{"error":{"message":"synthetic unavailable"}}'
                            extra = b"Location: /forbidden-redirect\r\n" if probe == "302" else b""
                            sock.sendall(f"HTTP/1.1 {probe} Fixture rejection\r\nX-Request-Id: local-rejection\r\n".encode()
                                         + extra + f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode() + body)
                    else:
                        raise ValueError("unexpected destination")
                except (ValueError, EOFError, OSError, KeyError) as exc:
                    with lock:
                        problems.append(type(exc).__name__)
                finally:
                    sock.close()

        with LocalServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                work = folder / "sdk"
                work.mkdir()
                shutil.copytree(sdk / "src", work / "src")
                (work / "tests").mkdir()
                for name in ("package.blood", "package.lock", "workspace.blood"):
                    shutil.copy2(sdk / name, work / name)
                # Reuse only the already materialized locked package trees;
                # the frozen offline fetch verifies all four exact digests.
                packages = sdk / ".blood/pkgs"
                if not packages.is_dir() or packages.is_symlink():
                    raise ValueError("Fetch verified locked SDK dependencies first")
                shutil.copytree(packages, work / ".blood/pkgs", symlinks=False)
                fixture = (sdk / "tools/Fixtures/LoopbackTransport.blood.in").read_text()
                fixture = fixture.replace("__CERT__", json.dumps((folder / "ca.pem").read_text())).replace("__PORT__", str(server.server_address[1]))
                (work / "tests/LoopbackTransport.blood").write_text(fixture)
                subprocess.run([args.blood, "--frozen", "pkg", "fetch", "--offline"], cwd=work, check=True, timeout=60)
                if (work / "package.lock").read_bytes() != (sdk / "package.lock").read_bytes():
                    raise ValueError("Loopback frozen lock changed")
                subprocess.run([args.blood, "check"], cwd=work, check=True, timeout=180)
                report = subprocess.run([args.blood, "--json", "test", "--engine", "native", "-k", "LoopbackNative"],
                                        cwd=work, capture_output=True, text=True, timeout=240)
                result = json.loads(report.stdout)
                expected = {
                    "openai.LoopbackNativeHttpsTrustedHostnameAndOwnedBody",
                    "openai.LoopbackNativeHttpsRejectsWrongHostnameAndUntrustedRoot",
                    "openai.LoopbackNativeWssPreparedHandshakeTypedEventAndMaskedReply",
                    "openai.LoopbackNativeWssRejectsWrongHostnameBeforeUpgrade",
                    "openai.LoopbackNativeWssDetailedExactRejectedStatusesAndNoRedirect",
                    "openai.LoopbackNativeWssDetailedMalformedHandshakeAndWrongHostnameRedacted",
                }
                choices = result.get("choices", [])
                actual = {choice["name"] for choice in choices}
                if (report.returncode != 0 or result.get("ok") is not True or actual != expected
                        or len(choices) != 6 or result.get("passed") != 6 or result.get("executed") != 6
                        or any(result.get(k, 0) for k in ("refused", "skipped", "failed", "cached"))
                        or any(choice.get("engine") != "native" for choice in choices)):
                    # All inputs are synthetic; report only the fixture result metadata.
                    print(json.dumps(result, indent=2))
                    raise SystemExit("Local native test gate failed or had omitted tests")
                print("Fresh exact loopback native test choices: 6/6; zero skip/refusal/cache/failure")
            finally:
                server.shutdown()
                thread.join(timeout=10)
            expected_traces = ["HTTPS", "HTTPS", "WSS"] + [
                "WSSReject:" + probe for probe in
                ("400", "401", "403", "404", "409", "418", "422", "429", "500", "502", "504", "302", "malformed")
            ]
            if problems or sorted(traces) != sorted(expected_traces):
                raise SystemExit(f"Loopback server evidence mismatch: valid application requests {traces}; error categories {problems}")
            print("Verified 6 native loopback HTTPS/WSS scenarios and exactly 16 valid synthetic application requests: 3 initial success flows and 13 upgrade rejections; invalid peers never dispatched HTTP.")
            print("Ephemeral local certificates only; not mTLS, live provider, or production crypto assurance.")


if __name__ == "__main__":
    Main()
