# Typed Responses event and detailed response models

The pinned [stable stream event union](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/responses/response_stream_event.py)
and [beta stream event union](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/beta/beta_response_stream_event.py)
each contain 59 event discriminants at the recorded upstream commit.
This extension provides a separately named typed Blood decoder for every stable
and beta SSE union member, generated from the public schema's class names,
field annotations and literal discriminants.

`IdentifyResponseEvent(wireType)` returns an optional
`DetailedResponseEventKind` spanning the entire pinned SSE discriminant
catalog. The regular streaming envelope preserves the dynamic payload of
unknown future events independently of this fixed catalog.

For example, use `DecodeResponseTextDoneEvent(event)` for
`response.output_text.done`, `DecodeResponseMcpCallArgumentsDeltaEvent(event)`
for MCP arguments, `DecodeResponseCompletedEvent(event)` for completion,
and the corresponding `DecodeBetaResponse…Event(event)` functions for
beta payloads including their optional agent data. Typed decoders reject
events with the wrong discriminator. WebSocket-only event wrappers are
not part of this SSE catalog.

Static models retain all top-level annotated fields for the respective
union members. The nested polymorphic payloads and unfamiliar subtypes
use `std.json.Value` instead of guessed or lossy enums. Literal
discriminators are checked by the per-type decoders. Other literal fields
are represented as strings for forward compatibility. Optional values use
Blood's `Option`. The original dynamic event remains available to retain
unrecognized fields. These are not one-for-one generated Python classes
for every nested subtype, and the SDK makes no assertion about live
server support for every schema.

## Detailed response and request views

`DecodeDetailedResponse(body)` returns a `DetailedResponseEnvelope` with
both an extended typed `DetailedResponse` and the complete JSON payload.
The typed model covers top-level fields from the pinned response class,
including creation/completion timestamps, conversation, tool choice,
tool use, token details, reasoning, cache options, and error/incomplete
details. Output items remain dynamic to support every polymorphic variant.
The earlier lightweight `Response` and `CreateResponse` remain unchanged.

`CreateDetailedResponse`, `RetrieveDetailedResponse`, and
`CancelDetailedResponse` call the same REST endpoints and return the
extended envelope. A response-bearing streaming event has the
`GetDetailedResponse()` accessor.

`ResponseCompactParams` and `ResponseInputTokenCountParams` provide
typed top-level parameter encoders for compact and token-count operations.
Call `CompactResponseWithParams`, `CountResponseInputTokensWithParams`,
or the corresponding beta functions. Complex evolving nested options and
polymorphic input are dynamic JSON. Raw body methods remain available for
additional or explicit-null fields that the typed form cannot express.

## Offline verification

Each stable/beta SSE event has an independent native fixture checking its
wire discriminant and decoded sequence number. Newly generated types also
round-trip every synthetic top-level annotated field through Blood's JSON
codec. Fixtures for nested JSON values exercise preservation, not the
entire nested schema or live service. Additional tests reject mismatched
event types and missing required fields, retain beta agent payloads and
check extended request/response wrappers via mocked HTTP routes.

No credentials, live network API calls, or production TLS verification
are required or claimed by these tests.
