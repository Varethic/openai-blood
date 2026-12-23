# Advanced Chat Completions

The original `ChatCompletionRequest` and `CreateChatCompletion` text-only interface remain available. The broader `ChatCompletionParams` interface covers all named top-level fields in the pinned official Python `CompletionCreateParams` schema.

## Multimodal messages and tools

```blood
let result = openai.CreateChatCompletionWithParams(config, openai.ChatCompletionParams {
    model: "your-model",
    messages: [
        openai.ChatInputMessage {
            role: .Developer,
            content: .Some(.Text { value: "Be concise." }),
        },
        openai.ChatInputMessage {
            role: .User,
            content: .Some(.Parts { values: [
                .Text { value: openai.ChatTextPart { text: "Describe this image." } },
                .Image { value: openai.ChatImagePart {
                    url: "https://example.test/image.png",
                    detail: .Some(.Low),
                } },
            ] }),
        },
    ],
    temperature: .Some(0.2),
    store: .Some(false),
})?
let text = result.GetOutputText()
```

The message type supports the system, developer, user, assistant, tool and legacy function roles. Content-part variants include text, images, input audio, files and assistant refusal. Role-specific restrictions are checked before transport. For tools, use `ChatFunctionDefinition` or `ChatCustomToolDefinition`, with typed automatic/named/allowed-tool choices. Assistant tool calls are typed function or custom calls; function arguments remain JSON text and never execute automatically.

Other typed options include audio format and named/custom voices, sampling and penalties, token counts, metadata, log probabilities, reasoning effort, service tier, modalities, moderation settings, prompt-cache options and breakpoints, predicted text, output verbosity, identifiers, stop conditions, and approximate web-search location. JSON schemas and provider-defined allowed-tool dictionaries are intentionally `std.json.Value` values. The pinned API's explicit null and omission distinction is not universally expressible through the optional typed fields; `ChatStop.Null` and legacy function-message null content are explicit exceptions. Use raw JSON when a service requires other nulls, unknown extensions, or exact wire control.

## Structured output

Choose `.JsonSchema` with a caller-supplied JSON Schema (or `.JsonObject` for general JSON). Call `CreateParsedChatCompletion<T>` with a Blood type implementing `std.Json` and the desired choice index. It returns the original typed completion and parsed value. `ParseChatCompletionText<T>` parses an already received choice; refusals, length truncation, content-filter truncation, missing choices and malformed JSON fail with `SdkError.InvalidResponse`. `ParseChatFunctionArguments<T>` decodes a function-call argument string to a caller-chosen type. No schema is automatically generated from Blood records in this implementation.

## Streaming and page iteration

- `StreamChatCompletionWithParams` provides typed chunks with all advanced request parameters. Use `ChatStreamOptions` to set usage/obfuscation; callback `false` cancels the stream.
- `ChatCompletionDelta.GetToolCallDeltas` and `.GetFunctionCallDelta` decode the preserved raw deltas to typed records. Audio, moderation, obfuscation, service tier, logprob and token usage detail are exposed when present.
- `CreateChatCompletionRaw` and `StreamChatCompletionRaw` transmit caller-supplied JSON objects and return raw JSON or raw SSE event JSON without dropping unknown fields. Select the matching stream flag. These helpers do not validate a provider's arbitrary extensions.
- `PaginateChatCompletions` and `PaginateChatCompletionMessages` return lazy pagers. Call `.NextPage(config)` until it returns `.None`. Query options persist, cycles and impossible continuation markers are rejected, no request is sent after completion. `WalkChatCompletions` and `WalkChatCompletionMessages` iterate items and allow callback cancellation. Stored content parts can be decoded with `.GetContentParts()`.

The enriched response model includes tool calls, annotations, audio, function calls, moderation, logprobs and detailed usage. `ChatCompletionUsage` is no longer derived Copy because its details are larger than a minimal usage record; its values remain borrowable.

## Verification and boundaries

Ten additional native tests on Blood 0.0.20 exercise each named top-level request field, all content-part and message variants, role validation, response nested types, structured parsing via injected HTTP, raw unknown-field preservation, fragmented streaming tool/audio deltas, lazy paging, cycle detection and typed stored content. The original text and streaming tests continue to pass.

This does not reproduce every Python-specific helper/event snapshot, async class, automatic schema generator, per-call transport override or provider behavior. Live service compatibility is not established by the offline tests.

See the [pinned create parameter source](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/chat/completion_create_params.py), [response](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/chat/chat_completion.py) and [chunk](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/chat/chat_completion_chunk.py).
