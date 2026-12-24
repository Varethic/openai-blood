# Explicit native retry summaries

The optional `SendRawObservedSummary` returns `SummarizedResponse<http.ClientResponse>`
with a typed Result and a separately retained `CallFinishedEvent`, even for an error
or cancellation. It invokes the existing observer once. The caller may use
`SendRawWithSummary` instead to supply a silent observer internally. The same
shared retry engine, bounds, cancellation checks and explicit call ID are used.
The raw reply is unchanged and can be parsed without another request.

`OpenObservedSummary` returns the owned HTTP response plus its summary at
successful handoff; `OpenWithSummary` is the no-callback form. Consume or close
the linear opened response explicitly. Reading the body after handoff does not
replay the request or update the already completed summary. Open failures still
emit the existing typed observer event before returning the error; they do not
create a fake opened handle. These are native value/effect semantics, not
Python object identity or implicit context managers.

`RetryEvent` and `CallFinishedEvent` have explicit JSON codecs with the pinned
field aliases and literal delay/reason/stop values. Only the existing documented
observation fields are serialized; credentials, HTTP request URL, payload and
header collections are never included. Request IDs and caller-supplied call IDs
are intentionally visible metadata. All callback methods remain typed and
infallible. They cannot silently execute Python coroutine/exception callbacks.

When a status has already been sealed by a retry policy (non-retryable,
exhausted, or excessive delay), a subsequent incomplete error body preserves
that stop reason; the failure still reports the actual timeout/transport error.
A successful body read failure remains a streaming-body failure and is not
replayed. No unsafe POST or post-handoff replay policy is added.

Native verification: the isolated exact v0.17-derived Windows portable
Blood 0.0.21 package passed 17/17 freshly executed tests, including five new
retry summary groups and 12 existing observed retry/rate-limit regression tests,
the raw and open paths both with and without callbacks in direct and actual
bounded native worker contexts, and all nine no-retry header combinations and
14 incomplete error-body combinations. Scoped check/lint: no findings. Full
integrated regression remains required before release. The prior strict API is
unchanged. The native peer gate is offline; no provider credentials or live
requests.
