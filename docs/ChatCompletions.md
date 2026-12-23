# Chat Completions

`openai.CreateChatCompletion(config, request)` calls the non-streaming
[OpenAI Chat Completions API](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)
at `POST /v1/chat/completions`. This is the first text-only subset of
Chat Completions, distinct from the [Responses resource](Responses.md).

## Request and response types

| Type | Purpose |
| --- | --- |
| `ChatRole` | Typed message roles: `.System`, `.Developer`, `.User`, `.Assistant`; encoded as lowercase role strings. Tool and function roles are supported for stored-message decoding |
| `ChatMessage` | One input message with a role and string content |
| `ChatCompletionRequest` | Model, ordered messages and optional generation settings |
| `ChatCompletionMessage` | Assistant message with nullable content and refusal |
| `ChatCompletionChoice` | Alternative output with index, message and finish reason |
| `ChatCompletionUsage` | Prompt, completion and total token counts |
| `ChatCompletion` | Result identifier, creation timestamp, model, choices and optional usage |

`model` must be nonblank and `messages` must contain at least one
message. The SDK preserves message content and order. Choose roles and model
settings according to the model's actual API support.

Optional settings are omitted when not specified:

| SDK field | JSON field | Local validation |
| --- | --- | --- |
| `maxCompletionTokens` | `max_completion_tokens` | Positive integer |
| `temperature` | `temperature` | 0 to 2, finite |
| `topP` | `top_p` | 0 to 1, finite |
| `n` | `n` | Positive integer |
| `store` | `store` | Boolean, including explicit false |

Model-specific restrictions are enforced by the API provider, not inferred
from the model identifier. No stream is requested.

## Offline example

```blood
let route = http.StubRoute.text(
    http.Method.Post,
    .Url { url: "https://example.test/v1/chat/completions" },
    200,
    r#"{"id":"chatcmpl_mock","object":"chat.completion","created":1,"model":"test-model","choices":[{"index":0,"message":{"role":"assistant","content":"Hello"},"finish_reason":"stop"}]}"#
)
let stub = http.ClientStubConfig.empty().with_route(move route)
let config = openai.SdkConfig { baseUrl: "https://example.test/v1", apiKey: "test-token" }
let request = openai.ChatCompletionRequest {
    model: "test-model",
    messages: [
        openai.ChatMessage { role: .Developer, content: "Be concise" },
        openai.ChatMessage { role: .User, content: "Say hello" },
    ],
    store: .Some(false),
}
let completion = provide { http.Client.Stub(move stub) } {
    openai.CreateChatCompletion(config, request)?
}
assert completion.GetOutputText() == "Hello"
```

The example runs entirely with an injected stub. Never use a real key in a
development test.

## Reading results

`completion.GetOutputText()` returns the first choice's text in server
order, or an empty string when that choice or its content is unavailable.
It does not merge different alternatives or treat a refusal as output text.
Inspect `completion.choices`, each choice's `finishReason` and
`message.refusal` as appropriate. A choice also offers
`GetOutputText()` for reading it individually.

`EncodeChatCompletionRequest` and `DecodeChatCompletion` expose
offline codecs. Invalid inputs or malformed responses fail with typed SDK
errors; HTTP and transport errors are handled by the existing core.

## Stored Chat Completions operations

These operations use the same configured API base URL and injected HTTP
transport. They target completions that were stored by the provider.

| Operation | Blood function | Request or result |
| --- | --- | --- |
| Retrieve | `RetrieveChatCompletion(config, completionId)` | `ChatCompletion` |
| Update metadata | `UpdateChatCompletion(config, completionId, request)` | `ChatCompletionUpdateRequest` -> `ChatCompletion` |
| List | `ListChatCompletions(config, request)` | `ChatCompletionListRequest` -> `ChatCompletionList` |
| Delete | `DeleteChatCompletion(config, completionId)` | `ChatCompletionDeleted` |
| List stored messages | `ListChatCompletionMessages(config, completionId, request)` | `ChatMessageListRequest` -> `ChatStoredMessageList` |

The list request supports after/limit/order, with optional model and metadata
filters. The message list supports after/limit/order. Use `.Ascending` or
`.Descending` for sorting. The response exposes the provider's first and
last IDs and has-more indicator. `GetNextAfter()` yields a manual continuation
cursor when another page is indicated; automatic page iteration is not yet
provided.

Update accepts `ChatCompletionUpdateRequest { metadata: .Some(...) }`
for metadata pairs or `.None` to send JSON null explicitly. Stored messages
include all six documented roles, including tool and function, and preserve
content parts as JSON values. Create currently accepts only the four text roles.

All six Chat HTTP operations are exercised using mock routes. Sixteen Chat-specific tests passed in the 42-test Linux SDK gate. They
are not executed against stored completions in a live project by the unit suite.

## Deliberate scope and maintenance

This resource does not implement multimodal input/output, streaming chunks,
tool/function-call requests or arguments, structured output schemas, automatic
pagination, or the entire provider response
schema. Unrecognized JSON fields are ignored by the typed decoder and not
retained for round-tripping.

Implementation files:

- [ChatRequest.blood](../src/Models/ChatRequest.blood)
- [ChatResponse.blood](../src/Models/ChatResponse.blood)
- [ChatCompletions.blood](../src/Resources/ChatCompletions.blood)
- [ChatCompletionsTests.blood](../tests/ChatCompletionsTests.blood)
- [ChatStored.blood](../src/Models/ChatStored.blood)
- [ChatStoredCompletions.blood](../src/Resources/ChatStoredCompletions.blood)
- [ChatStoredTests.blood](../tests/ChatStoredTests.blood)

The resource uses Blood `@derive(std.Json)`, rename/omit attributes,
`std.json.encode`, `std.json.decode`, `Vec`, `Option`,
and the injected `http.Client` effect. It reuses `PostJson` rather
than adding a second HTTP implementation. Review
[Compatibility.md](Compatibility.md) when advancing Blood dependencies.

The SDK is experimental. Native Blood TLS is unaudited. A mock-backed Chat
Completions flow does not establish real API transport compatibility;
see [SECURITY.md](../SECURITY.md).
