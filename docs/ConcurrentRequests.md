# Running SDK requests concurrently

`RunPreparedRequests` runs independent [prepared requests](PreparedRequests.md) using Blood's task service. It returns one outcome **in input order**, regardless of completion order. Use `RunPreparedRawRequests` for binary bodies or when the successful status and headers matter. Both are explicit execution APIs: building the requests alone sends nothing.

```blood
let operations = [
    openai.PrepareGetBatch("batch-a")?.AsPrepared(),
    openai.PrepareGetBatch("batch-b")?.AsPrepared(),
]
let outcomes = openai.RunPreparedRequests(config, operations, openai.ConcurrentRequestOptions {
    maxConcurrency: 2,
})?
for outcome in outcomes {
    match outcome {
        .Succeeded(batch) => { let id = batch.id },
        .Failed(error) => { let safeStatus = "$error" },
        .NotStarted(reason) => { let _ = reason },
    }
}
```

The default limit is eight in-flight operations. An explicit limit must be in `1..=256`; zero or a larger limit fails before any I/O. Every item is sent at most once by this layer, with no implicit retries. The actual parallelism also depends on the task provider and transport. Tests run with deterministic and native-pool task providers; an instrumented local HTTP stub measures overlapping calls and verifies the requested cap.

- **Per-item failures** keep their status/response information as `PreparedFailure`. One bad JSON body, failed credential validation, rejected response, or oversized read does not erase unrelated results.
- With `stopAfterFailure: true`, pending work is marked `.NotStarted(.EarlierFailure)` once a sibling reports an error. Some requests may already be in flight: the runner waits for them, rather than silently discarding their results or undoing their side effects.
- An optional `std.tasks.CancelToken` (the fourth argument) cooperatively stops new dispatches and yields `.NotStarted(.Cancelled)` for those slots. It does not claim an already accepted provider operation was undone. When all work is pre-cancelled, nothing is sent.
- The enclosing caller may use Blood's native `scope`, `fork` and `Task.join_ok` to run and join a batch while doing other work. Never let credentials, borrowed cancellation tokens, or response handles outlive their owner. All started operations are joined when the runner completes. This is not a Python event loop or a second AsyncOpenAI class.
- The raw runner buffers one response per dispatched item, respecting each request's byte limit. The memory required for the returned vector can grow with the number of results. For a large export, use small batches or consume a single `.Open(config)` stream within its owning provider scope. No open handle escapes into a batch result.
- The generic type parameter is shared by a batch; use separate batches or a caller-defined JSON union for heterogeneous typed operations. No real API keys or network access are needed for the tests.
