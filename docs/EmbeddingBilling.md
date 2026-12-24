# Embedding billing pause coordination

This native coordinator follows the scoped pause, confirmation, and one-probe
behavior of the pinned OpenAI Python SDK's
[`embedding_billing.py`](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/lib/embedding_billing.py).
It is an in-memory helper, not a billing API, funding-source discovery service,
queue, automatic retry engine, or payment action. It never changes a balance,
cap, or account configuration remotely.

## Bind only verified routing

Create one `EmbeddingBillingPool` using `NewEmbeddingBillingPool(model)` and a
trusted `std.sys.Random` provider. Explicitly release pool and worker handles
with `Close()` (for example, a `defer` in the owning scope); `Share()` creates
another handle to the same protected state. `Bind` requires a fixed API key, explicit
organization and project, and exact global OpenAI `/v1` origin. Supply a private
non-secret key alias; use a shared funding alias only after independently
verifying that jobs use both the same payer and the same funding source. Do not
derive aliases from credential material or API headers. Scope state is private;
`.Path()` and `.OriginalError()` deliberately expose sensitive scope/detail only
when the caller explicitly requests them. Default `Show` is redacted.

Provide a trusted direct `http.Client` implementation: no retry, redirect,
credential substitution, or request-mutating middleware. The helper invokes
one buffered request only, verifies its constructed method, credentials and
routing, and checks the returned method, URL, and response scope echoes before
changing pause state. Blood's abstract HTTP effect cannot inspect every layer
in an arbitrary provider; the caller must ensure the trusted transport contract.
Provider/workload credentials and mutable environment-derived routing are not
accepted here. Ordinary safe default query options are preserved.

## Pause and recover explicitly

Call `worker.Create(input, timeoutMs, dimensions, user, probe)` with an explicit
finite positive timeout in milliseconds. A successful `Response` contains the
native typed `EmbeddingResponse` and redacted response metadata; an `Issue`
contains a private `EmbeddingBillingState`, fixed code/guidance, and the optional
original typed API error. If the original error is absent, the job was not sent.
Only recognized unambiguous HTTP 429 denial codes, scope echoes, and body/error
shape can establish a pause. `X-Should-Retry: false` must appear exactly once to
automatically hold the proven scope. Ambiguous responses, transport exceptions,
conflicting/retry headers and unknown funding scopes propagate rather than
pause unrelated work.

A denial without a retry directive is an unconfirmed candidate. Use
`pool.ConfirmIssue(issue)` only when independent verification confirms the
whole affected scope. To resume after a verified change, obtain
`worker.Snapshot().Scope(kind)` and call `pool.ConfirmChange(before)`. Stale
snapshots or candidates cannot clear or start a newer hold. If the caller has
not verified a change, it may explicitly choose one *unsent* job as a probe
using the current pause. The mutex claims that pause before any dispatch and
never holds a lock during HTTP I/O. An already claimed or failed probe cannot
be replayed; a verified balance/cap change is required to resume it. A received
valid paid vector is returned even if a newer scope change prevents clearing
its old pause. Probes require exact unique integer indices, correct count,
nonempty finite numeric vectors and consistent/explicit dimensions, independently
from typed decoding. Inspect the received output before deciding to requeue.

This SDK does not charge or adjust billing automatically. A probe is a normal
potentially billable embedding request when a caller uses a real authorized
transport, so choose it deliberately. Tests use only injected offline fixtures.
The pool has finite in-memory worker/scope limits and no restart persistence or
cross-process coordination. Native typed objects are values, not Python object
identities. This implementation intentionally requires strict response fields,
uses milliseconds and typed errors, and does not automatically schedule Python
observer callbacks. The caller retains the returned result and explicitly owns
observation and queue orchestration.

Fourteen offline native fixtures exercise funding, spend-cap scopes, ambiguous
denials, unverified payer/name handling, exact batch index/width validation,
transport-boundary stale/competing/cancelled probes, independent key caps,
query defaults, alias/routing guards, transport-thrown errors, and caller-owned
retry. They do not establish Python async observer scheduling or a full
application queue.
