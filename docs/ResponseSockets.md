# Persistent Responses WebSockets

The pinned upstream SDK exposes a persistent WebSocket in both
[Responses](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/resources/responses/responses.py)
and [beta Responses](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/resources/beta/responses/responses.py).
Both append the same `/responses` path to their WebSocket base at this pin.

`ConnectResponsesSocket(config, query, headers)` dials the real native
Blood WebSocket transport used for the SDK's other socket resources.
It uses the configured HTTPS API origin converted to WSS, bearer
authentication, the shared header/query validation and standard TLS roots.
No plaintext fallback is enabled. `BuildResponsesSocketHandshake` is
available for inspecting the target and for deterministic offline tests.
Use `CloseSocket(move conn)` to release a connection on all paths.

## Client events

Prepare a typed event with `EncodeResponseSocketClientEvent(event, dialect)`,
where dialect is `.Stable` or `.Beta`; then use
`SendResponsesSocketEvent(mut conn, payload, dialect, deadline)`.
The validator enforces a known request event discriminator, required
identifiers, and basic input shapes without guessing nested tool schemas.

| Operation | Event model |
| --- | --- |
| Create response | `ResponseSocketCreate` |
| Steer continuation | `ResponseSteerEvent`, `BetaResponseSteerEvent` |
| Inject input (beta only) | `BetaResponseInjectEvent` |
| Create audio content buffer | `ResponseContentPartBufferCreateEvent` / beta equivalent |
| Append encoded content | `ResponseContentPartBufferAppendEvent` / beta equivalent |
| Delete buffer | `ResponseContentPartBufferDeleteEvent` / beta equivalent |

The response create event flattens the same `ResponseCreateParams` fields
as the REST request, plus the WebSocket-only optional stream ID and
generation flag. The multi-agent option is only accepted for the beta
dialect. Steering input accepts a nonempty text string or nonempty list
of JSON items; buffer content and beta injection items remain dynamic JSON.
For an audio buffer append, supply the already base64-encoded string.
For additional future request kinds, the generic socket transport exposes
raw JSON sending; the Responses-specific validator deliberately rejects
unknown client events.

The SDK does not automatically resend an accepted steer, replay a response,
or execute tools. Callers must handle protocol state and error events
according to their application's semantics.

## Receiving server events

`ReceiveResponsesSocketEvent(mut conn, deadline)` waits through the shared
socket transport and returns an optional `ResponseSocketEvent`. The envelope
retains the original event type, sequence number (when present), complete
dynamic JSON and optional stream ID. `IdentifyResponseSocketEvent` distinguishes
the pinned SSE-derived event types and socket-specific steering, injection,
buffer and error events, while preserving unknown server payloads.

The [stable server event union](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/responses/responses_server_event.py)
has 65 variants, and the [beta server event union](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/beta/beta_responses_server_event.py)
has 67. All have a typed top-level model and corresponding
`Decode...(...)` function. For example:
`DecodeResponseTextWsDelta(socketEvent)`,
`DecodeResponseSteerAcceptedEvent(socketEvent)`,
`DecodeResponseContentPartBufferCreatedEvent(socketEvent)`,
and `DecodeBetaResponseInjectFailedEvent(socketEvent)`.
Nested evolving union fields use `std.json.Value`. Unknown payloads are
preserved in the original socket envelope. Static event wrappers reject an
incorrect wire discriminator.

## Verification and limits

Offline tests cover stable and beta request event encoding, WSS URL/header
validation, a real sans-I/O HTTP upgrade and masked outbound WebSocket frame,
inbound frame parsing, stream ID preservation, every stable/beta server
event's top-level field encoding/decoding, and invalid event rejection.
Connect/send/receive use the actual shared Blood transport and compile;
live API WebSocket and TLS behavior are not verified. These functions do
not implement the Python client's context manager, automatic reconnect,
replay queue, or async iterator. Native Blood TLS remains experimental
and unaudited; this is not production-ready transport.
