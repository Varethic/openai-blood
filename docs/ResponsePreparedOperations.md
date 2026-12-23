# Prepared Responses/Conversations operations and beta feature headers

The Responses and Conversations resources use the SDK's shared
`AdvancedCall` for raw-response, deferred-body and request-extension use
cases. Preparing a call is local computation and does not send a request.

```blood
let options = openai.ResponsePreparedOptions {}
let operation = openai.ResponsePreparedOperation.Retrieve {
    responseId: "resp_example",
    params: openai.ResponseRetrieveParams {},
}
let call = openai.PrepareResponseOperation(config, operation, options)?
let raw = call.Raw()?
let requestId = raw.header("x-request-id")
```

`ResponsePreparedOperation` covers create, retrieve, delete, cancel,
compact, list input items and count input tokens. CreateStream and
RetrieveStream configure the event-stream request. Use
`StreamPreparedResponses(call, callback)` for the existing typed SSE
callback semantics, or consume `call.Open()` directly. Every opened
handle must be closed, including on failure/cancellation.

`ConversationPreparedOperation` covers create, retrieve, update, delete,
create items, retrieve item, list items and delete item. The raw JSON
object body is explicitly supplied where required. This permits callers
to submit evolving fields without claiming every nested schema is modeled.

`AdvancedCall.Raw()` returns actual successful HTTP status, headers and
buffered body; `AdvancedCall.Open()` returns an unconsumed body handle;
`AdvancedCall.Decode<T>()` decodes the buffered body directly using
`std.Json`. Non-2xx and transport failures use the shared SDK errors.
The plan contains the client's private API credential and must not be
printed or persisted.

Its `WithBodyFields` merges caller-selected extra JSON fields;
`WithQuery` appends caller-selected query entries. `WithHeaders` provides
Core-validated overrides from its allowlist and cannot override host or
credentials. These are explicit Blood request-plan facilities, not a
claim that every Python `extra_*` override/timeout rule has the same
semantics. Dedicated per-call timeout configuration is not added here.

## Beta feature options

The pinned beta REST operations are addressed by `beta=true`. As an
additional feature, the upstream parameter `betas=["responses_multi_agent=v1"]`
is sent in the `OpenAI-Beta` header (not the JSON body). Both are
implemented by `ResponsePreparedOptions { dialect: .Beta, betas: [...] }`.
The stable dialect rejects a nonempty beta feature list.

`BetaResponseCreateParams` combines the stable top-level request fields
with the typed optional `BetaResponseMultiAgent` settings. Its JSON is
flattened, and the beta feature selector stays in the HTTP header.
Convenience functions:

- `CreateBetaResponseWithParams`, `StreamBetaResponseWithParams`
- `RetrieveBetaResponseWithFeatures`, `RetrieveBetaResponseStreamWithFeatures`
- `DeleteBetaResponseWithFeatures`, `CancelBetaResponseWithFeatures`
- `CompactBetaResponseWithFeatures`, `CountBetaResponseTokensWithFeatures`
- `ListBetaResponseInputItemsWithFeatures`

The explicitly selected pinned feature is validated; server authorization,
model availability and multi-agent feature behavior remain server-side
concerns and are not verified by SDK tests. Future extra feature headers
may use the generic safe header APIs rather than guessing a supported flag.

The [offline tests](../tests/ResponsePreparedOperationsTests.blood) call all
prepared REST operation paths through the mock HTTP provider, verify a
real raw/open handle path with header preservation and release, check
beta feature header placement, test body/query/header extensions and
validate stable/beta SSE routing. No credentials, real network/API calls,
or live feature availability are used or asserted.
