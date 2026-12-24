# Structured tasks for configured SDK clients

The earlier `RunPreparedRequests`/`RunPreparedRawRequests` helpers dispatch
prepared operations directly. `RunSdkClientTasks` and `RunSdkClientRawTasks`
add configured-client default/query/header/retry options to each independent
`SdkClientTask<T>`. `RunSdkProviderTasks` and `RunSdkProviderRawTasks` accept
`SdkProviderTask<T>` values, preserving an explicit bearer/admin credential
scope per request. Each uses the actual injected transport and the configured
client's bounded replay policy.

`RunSdkObservedTasks<T>` adds explicit per-call unique, safe correlation IDs,
optional shared `SdkRateLimitBudget`, observer events, and per-call options.
Duplicate/invalid IDs fail before any dispatch, so concurrent retry/completion
callbacks can be associated without exposing requests or credentials.

All functions use Blood's structured task service and return one ordered
`RequestOutcome` per requested item. Choose `maxConcurrency` in 1–256 and
`stopAfterFailure` to prevent queued work following an earlier error. An
explicit caller task cancel token skips undispatched items. Already-running
observed calls cooperatively report cancellation and close their bodies;
unobserved in-flight transport cancellation remains the transport's contract.
Already accepted requests cannot be undone. There are no detached jobs or
linear open-body handles crossing task boundaries: raw results are buffered
and preserve their per-request byte limits. A cancelled started call is a
failed `PreparedFailure.Cancelled` result, not an unstarted item.

Fixture tests measure overlapping native operations under a pool cap, check
input order and actual dispatch counts/headers, distinguish raw limits and
skipped tasks, enforce credential scope, and verify observer correlation. No
live service or credentials. These are explicit native Blood task APIs, not
Python asyncio futures, automatic event loop ownership or coroutine equivalents.
