# Managed Agent streams

A native managed stream is a linear owner of an incremental SSE body.
`AgentManagedStream.Start` requires an idle session with one input writer.
It validates configuration, retrieves the session, opens the event
subscription **before** posting the input, and sends the explicit input
idempotency key. The caller supplies the key and retains it if retrying an
ambiguous initial submission; the SDK never automatically resubmits input.

```blood
let stream = AgentManagedStream.Start(config, sessionId,
    .Text { text: "Summarize these notes" }, inputKey)?
defer stream.Close()
let state = stream.Drain()?
if state == .Completed {
    let result = stream.FinalResult()?
    let text = result.OutputText()?
}
```

`.Next()` reads one decoded transparent canonical Agent event at a time.
The stream tracks bounded event identities, rejects conflicting reuse of the
same event ID, correlates session and root-turn identity, and exposes partial
state via `.Snapshot()`. Completed assistant messages are ordered by the
upstream output index; child turns and commentary do not become the root
answer. `.Drain()` stops at successful completion, actionable items,
a failed/cancelled turn, or a known boundary without an established result.
An unexpectedly ended stream is an explicit error, never a successful turn.
`.FinalResult().Parse<T>()` checks every final text block against the
caller-selected JSON type and returns the first parsed value.

## Creation and observation

`AgentManagedStream.Create(config, request, idempotencyKey)` performs the
pinned session creation with `stream:true` and obtains its session ID from
the first `agent.session.created` event. The first event is preserved for
the iterator. `.Snapshot().sessionId` is available immediately after
successful creation. Creation without initial input may finish with no
observed turn; this reports no completed result. A transport failure or
malformed creation event can leave the server-side creation ambiguous;
reconcile it rather than blindly creating a new session.

`WithAgentOutputSchema(request, schema)` produces a copied request with the
explicit caller-supplied JSON Schema attached as the inline agent's
`text.format`. It preserves other agent/text configuration and refuses a
conflicting existing format. Supply a provider-compatible JSON Schema;
the helper does not reflect a Blood type or automatically normalize a JSON
Schema. It limits JSON size/depth and rejects duplicate keys. The collected
result can subsequently be parsed into a caller-selected Blood type.

`AgentManagedStream.Follow` subscribes to a known live session without
submitting input. A late subscriber cannot establish a result for a turn
whose start or messages were not seen. The pinned event subscription has no
replay cursor parameter; the last observed event ID is a diagnostic
checkpoint, not a claim of durable server replay. Reconcile missed history
through the existing session turn/item API.

## Explicit function results

When `.Drain()` returns `.RequiresAction`, inspect
`.PendingActions()` and then decide separately what to do. No model-proposed
tool, command, browser approval or environment operation executes
automatically. A successful or failed function result is supplied explicitly
by the caller using `AgentFunctionSubmission`, whose output is either text
or ordered typed text/image parts.

```blood
let result = AgentFunctionSubmission {
    callId: chosenCallId,
    turnId: chosenTurnId,
    completion: .Succeeded { output: .Text { text: callerProvidedAnswer } },
}
let submission = stream.SubmitFunctionResults([result], toolIdempotencyKey)?
```

Only observed pending function calls may receive results through this helper.
The input key and result keys cannot collide. Each explicit result batch
reserves its idempotency key and fingerprint before sending. An acknowledged
identical resubmission performs no network request; after ambiguous failure,
only the identical payload with the same key may be retried, while reusing
a different key for an attempted call or changing a reserved payload fails.
The ledger is local, bounded and intentionally not durable across process
restart. No automatic retry or tool execution is performed. Nonfunction
actions remain visible and require the caller's explicit handling through
their corresponding existing APIs.

`.Close()` closes only the owned event connection. It does not send a
cancellation or delete any server-side data. If the caller chooses to
cancel a remote turn, `PrepareAgentTurnCancellation` creates that explicit
event request; sending it is separate.

## Shared SSE reader and verification

`AdvancedEventReader.Open(move opened, options)` provides the reusable
linear reader for any already opened SSE response; it handles split UTF-8,
multiple lines, comments, IDs, `[DONE]`, premature EOF, malformed media/frame
conditions, and bounded byte/event limits. Always consume it with
`.Close()`, including on errors or early exit. There is no background
Python event loop or implicit task execution.

The normal native SDK tests cover request ordering and recorded headers/body,
initial idle and child/foreign/duplicate events, successful typed results,
manual tool result idempotency under ambiguous HTTP failure, nonfunction
actions, creation/no-input/late observation, failed/cancelled outcomes and
explicit cancellation. They also confirm that failure/close paths leave no
open HTTP body handles in the in-memory provider. No live endpoints or tool
execution are involved.
