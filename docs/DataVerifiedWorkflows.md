# Exact data records and bounded workflows

These opt-in helpers build on the [pinned exact native models](DataExactModels.md) and [wire contracts](DataContracts.md). They do not change the existing permissive calls, retry behavior, or default transport provider.

## Detailed verified requests

```blood
let contracts = openai.LoadPinnedDataContracts()?
let op = openai.PrepareExactGetBatch("batch-example")?
let result = op.SendVerifiedDetailedRecord(config, contracts)?
let state = result.model.status
let observedFields = result.wire.FieldsSet()?
let extras = result.ModelExtra()?
```

The result includes the native model, the original logical JSON (not just the re-encoded model), HTTP status and request ID. `ModelExtra()` now uses the known wire-key sets of the exact native records and closed object unions. It is a separate operation from `FieldsSet()`, which reports the actual observed keys including explicit nulls and provider additions. A union's known keys are taken from the chosen native record arm, not the union of every possible arm. Dynamic maps and unions that allow arbitrary JSON are deliberately not treated as closed record shapes.

`DataWorkflowFailure.Contract` distinguishes `.Request` and `.Response` contract validation, carries the original structural issue (kind and JSON path), and includes status, request ID and optional original `responseBody` (JSON or fallback bytes) for invalid responses. Request-phase failures have no response body; the existing prepared byte limit still applies. `.Transport` preserves the existing `PreparedFailure` status/body/request ID categories, timeout, and size-limit diagnostics. Like the existing structured transport errors, display is intentionally concise and does not log payload or credentials. The retained raw response/error bodies can contain application data; inspect or share those only deliberately.

`DataVerificationOptions` provides explicit contract limits, a per-request `http.ClientTimeout` override, and a default buffered response bound of 8 MiB. Set the response limit deliberately for larger bounded jobs. Contract validation rejects malformed requests before dispatch and checks responses before reading the exact typed model. It does not validate every service constraint, execute caller-provided grader code, or coerce invalid provider values.

`op.SendVerifiedWithRetry(config, contracts, retryPolicy, verification)` uses the existing opt-in `OpenAIRetryPolicy`. Decoding/contract failures are not retried; mutating requests are not retried by default. No extra HTTP calls are made merely to produce the record or its metadata. `RunVerifiedDataOperations` is a Blood-native bounded, ordered task runner for independent operations; every started request is joined, cancellation stops undispatched work, and `stopAfterFailure` optionally suppresses later dispatches. It does not implement Python's event-loop object and cannot retract a mutation already sent.

## Lazy verified page and item iteration

The [pager binding inventory](DataExactPagerBindings.json) covers all eleven pinned data-group cursor list methods: batches, fine-tuning jobs/events/checkpoints/permissions, evals/runs/output items, vector stores/files/file-batch files. Each factory builds a credential-free local description. The first `.NextPage` dispatches one request; subsequent requests use the last item's ID or (for checkpoint permission pages) the actual upstream `last_id` cursor.

```blood
let pages = openai.PaginateExactBatches(openai.DataExactBatchListParams { limit: .Some(20) })?
let items = pages.Items()
let chunk = items.Take(config, contracts, 25)
```

`.NextPage` returns an exact `DataModelRecord<Page>`, and `.Items()` moves the pager into an item iterator. `Next`, `Take`, `NextCancellable` and `TakeCancellable` yield original typed and raw item records in server order. The item iterator reads another page only when its buffer is empty; `Take` returns partial records plus any later error. Cancellation does not drop already buffered items; pass a caller-owned task token to the cancellable variants. The `exhausted` flag reflects observed completion, not an extra request to see if more pages exist. Repeated cursors, including an inherited initial `after` default, seal the traversal rather than automatically looping. HTTP and contract failures remain visible; the iterator never retries them silently.

The pinned vector search and file content methods return a nonpaginating `SyncPage`, so `IterateExactVectorStoreSearch` and `IterateExactVectorStoreFileContent` iterate precisely one successful response's records. They never generate a continuation POST or GET, even when a future provider includes an unfamiliar cursor field. The third pinned nonpaginating `SyncPage` is checkpoint-permission creation. First send the explicitly chosen create request once; `TakeExactPageRecords<Item,Page>(move record)` extracts its result items and raw metadata locally, and cannot initiate or replay a mutation. The same extraction works for any already materialized exact page.

## Bounded polling and ingestion

