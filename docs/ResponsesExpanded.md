# Responses expansion

This offline-tested extension adds REST operation coverage for the Responses API
and the beta variants listed by the pinned upstream Python SDK:

- [Responses API methods](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/resources/responses/api.md)
- [Beta Responses methods](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/api.md#responses)

The existing text-only `CreateResponse` is unchanged. All functions live in
`openai` and use the same `SdkConfig`, `SdkError`, and injected
`http.Client` effect. No real network request is needed for tests.

## REST operations

| API operation | Blood functions |
| --- | --- |
| Create | `CreateResponseWithParams`, `CreateResponseRaw` |
| Retrieve | `RetrieveResponse`, `RetrieveResponseRaw` |
| Delete | `DeleteResponse` |
| Cancel | `CancelResponse`, `CancelResponseRaw` |
| Compact | `CompactResponse` |
| List input items | `ListResponseInputItems` |
| Count input tokens | `CountResponseInputTokens` |
| Beta equivalents | `CreateBetaResponse`, `RetrieveBetaResponse`, `DeleteBetaResponse`, `CancelBetaResponse`, `CompactBetaResponse`, `ListBetaResponseInputItems`, `CountBetaResponseInputTokens` |

The beta methods send the same method/path with the query parameter
`beta=true`. This is endpoint behavior, not a claim that the beta and stable
types are equivalent.

`ResponseCreateParams` exposes typed scalar options plus Blood's
`std.json.Value` for nested unions and extensible request options. Use
`ResponseInputText`, `ResponseInputImage`, `ResponseInputFile`,
`ResponseInputMessage` and `ResponseFunctionOutput` as typed building
blocks, or construct input items using `std.json.decode<std.json.Value>`.
Omitted options are not serialized. For fields requiring explicit null or
for future API fields, `CreateResponseRaw` accepts a complete validated
JSON object and returns `std.json.Value`, retaining all output variants
and unrecognized fields. `RetrieveResponseRaw` and `CancelResponseRaw`
likewise preserve the full object. The older `Response` view remains a
typed subset.

```blood
let input = std.json.decode<std.json.Value>(r#"[{"role":"user","content":[{"type":"input_text","text":"Hello"},{"type":"input_image","image_url":"https://example.test/image.png","detail":"low"}]}]"#)?
let params = openai.ResponseCreateParams {
    model: .Some("example-model"),
    input: .Some(input),
    store: .Some(false),
}
let body = openai.EncodeResponseCreateParams(params)?
```

`CompactResponse`, `CountResponseInputTokens` and their beta equivalents
accept validated JSON objects so the full evolving parameter shape can be
submitted without coercion. Their return objects are typed. `ResponseItemList`
retains each heterogeneous item as a JSON value, with optional first/last
IDs and a `hasMore` flag. Use `ResponseItemListParams` for `after`,
`include`, `limit` and `order`; issue another request with the returned
`lastId` when `hasMore` is true. This is explicit pagination, not Python's
automatic page iterator. `ResponseRetrieveParams` also supports
`includeObfuscation` and `startingAfter`. Include values are encoded as
repeated bracketed query keys.

## Structured outputs

With `ResponseCreateParams.text` configured with the API's requested
JSON schema, `CreateParsedResponse<T>` creates a typed `Response` and
decodes its concatenated output text into the caller's `T: std.Json`.
`ParseResponseText<T>` can decode a previously obtained response.
The helper fails rather than silently returning a value when parsing fails.
Unlike Python's schema-generation helper, caller code supplies the schema,
and the SDK does not reflect Blood types into JSON Schema automatically or
automatically execute or parse arbitrary tool calls.

## Incremental streaming

`StreamResponse` sets `stream=true` on a typed request.
`StreamResponseRaw` accepts validated JSON containing `"stream":true`.
`RetrieveResponseStream` resumes a stored response with the supplied
`startingAfter` sequence number. Beta variants are `StreamBetaResponse`
and `RetrieveBetaResponseStream`.

These functions open the response through `http.Client`, require the
event-stream media type, consume bounded chunks with the upstream
incremental SSE parser, and invoke the supplied synchronous callback
once per complete event. A callback returning false closes the handle and
returns `Cancelled`. A transport or malformed event fails with
`SdkError`, and an EOF without a terminal API event is considered
incomplete transport data, not a successful response. Terminal API
outcomes return `Completed`, `Failed`, `Incomplete`, or `Error`;
inspect the event payload for the API's specific error information.

```blood
let result = openai.StreamResponse(config, params, |event: openai.ResponseStreamEvent| -> bool {
    // Handle event.kind, event.wireType, event.sequenceNumber or event.payload.
    true
})?
```

`ResponseStreamEvent` has a typed common discriminant, the exact wire type
and sequence number, and an intact dynamic payload for all event kinds.
`GetTextDelta()` decodes the typed common text delta fields;
`GetResponse()` decodes response-bearing lifecycle events into the baseline
typed `Response` view. Unknown event kinds use `Other`, retaining their
payload rather than dropping data. No WebSocket client, Python context
manager/async iterator, generated class for every event or automatic
response assembly is claimed.

The callback is incremental over the supplied HTTP transport. A provider
that buffers its response before returning chunks cannot be made truly
live by this SDK. Native TLS and live API compatibility remain unverified
for this extension.

## Verification and scope

Tests: [ResponseOperationsTests.blood](../tests/ResponseOperationsTests.blood)
and [ResponseStreamingTests.blood](../tests/ResponseStreamingTests.blood).
The offline fixtures cover HTTP routing, query and body encoding,
structured inputs, raw output retention, parsing, API status errors,
beta routes, UTF-8/CRLF SSE chunk boundaries, cancellation, and linear
handle cleanup. They do not establish compatibility with every schema,
custom header option, tool event, or a live API. Blood's TLS remains
pre-alpha and unaudited.
