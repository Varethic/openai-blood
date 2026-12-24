# Explicit shared HTTP 429 retry budget

`NewRateLimitRetryBudget(milliseconds, maxSavedErrorBytes: 4_194_304)` builds an
explicit monotonic wait deadline. Pass the same budget through multiple
`SdkObservationOptions.rateLimitBudget` values to share its remaining time;
`budget.Child` can only shorten the absolute deadline and saved-body allowance.
The budget is not ambient thread/task state and does not change a successful or
non-429 request timeout. Durations are bounded to one day, saved bytes to 16 MiB.

At a retryable HTTP 429, the observed client considers both the overall call
retry deadline and the explicit 429 budget. An explicitly longer 429 budget
may admit a server delay greater than the ordinary server-delay cap, but never
extends the call's own deadline or retry count. A rejected wait returns the
current genuine HTTP 429 without a new dispatch. Non-429 retry policy is unchanged.
The normal replay and idempotency protections remain in force.

If admitted, the retry path may save the complete error body up to the selected
bound, always closes the failed body before waiting, and checks deadline and
cancellation. If the budget expires before the next send, the original status,
request ID, safe headers, and any completely saved error body are returned as a
structured failure. A zero saved-body limit skips reading; oversized, incomplete
or unreadable error bodies are represented as empty rather than a misleading
partial JSON value. Callback cancellation still stops without replay. The SDK
never logs the saved payload. This is a bounded explicit Blood analogue to the
pinned Python rate-limit retry budget; there is no hidden context propagation or
rate-limit guarantee for the service.
