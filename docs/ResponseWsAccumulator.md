# Bounded caller-fed Responses WebSocket accumulator

This is an explicit, separate **basic raw projection**, not the existing
strict SSE snapshot or a multiplexed WebSocket session. The caller supplies
already received JSON events; this state does not read, send, close,
reconnect, execute a tool or acquire a credential. Use one state per
logical lane/turn, reset deliberately, and retain the original events.

Observed output, content and annotation indices are nonnegative JSON
integers represented internally as bounded decimal digits and compared by
length then numeric digit order. No dense indexing or native u64/f64
rounding is used. Sparse indices and missing scaffolding are preserved:
a text/tool delta may create a projection without manufacturing an item
type, response output or final typed DTO. Returned snapshots are owned
values, detached from later updates/reset.

Basic lifecycle, full item and part replacement, output text/refusal,
function/custom/MCP argument/input deltas and done fields, matching
annotation and logprob metadata are supported in this candidate. Received
terminal response JSON is separate and exact: missing/null output retains
the provisional projection, an explicit list (including empty) replaces
it. A foreign lane/response, malformed consumed field, previous retired
identity or protocol error is not silently accepted as another turn.
Unknown events are ignored, not added to snapshots.

The accumulator has explicit finite event, node, index-digit, item, part,
annotation and cumulative input-byte bounds. Bounds can reject messages
that a Python unbounded projection accepts; event input and per-row
replacement/snapshot copies have finite cost but this is not a throughput
or memory-allocation certification. Protocol errors expose original raw
event only through explicit access; no SDK logging. This is not production
TLS, a socket connection/lane scheduler, HTTP/SSE normalization or a
general rich reasoning, code interpreter, shell, tool-state and
session/overflow implementation. Rich event families and source tests
requiring actual sync/async WebSocket session integration remain open.

The pinned source implementation is
[responses_websocket/_accumulator.py](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/lib/responses_websocket/_accumulator.py).
The pure sparse numeric fixture uses the pinned source's x86-64 Python
hash modulus times every ordinal 0 through 2047; exact terminal
missing/null/empty cases, invalid field preservation, detached snapshots,
raw detailed metadata and retired IDs are exercised separately. Actual
native gate and each applicable source assertion must be verified before
publication; no claim from the draft alone.
