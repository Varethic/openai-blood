# Explicit trusted WebSocket transport adapter

The existing native Realtime, Live, and Responses WebSocket helpers remain
available and unchanged. In addition, `TrustedSocketTransport` is an opt-in
Blood service boundary for applications that already have a separately
trusted, certificate-verifying WebSocket implementation.

`ConnectAdaptedSocket(config, endpoint, query, extraHeaders, options)` builds
the same endpoint-specific authenticated upgrade as the native SDK, validates
its WSS URL and headers, and invokes the caller's provided service.
`BuildSocketAdapterUpgrade` and `OpenSocketAdapterUpgrade` allow other
OpenAI-compatible providers to supply an explicitly constructed handshake.
Plans redact their debug/Show representation; use `.Headers()` only in the
authorized provider because it returns credential-bearing values. Neither
the SDK nor its fixture logs those values.

The SDK rejects insecure schemes, userinfo, fragments, known private
address literals, ambiguous decimal address spellings, localhost aliases,
duplicate or conflicting credential headers, forbidden WebSocket framing
headers, control characters and oversized plans. **A provider must still
validate DNS results and the actual peer**, perform TLS certificate and
hostname verification, enforce frame-size limits before allocation, and
consume its underlying connection on Close/Abort. The service is explicitly
trusted; this adapter does not add a TLS implementation or claim that an
arbitrary provider is trustworthy.

A provider owns an independent `SocketAdapterMint`. Its linear
`SocketAdapterHandle` carries issuer, slot and generation. Validate ownership
and current generation on every operation; only close/abort consumes it.
Never serialize handles or mint a new issuer to reuse an existing one.

The returned `AdaptedSocket` owns the handle. `.SendRaw`/`.ReceiveRaw`
preserve text and binary frames, `.SendEvent`/`.ReceiveEvent` check event
shape, duplicate keys, byte and nesting bounds, and preserve unknown JSON
fields. A malformed received event invalidates the socket; the caller must
close or abort it. Observe `.State()` and the close code. Use
`defer socket.Abort()` in scopes that do not explicitly consume it otherwise.

`SocketSendQueue.FlushAdapted` removes only confirmed writes, retains a
definitely-unsent frame, and returns an indeterminate write separately
for application reconciliation. `ReconnectAdaptedSocket` accepts only a
recoverable close code, uses bounded jitter/backoff and an explicit caller
decision callback, and stops immediately on certificate verification failure.
It never replays the previous connection's messages or disables verification.

The native tests use an entirely local service fixture with authenticated
upgrade observation, raw and JSON frames, known close state, handle
ownership, bounded failure, not-sent and ambiguous writes, and explicit
reconnection. They do not perform network access or exercise a production
TLS implementation.
