# Managed Responses streams and full-response snapshots

The SDK exposes two complementary native streaming helpers. Both use
existing authenticated route/transport code; neither executes tools or
resubmits generation requests implicitly.

## Managed pull reader and bounded task collection

`OpenManagedResponse` opens either a prepared Responses create-stream or
retrieve-stream operation. Its `ResponseManagedStream` is a linear
owner of the existing `AdvancedEventReader` and its HTTP response body.
Call `Next()` to observe one raw event at a time and
`GetAccumulator()` to inspect bounded text/refusal/function-argument
state. Consume the owner with `Close()`, `Finish()`, or `FinishWith()`.
`Next()` returns no additional event after a terminal event. The
underlying reader closes on explicit consumption, including error or
premature EOF paths.

~~~blood
let stream = openai.OpenManagedResponse(config,
    .CreateStream { body: r#"{"model":"example","stream":true}"# })?
let first = try stream.Next()
let result = stream.Finish()
// Inspect both result.result and result.failure; `first` is a Result.
~~~

`ResponseManagedResult` retains accumulated text/arguments, terminal
status when observed, optional response ID, failure reason, and attempt
count. Explicit close before completion is a local cancellation of
observation, not a server-side response cancellation. A transport error
or truncation is distinct from intentional close through `failure`.
The existing server cancel endpoint remains explicit.

`CollectRetrievedResponseWithResume` is an opt-in helper for an already
known response ID. It allows a bounded number of GET attempts (one to
32, including the initial attempt), and calls the caller's `onRetry`
policy before another attempt. Interrupted GET streams can resume using
the last strictly increasing sequence number as `starting_after`.
The reader refuses replayed sequence numbers, disables resume if any
observed event lacks a sequence number, verifies the response identity,
and never retries an invalid event/response or a terminal response.
An opening error on a subsequent attempt preserves partial state; an
opening error on the first attempt is returned as the normal SDK error.
No POST or generation request is replayed. The caller controls retry
approval and any pacing; there is no implicit retry backoff.

`CollectManagedResponses` uses bounded Blood task-service concurrency.
Each started operation owns, consumes and closes its stream entirely
within one task. Input-order outcomes distinguish finished, failed and
not-started operations. A cancellation token or stop-after-failure
policy stops undispatched work; already-started tasks are joined rather
than forcibly interrupted or retried. The native tests use the
Deterministic task-service provider.

Reader options bound observed events, bytes and event payloads. The
underlying pinned `http.SseParser` still has its own finite SSE line and
event-data limits (1 MiB and 4 MiB respectively); increasing an outer
limit does not override these runtime limits. No live transport
verification is claimed.

## Full-response snapshot lifecycle

`NewResponseSnapshot`, `ApplyResponseSnapshotEvent`, and
`CollectResponseSnapshot` implement a strict full-stream state machine
inspired by the pinned Python `ResponseStreamState`. Unlike the earlier
permissive delta accumulator, it expects `response.created` before
other events. It tracks indexed output items and their identities,
including call-ID-based function/custom/shell identities, validates
output-index/identity conflicts, handles empty added-event index gaps,
and updates message content and function arguments. Completed output
items can receive compatible lifecycle replacements. A completed
response without an output array is reconstructed from sorted completed
items; failed/incomplete responses can retain observed unfinished
items. A supplied authoritative final output array is preserved after
identity validation, including compatible unfinished items. Unknown
fields on the raw items/final response are retained. An error seals the
snapshot so it cannot continue being applied as valid state.

`GetItem` and `GetItems` give observed indexed item snapshots.
`GetCurrentResponse` provides a reconstructed current response or the
preserved terminal response. The observed items are distinct from a
provider's supplied authoritative final output array. `ParseFinal<T>()`
parses only a successfully completed snapshot's final-answer message
text parts (including legacy absent phases), not commentary or refusals.
Use the raw event callback for unknown provider events, other media and
beta agent-specific event semantics that are not reconstructed by this
message/function snapshot. A resumed stream that starts after
`response.created` should use the permissive managed reader, not the
strict full-response state.

State limits cover event count, item count, message content parts,
encoded event bytes and snapshot bytes. The current header/items and
terminal response may both be retained within the stated bounds. The
strict consumer fails invalid structure rather than fabricating a
completed response. It does not claim Python Pydantic model reflection,
all future polymorphic behavior, context-manager syntax, or live TLS.

## Verification

Six fresh native managed-reader tests cover incremental fragmented SSE,
early close, exact GET resume query and no POST, interrupted-open state,
refusal to resume ambiguous/replayed events, response identity and reader
limits, and bounded task ordering/cancellation. Six fresh native
snapshot tests cover terminal reconstruction, lifecycle replacement,
phase-aware structured text, failed/incomplete partial output, duplicate
index/identity and incompatible terminal rejection, bounds, and real
stub SSE split at individual bytes with handle closure.
The exact 42 reused source files were hash-checked against released
v0.14, and both new resources and all 12 native tests passed the reduced
package check/lint gate with no warnings or errors. No API key or live
API request was used.
