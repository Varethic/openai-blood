# Prepared data operations

For every operation listed in [Data resources](DataResources.md), a matching `Prepare…` function accepts the same IDs, query or body **without** the client config. Constructing it performs no I/O and stores no credentials. Each send is a fresh HTTP call; do not call the three forms successively on a live create/delete operation unless you intend to repeat it.

```blood
let op = openai.PrepareGetBatch("batch-id")?
let reply = op.SendRaw(config)?
let requestId = reply.response.headers.get("X-Request-Id")
let batch = reply.Parse()? // typed decoding is deferred until requested
```

- `.Send(config)` returns the ordinary typed result.
- `.SendRaw(config)` buffers the successful body and preserves status, headers, and bytes. Malformed JSON remains inspectable; `.Parse()` reports `SdkError.InvalidResponse`.
- `.Open(config)` returns an `http.OpenedResponse` **before reading the body**. Call `http.OpenedResponse.into_parts(move opened)`, then `http.Client.read_body(mut handle, chunkSize)` under the same provider. Always consume the linear handle, including on early exit with `defer http.Client.close_body_quiet(move handle)`. This is HTTP body streaming, not a claim that these APIs emit server-sent events.
- `.WithOptions(DataRequestOptions {...})` returns a new request description. Extra query fields and JSON object fields override matching fields; repeated extra query keys retain their order. Header names compare without case and are subject to Core's allowlist. The API key, Host, transport, and framing cannot be replaced through this method. These wrappers don't accept a per-request timeout; configure the HTTP provider instead. GET and DELETE overrides reject an added JSON body.

The tests exercise buffered and streaming responses on the same **local stub** for each of the 46 operations and check method, URL, serialized body, headers, typed result, chunk content, and handle closure. No real operation is repeated or billable.
