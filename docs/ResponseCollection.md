# Responses stream accumulation and cursor traversal

These helpers provide the common final-response/text collection and
automatic cursor traversal use cases while retaining explicit Blood
resource lifetimes and bounds.

## Collecting a response stream

`CollectResponseStream(config, params, limits)` creates and consumes a
stream using `ResponseCreateParams`. It sets the streaming flag itself.
`CollectResponseEvents(config, source, limits)` also accepts raw stable
or beta create bodies (with `stream=true`) and stable/beta response
retrieval with `ResponseRetrieveParams.startingAfter`. Both use the real
incremental SSE wrapper and always release the HTTP body handle.

`ResponseCollectionLimits` bounds the number of events and the total
retained text/refusal/function argument bytes; defaults are 100,000
events and 16 MiB. A duplicate/decreasing sequence, malformed typed
fragment, invalid terminal response, or exceeded limit fails cleanly.
For multiplexed or unusual beta stream semantics, use the raw event
callback and assemble according to the application's protocol.

`CollectedResponseStream` holds the terminal outcome and the accumulator:
- `GetParts()` returns ordered collected text, refusal and function
  argument pieces by output and content index. Completed text/argument
  events replace accumulated fragments with server-authoritative values.
- `GetCollectedText()` and `GetCollectedRefusals()` read fragments
  observed in this stream; a resumed stream may not contain earlier deltas.
- `finalResponse` preserves the complete dynamic terminal response, and
  `GetFinalTypedResponse()` extracts the stricter detailed typed envelope.
- `GetFinalOutputText()` reads the terminal response's message output
  text in order, independently of earlier deltas and other tool items.
- `ParseFinalOutput<T>` decodes final output text using Blood's
  `std.Json` trait. Caller code still provides any requested JSON Schema.

`NewResponseStreamAccumulator` and `ApplyResponseStreamEvent` support
manual event collection from an existing event reader. The collector
does not execute tools, decode every media event into a reconstructed
object, or emulate Python's iterator/runtime context manager.

## Cursor traversal

```blood
let visited = openai.VisitResponseItems(
    config,
    .Response { responseId: "resp_example" },
    openai.ResponseItemListParams { limit: .Some(20) },
    10,
    |item: std.json.Value| -> bool {
        // Inspect the item without fetching the entire list into memory.
        true
    },
)?
```

`VisitResponseItems` also accepts `.BetaResponse` and `.Conversation`.
The callback is invoked per item across successive pages. Returning false
stops after the item already passed to the callback. The return value
contains the pages/items visited, stop reason (`Complete`, `Callback`
or `Limit`), and optional resume cursor. On callback stop the cursor is
the last consumed item ID, not the end of an unvisited remainder. On
page-limit stop, stable and beta Responses use the final item's ID;
Conversations uses the page's `last_id`, matching the pinned runtime
cursor classes. If a consumed callback item lacks an ID, an exact
resume cursor cannot be supplied.

The helper refuses zero page limits and repeated or empty continuation
cursors before delivering duplicate-page callbacks. Callers choose the
maximum pages and resume explicitly as needed.

The [offline collector tests](../tests/ResponseCollectionTests.blood)
exercise fragmented SSE, ordered interleaved output, terminal raw JSON,
argument/refusal assembly, size/order failures, linear handle cleanup,
stable/beta retrieval/creation, conversation pagination, early callback
stop and repeated cursors. The [cursor parity fixtures](../tests/ResponseCursorParityTests.blood)
verify divergent item IDs and page markers for all three routes. No live
API or production TLS verification
is implied.
