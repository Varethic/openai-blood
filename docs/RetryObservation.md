# Observed retries and cooperative cancellation

`SdkClient.SendObserved`, `SendParsedObserved`, `SendRawObserved`, and
`OpenObserved` are explicit alternatives to the configured client's ordinary
methods. They use the same bounded default timeout/retry policy, transport
classification, safe replay/idempotency constraints, and `SdkCallOptions`.
They require an injected `std.tasks.Tasks`, `std.sys.Clock`, `http.Client`, and
`SdkCallObserver` service, together with `SdkObservationOptions { callId: ... }`.
Use a nonsensitive opaque identifier (1–128 ASCII letters, digits, `-`, `_`, or
`.`). An invalid identifier fails before dispatch and is replaced in the
completion event with `invalid-call-id`.

`SdkCallObserver.onRetry` receives `RetryEvent` before each planned retry wait:
current HTTP status and request ID when present, one-based attempt and next
attempt, max attempts, HTTP/connection/timeout reason, server delay if accepted,
planned wait in seconds and exact `RetryAfterMs`, `RetryAfter` or `Backoff`
source. It returns `.Continue` or `.Cancel`. It receives no credentials,
request URL, request/response body, raw headers, or exception details. Use the
request ID deliberately; do not log other sensitive values.

`onFinished` runs exactly once for a completed API operation, including
validation failure, failed decode, error/cancel, or an owned response being
handed to the caller. `CallFinishedEvent` reports outcome, stop reason, attempts
sent, retries sent, total observed wait and elapsed seconds. A successful
`OpenObserved` completes observation at handoff; the caller must consume or
close the linear response, and subsequent stream activity is outside this
completion event. Buffered body failures are not replayed, and are classified
as `StreamingBody`. Transport cancellation is separately reported by
`PreparedFailure.Cancelled` on ordinary detailed APIs, and `ObservedFailure.Cancelled`
on observed paths; neither is retried.

For caller cancellation provide `SdkObservationOptions.cancellation` from a
Blood task cancel source. Already-cancelled operations send nothing. Checks are
performed before dispatch, after transport return, around buffered reads, and
between bounded retry wait intervals. A cancelled retry closes any previous
failed body before stopping. Callback cancellation does not wait or dispatch a
new attempt. In-flight I/O interruption still depends on the supplied HTTP
transport/task service; cancellation cannot undo an already accepted request.
The observed variants do not implement Python's process-context callbacks,
async coroutine exception semantics, automatic cross-task retry budgets, or
provider auth-refresh observation counts. Use the explicit credential-provider
client for rotating credentials.

The tests use simulated clocks, deterministic tasks and `http.Client.Stub`,
including exact server delay source, backoff, timeout/no synthetic status,
non-replayable mutation, retry exhaustion, byte/response ownership and
cancellation. No live credential or endpoint is used.

An optional [explicit HTTP 429 rate-limit budget](RateLimitBudget.md) can be
shared or nested across observed calls. Use [structured configured-client tasks](ClientTasks.md)
for bounded concurrent observed dispatch and unique correlation IDs.
