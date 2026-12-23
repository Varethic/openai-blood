# Embeddings

`CreateEmbedding(config, request)` calls **POST /v1/embeddings**. A caller supplies an HTTP client service and a validated SDK configuration; see [Consumer.md](Consumer.md).

```blood
let response = openai.CreateEmbedding(config, openai.EmbeddingRequest {
    model: "text-embedding-3-small",
    input: .Texts { values: ["first document", "second document"] },
    encodingFormat: .Some(.Float),
})?
for item in response.data {
    let vector = item.embedding.GetFloats()?
    // Use, store or compare vector in your application.
    let _ = vector
}
```

## Request and response

- Input variants: `.Text { value }`, `.Texts { values }`, `.Tokens { values }`, `.TokenBatches { values }`. Optional dimensions, encoding format and end-user identifier are supported.
- The response contains indexed vectors, model, object type and prompt/total token usage. `EmbeddingVector` preserves either numeric vectors or base64-encoded provider bytes; `GetFloats()` returns numeric values for both, decoding base64 as little-endian float32. Invalid lengths, non-finite numbers and malformed base64 are rejected.
- `EmbeddingVector` and `EmbeddingResponse` implement native `std.Json` codecs that preserve the untagged array or string wire shape. Generic prepared `Send` and `SendDetailed`, and native `std.json.encode/decode`, now work with this result type. Decoding rejects malformed vectors and incorrect object markers.
- If omitted, the encoding format is left to the service; unlike the Python SDK, Blood does not unconditionally request base64 or silently rewrite an explicitly requested base64 result. Model-specific token limits and dimensions remain service-enforced.
- Shared status/transport errors are propagated. No API keys, prompts, or vectors are logged by the endpoint.

Nine native offline tests exercise all four input variants, options, request validation, both vector encodings, malformed vectors and actual SDK-to-stub transport, native embedding JSON roundtrips, nested offsets and generic prepared sends. An independent Blood consumer package also passed native JSON and generic detailed-send tests. Live compatibility is not asserted.

Reference: [pinned request schema](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/embedding_create_params.py), [response schema](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/create_embedding_response.py).
