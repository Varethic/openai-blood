# Pull-based Chat streams

The pinned Python SDK exposes iterator/context-manager forms of
`chat.completions.create(stream=True)` and `chat.completions.stream(...)`.
Blood's linear HTTP handles instead use explicit ownership and `defer`. Both
pull interfaces below reuse the same verified shared `AdvancedEventReader`,
HTTP request preparation, strict Common AI models, and existing structured
Chat accumulator. They do not create a second SSE parser or perform automatic
tool execution.

## Native chunks

```blood
let reader = OpenTypedChatPullStream(config, params)?
defer reader.Close()
loop {
    let .Some(chunk) = reader.Next()? else { break }
    // Read choices/deltas, and optionally final usage.
    let _ = chunk
}
assert reader.State() == .Done
```

`params` is `CommonTypedCompletionCreateParamsStreaming`.
`OpenPreparedTypedChatPullStream(PrepareTypedChatStream(params).WithOptions(options)?, config)`
accepts a prepared request with overrides; it requires the correct POST route
and `stream: true` and explicitly requests SSE. It validates the reader limits
before dispatch. Requests use the usual injected `http.Client`.

`NextEnvelope()` yields `TypedChatPullChunk`: the strict native chunk plus
its original decoded JSON data, SSE event name and optional event identifier.
This preserves unknown object properties at the JSON-value level, not exact
original wire spacing or bytes. `Next()` only returns the strict chunk.
`Chunks()` reports delivered SSE data item count; `Bytes()` reports bytes read
from the underlying streamed body (including buffered unread bytes).
Neither method performs a read.

`ChatPullError.Request` preserves Core's detailed status/timeout/transport
failure. `Reader` represents SSE/media/limit/transport errors from the shared
reader; `InvalidChunk` is a strict shape mismatch; `RemoteEvent` holds an
explicit server error JSON event. Do not log unredacted remote event data.
`MissingDone` marks incomplete Chat termination even if a choice has a
finish reason. `AlreadyFailed` prevents reusing the failed stream.

## Structured events and final completion

```blood
let stream = PrepareParsedTypedChatStream<MyAnswer>(params, .Some(schema))?.OpenPull(config)?
defer stream.Close()
loop {
    let .Some(event) = stream.Next()? else { break }
    // Use the native eleven-event enum from Chat structured streaming.
    let _ = event
}
let completion = stream.Final()?
```

The strict schema is supplied by the caller, or use the explicit
`PrepareSchemaTypedChatStream<T>` trait helper for native `OpenAIJsonSchema`
implementations. `Next()` returns one accumulator event at a time in the
same order as the callback helper. All remaining events for the current chunk
are drained before another chunk is read. `Snapshot()` is the accumulated
snapshot through the current chunk, which may already contain data reflected
by still-pending events; it does not read the transport. `Final()` requires
successful terminal `[DONE]` and a complete typed aggregate.
`GetFinalCompletion()` drains any remaining events and returns that aggregate.
A parsed-data/shape failure poisons the reader; no partial failure is advertised
as a complete final result.

The options `AdvancedEventReaderOptions` bound total wire bytes and event
counts/size, while `TypedChatStreamLimits` bound the structured accumulator.
No context manager or destructor/garbage collection is implied. The caller
must close the linear reader after success, early exit or failure; closing the
HTTP body releases local resources, but does not guarantee remote request
cancellation. The underlying shared SSE reader requires a `text/event-stream`
content type. Native HTTP and API compatibility are not established by the
offline fixtures. Python generator/async semantics and automatic nested model
schema reflection are not claimed.
