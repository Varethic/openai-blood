# Synthetic local native HTTPS/WSS verification

This opt-in fixture tests the pinned Blood 0.0.21 native HTTP and WebSocket
transport on localhost. It is not included in ordinary offline stub tests,
does not contact service providers, and does not certify production TLS.

Run with the exact installed compiler and four checksum-verified locked
dependencies available locally, Python 3 and OpenSSL on PATH:

```sh
python tools/VerifyLoopbackTransport.py --blood blood
```

The verifier creates an isolated source-only SDK workspace and a one-day
synthetic CA/leaf pair in a temporary directory, never modifying operating
system trust. Only the public generated CA certificate is included in the
temporary Blood fixture. A Python standard-library server binds an ephemeral
127.0.0.1 port with TLS 1.3 and accepts only expected synthetic SDK paths and
fixture-only Authorization. A dedicated name resolver returns loopback only
for the two fixture hostnames. Private IP permission is enabled only for the
isolated test HTTP reactor and native WSS dialer; the SDK's real transport
policy remains fail-closed.

The four compiler-native tests verify:

1. Valid certificate/hostname: actual SDK prepared HTTPS buffered response
   and incremental owned body handle, request ID, exact query encoding, close.
2. Wrong HTTPS hostname and unknown CA: transport failure with zero
   application request dispatch.
3. Valid WSS: the SDK constructs its beta Realtime handshake, then the local
   native Blood socket dials using the explicit test-only private-IP policy.
   The server checks authorization and the Beta header, supplies a typed
   event, checks the masked client frame and consumes the close handshake.
4. Wrong WSS hostname: failure before application upgrade.

The separate server asserts exactly two valid HTTPS application requests and
one valid WSS upgrade. The verifier requires four unique expected native test
choices, all freshly executed, plus zero failures/skips/refusals/cache hits.
The first Linux Blood 0.0.21 / Clang 19.1.7 local run passed 4/4. Hostname and
CA rejection in one synthetic local setup do not establish complete
certificate-chain/security validation, client-certificate mTLS, production
cryptographic safety, cross-platform WSS behavior, or live provider service
compatibility. Never use real credentials with unaudited native TLS.
