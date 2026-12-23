# Chat Completions streaming

This experimental callback-based SSE reader adds incremental output to the six Chat Completions REST operations documented in [ChatCompletions.md](ChatCompletions.md).

```blood
let request = openai.ChatCompletionRequest {
    model: "your-model",
    messages: [openai.ChatMessage { role: .User, content: "Hello" }],
}
let completed = openai.StreamChatCompletion(config, request, true) { chunk =>
    for choice in chunk.choices {
        if choice.delta.content is .Some(text) {
            // Send text to your application's output.
            let _ = text
        }
    }
    true
}?
```

The surrounding caller must provide `http.Client` and accept `SdkError`; see [Consumer.md](Consumer.md). The third argument requests usage chunks. Return `false` from the callback to stop reading. The result is `true` after a server `[DONE]` marker and `false` after caller cancellation. Malformed/truncated streams fail with `InvalidResponse`; transport failures use `SdkError.Transport`. The opened response body is always closed.

The callback receives a typed `ChatCompletionChunk` with indexed choices, text/role/refusal deltas, finish reason and optional usage. Tool and legacy function call deltas are preserved as dynamic JSON; the typed text-only request does not yet submit tool declarations or multimodal content. No Python-equivalent automatic parse/event-accumulation manager, async interface, automatic retries or live-service compatibility is implied.

## Verification

Two native offline tests on Blood 0.0.20 cover fragmented SSE, the stream/usage request options, output assembly, cancellation, missing terminal marker and closed body handles. No API key or external service is required.

The implementation follows the official [Chat Completions resource](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/resources/chat/completions/completions.py) and the pinned [chunk type](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/chat/chat_completion_chunk.py).
