# Prepared requests for common AI APIs

All six Chat Completions REST operations and the Embeddings and Moderations create operations expose a credential-free `PreparedRequest<T>` binding. This supplements, rather than changes, the existing convenience functions.

| Operation | Prepared binding |
| --- | --- |
| Chat create (simple) | `PrepareCreateChatCompletion` |
| Chat create (advanced) | `PrepareCreateChatCompletionWithParams` |
| Chat stream (advanced) | `PrepareStreamChatCompletionWithParams` |
| Chat retrieve | `PrepareRetrieveChatCompletion` |
| Chat update | `PrepareUpdateChatCompletion` |
| Chat list | `PrepareListChatCompletions` |
| Chat delete | `PrepareDeleteChatCompletion` |
| Chat message list | `PrepareListChatCompletionMessages` |
| Embeddings create | `PrepareCreateEmbedding` |
| Moderations create | `PrepareCreateModeration` |

```blood
let op = openai.PrepareCreateChatCompletionWithParams(params)?
let enriched = op.WithOptions(openai.RequestOptions {
    maxResponseBytes: .Some(1048576),
})?
let completion = enriched.Send(config)?
```

Use `.SendRaw(config)` to inspect buffered status, headers and body, `.SendRawDetailed(config)` for structured errors, or `.Open(config)` for unbuffered body access. The caller owns the linear opened body and must consume/close it on every exit path. Use the higher-level Chat stream helper for SSE decoding and automatic close.

For embeddings, `EmbeddingResponse` implements a custom native `std.Json` codec for both untagged wire vector formats. Generic `.Send(config)` and `.SendDetailed(config)` preserve float/base64 results and validate response markers. The existing `SendPreparedEmbedding(op, config)` and `SendPreparedEmbeddingDetailed(op, config)` compatibility helpers remain available, as do raw and open modes.

`.WithOptions` permits the shared guarded per-request query/header, body/extra JSON, content type, timeout and response-size controls. Authentication and origin stay controlled by the SDK configuration. Typed generic `.Send` uses the Blood JSON decoder; existing convenience functions may enforce additional resource-specific response markers.

Ten new native offline tests cover the eight named REST operation bindings in both buffered raw and unbuffered open modes, advanced Chat request options and the custom embedding union/detailed-error decoder. No credentials or live calls were used.