`DataOperation.PollVerified` accepts only six known read-only retrieval operations (batch, fine-tuning job, eval run, vector store, vector store file, vector store file batch). It rejects mutations and arbitrary routes before requesting anything. The default budget is 60 seconds and 200 attempts; `ExactPollPolicy` accepts an explicit polling interval, maximum wait in whole milliseconds (up to one day), and maximum attempts. A zero time budget returns `TimedOut` without polling. Explicit cancellation uses a caller-owned token; the remote operation itself is not cancelled. Every started fetch is counted and uses HTTP phase timeouts clipped to the remaining local budget. An in-flight transport/provider can still finish after the local deadline.

For vector file/batch polling, an explicitly supplied interval of zero is rejected before any create or retrieve because the Core custom poll-header guard requires a positive decimal value. A zero total wait budget remains valid and distinct; for non-vector retrievals a bounded local zero interval remains available. The vector file/batch polling counterparts send the pinned poll helper headers and latch the first `openai-poll-after-ms` server hint when no interval was provided (bounded to ten minutes; absent hint defaults to one second). Vector file batches finish when no files remain in progress; a terminal poll does **not** imply all files succeeded. Inspect status, `lastError` and file counts. For eval runs the pinned status is a free string: known completed/failed/canceled statuses end polling, while unknown statuses continue until an explicit bound.

```blood
let fetch = openai.PrepareExactGetVectorStoreFile("vs-example", "file-example")?
let polled = fetch.PollVerified(config, contracts, openai.ExactPollPolicy {
    pollIntervalMs: .Some(500), maxWaitMs: 30_000, maxAttempts: 60,
})?
```

The poll result carries `last` checked record (when observed), number of attempted fetches, a stop reason (`Terminal`, `TimedOut`, `AttemptLimit`, `Cancelled`, `Failed`) and a later failure if one occurred. Polling never deletes, cancels remotely, or repeats a create request.

`ExactCreateAndPollVectorStoreFile` and `ExactCreateAndPollVectorStoreFileBatch` complement the earlier permissive upload/attachment workflows. They validate typed input and policy before the create operation, create at most once, and poll only the requested file/returned batch ID. They preserve the checked creation record independently of subsequent polling or resource identity mismatch. The optional trailing `createOptions: RequestOptions` applies extra headers, query, JSON fields, and a per-request timeout to the **creation only**. Polling continues to use the ordinary configuration and explicit verification/polling policy; creation-specific options do not leak into retrieve requests. Effective creation body semantics and fixed file identity are preflighted after the override, and invalid transport/contract settings fail before mutation. This maps the per-create option separation in the pinned [vector helper implementation](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/lib/_vector_stores.py#L180-L239), while preserving existing explicit native safety guards and typed identity checks. The wait budget applies after creation; a zero polling budget can still create the attachment, but performs no retrieval. A pre-cancelled token avoids the mutation entirely. The helpers do not replay failed mutations or delete already created resources automatically, and a transport failure does not prove that a server-side mutation did not occur. Use the existing upload helpers if file bytes first need to be uploaded, and keep the resulting file ID for explicit recovery.

## Optional documented bounds

`ValidateSemantics()` is an explicit request-model convenience, not a replacement for the annotation-derived contract or a claim that the upstream Python transport enforces all these constraints locally. The exact batch/fine-tuning/eval/run/vector request structures cover declared metadata and attribute size restrictions, batch expiry range, vector static chunk size/overlap, search result-count bound, vector batch mutual exclusion and maximum file count, basic ID checks, and mismatched fine-tuning method configuration. Known ordered/nullable properties are never rewritten by these checks. The raw exact prepare calls remain available when a compatible provider accepts a broader contract. Deprecated/restricted model and endpoint access, semantic dataset constraints, and arbitrary schema/prompt validation are decided by the service, not guessed here.

No helper uses a real credential or contacts an API unless the SDK caller explicitly provides a configured transport and invokes a sending method. Test fixtures use offline mocked HTTP and a simulated clock/task service. The supported compiler remains the pinned Blood toolchain; this is native Blood behavior, not Python `asyncio`, Pydantic runtime or live TLS equivalence.

## Reproduce generated bindings

```console
python -B tools/GenerateExactDataPagers.py --blood-sdk . --check
python -B tools/GenerateExactKnownFields.py --blood-sdk . --check
python -B tools/tests/TestExactDataWorkflows.py
blood test 'verifiedflow.*' 'exactpaging.*' --engine native
blood test 'exactfields.*' --engine native
```

Use bounded native test groups if the local compiler has memory limits. Generated field-key sets and typed fixtures are derived from the same pinned canonical graph as the compiled exact models; the [field inventory](DataExactKnownFields.json) records 243 exact records, 45 closed object unions and 399 typed cases, not independent upstream public type identities. No CI or automatic network update is installed.
