# Chat stream accumulation and events

For an incremental, non-buffering callback reader, use [ChatStreaming.md](ChatStreaming.md) or the expanded [ChatAdvanced.md](ChatAdvanced.md). When you want to retain a final completion from streamed deltas, use the accumulating helpers below.

```blood
let result = openai.StreamChatCompletionEvents(config, params) { event =>
    match event {
        .ContentDelta { delta, snapshot, .. } => {
            // Update your application UI using the latest snapshot.
            let _ = delta
            let _ = snapshot
        },
        .FunctionArgumentsDone { call, .. } => {
            // Inspect the complete function call; do not execute it blindly.
            let _ = call
        },
        _ => {},
    }
    true
}?
```

The returned value is `.Some(ChatCompletion)` when the terminal SSE marker has been received and the choices are complete, or `.None` if the callback cancels before that point. A malformed/truncated stream fails with `SdkError.InvalidResponse`. The body handle is closed. The final completion event is emitted after successful terminal assembly.

## Additional entrypoints

- `CollectChatCompletion(config, params)` returns the final typed completion without a user event callback.
- `CollectParsedChatCompletion<T>(config, params, choiceIndex)` parses a completed choice's JSON text with a caller-defined Blood `std.Json` type and explicitly chosen JSON output format.
- `NewChatStreamAccumulator()`, `.PushChunk(chunk)`, `.GetPartialText(choiceIndex)` and `.GetCompletion()` permit local assembly of independently received typed chunks. Discard an accumulator after a failed update.

The accumulator checks stream identity, groups choices and tool calls by index, concatenates text, refusal, function name/argument, custom tool name/input, audio transcript and base64 audio fragments, and accumulates token logprobs. It returns choices and tools in index order, requiring complete contiguous indices and a final finish reason. Usage and other stream metadata are retained. It rejects content after a choice finishes.

Typed events include each received chunk, content/refusal deltas and done snapshots, function/custom tool arguments deltas and done call records, and final completion. Tool messages remain data, never auto-executed. Audio and logprob deltas are exposed through the typed `.Chunk` event. Accumulation retains the generated output in memory; the raw incremental callback remains appropriate for large outputs.

This is an idiomatic Blood subset of the official Python [stream helper](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/helpers.md), not its async class/context manager or automatic Python model/schema machinery. Nine native offline tests cover out-of-order choices, fragmented function/custom calls, padded and split audio, refusal, logprob and usage accumulation, identity/truncation safeguards, event snapshots, cancellation with a closed handle and parsed JSON assembled across deltas. Live API compatibility is not asserted.
