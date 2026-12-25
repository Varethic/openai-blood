# Explicit socket recovery receipts

`SocketRecoveryReceipt` owns a bounded snapshot of returned unsent raw
WebSocket frames. `Frames()` explicitly returns original text and binary
frames. `Messages()` is a separate text projection: strict UTF-8 binary
frames decode, opaque binary remains only in `Frames()`. Its default `Show`
redacts all content. `RedactedMetadata()` explicitly exposes serializable counts only. No
automatic reflection or JSON serialization of private frame storage is exposed.

`SocketReservedSendQueue.SealReceipt` terminally seals admission and
returns the ordered, unoffered tail, leaving an outstanding physical send
charged until its owner resolves the disposition. Indeterminate frames
remain separate and must never be automatically replayed. The caller may
explicitly reconnect a trusted adapter and submit a new set of authorized
frames; that operation changes neither frame opcode nor payload.

The synthetic tests are source-linked to pinned
`tests/test_websocket_raw_reconnect_wire.py`. They select the seven
reconnecting resource variants (stable/beta Responses share a physical
route), three raw payloads, abort return of the four original frames and
redacted diagnostics. They exercise an explicit trusted adapter and real
native task lane, not Python automatic recovery callbacks, mutable exception
list identity, concurrent reader/waiter handoffs or live WebSocket transport.
