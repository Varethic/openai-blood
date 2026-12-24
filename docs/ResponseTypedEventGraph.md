# Native stable and beta Responses events

[ResponseTypedEvents.json](ResponseTypedEvents.json) maps the five final
previously unreconciled pinned API-index event references to native
Blood unions: `BetaResponseStreamEvent`, `BetaResponsesClientEvent`,
`BetaResponsesServerEvent`, `ResponsesClientEvent`, and
`ResponsesServerEvent`. It also upgrades the two previous group-based
WebSocket input item alternatives and the stable response stream event
union.

The graph contains 411 newly emitted native records, literal enums,
structural/tagged unions and transparent codecs, 109 documented
compatible nested aliases, and no unresolved annotation fallbacks. It
reuses previously emitted tool, content, context and response models.
The stable and beta SSE unions contain 59 alternatives each; stable
and beta WebSocket client events contain five and six alternatives,
respectively, and their server event unions contain 65 and 67
alternatives. Stable and beta WebSocket input item unions have seven
alternatives each. These counts are enum arms, not distinct endpoint
or public-type-count claims.

~~~blood
let event = std.json.decode<openai.ResponseTypedResponsesClientEvent>(
    r#"{"type":"content_part_buffer.delete","buffer_id":"buffer_fixture"}"#
)?
let payload = openai.EncodeTypedResponseValue(event)?
openai.ValidateResponseSocketClientEvent(payload, .Stable)?
~~~

A full native envelope can also be decoded from the preserved raw
payload of an existing SSE or WebSocket event using
`DecodeTypedResponseValue<T>`. These types preserve nested declared
wire fields, validate discriminators, required fields, and request
presence semantics, and share the Context graph's explicit ambiguity
policy. Unknown future closed-union arms fail native decoding; use the
existing raw SSE/WebSocket APIs to preserve them unchanged. The SDK
never runs tools or local actions just by receiving an event.

## Regeneration and verification

~~~sh
python tools/GenerateTypedResponses.py --archive /path/to/pinned.tar.gz --roots tools/ResponseTypedEventsRoots.json --previous docs/ResponseTypedEnvironment.json --previous docs/ResponseTypedContent.json --previous docs/ResponseTypedTools.json --previous docs/ResponseTypedContext.json --output /path/to/new-directory --label Events --reuse-literals --score-ambiguous --deduplicate --semantic-deduplicate
~~~

The 801 generated native fixture tests use 17 bounded shards, with no
more than 48 tests per shard. They exercise all emitted scalar and
record codecs, required/nullable/presence distinctions, closed literal
rejection, event discriminator selection, nested wire roundtrips and
stable re-encoding. No live network request or secret is used.
