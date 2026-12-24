# Data resource behavioral verification

The pinned OpenAI Python resource tests are a stronger reference than the operation-name index. [DataBehaviorFixtureInventory.json](DataBehaviorFixtureInventory.json) is a reproducible, source-hashed inventory derived from the actual sync and async public resource-test call expressions at [openai-python 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests). It covers Batches, FineTuning, Evals and Vector Stores.

## Actual upstream call cases

| Group | Native operation tests |
|---|---:|
| Batches | 4 |
| FineTuning (including graders and permissions) | 14 |
| Evals (including runs/output items) | 12 |
| Vector Stores (including files and file batches) | 16 |
| Total | 46 |

The inventory covers **416 upstream AST-defined test declarations** (including the separately pinned positional-argument tests). Their actual argument expressions deduplicate to 121 distinct call cases: 71 valid inputs and 50 individual empty path-component rejections. Every valid case compares the recorded complete URL, method, exact JSON body, authentication/header values and the exact typed response against an offline HTTP fixture. Each case exercises all five native access patterns: direct typed, strict verified, configured client typed, buffered raw response, and opened raw stream parsed and explicitly closed. The same assertions are repeated in a bounded native task. Empty paths are rejected by the credential-free operation constructor before any HTTP effect is available. Positive fixtures use valid source-derived response shapes, not actual service recordings.

This maps observable test behavior, not Python class or event-loop identity. It does not count parameterized loose/strict/aiohttp runners as additional native declarations, or claim literal reproduction of Python's exception strings. The independent [exact model audit](DataExactModels.md) separately checks generated wire types and field presence. The whole SDK behavioral ledger owns the denominator; the Data inventory is evidence, not a separate inflated route-count percentage.

## Explicit deprecation metadata

The pinned source has 26 deprecated FineTuning/Evals operations; 244 upstream generated test declarations explicitly expect a deprecation warning. Blood exposes the *exact* pinned decorator text as typed metadata without automatic logging:

```blood
let op = openai.PrepareExactGetEval("eval-example")?
if op.DeprecationNotice() is .Some(notice) {
    let explanation = notice.message
}
let verifiedNotice = op.PrepareVerified().DeprecationNotice()
```

For a known canonical operation name, `openai.DataRouteDeprecation` works even before constructing a request. Notices remain available after options changes. Ordinary non-deprecated routes return `.None`. The generated fixtures assert the actual message for each deprecated operation, including the specific checkpoint permission retrieval guidance. This provides an idiomatic, explicit diagnostic rather than automatically emitting a Python `DeprecationWarning`. The notices describe the pinned source; they do not establish present service availability. In particular the pinned Evals and self-serve fine-tuning resources are deprecated/retired according to the upstream source. All verification here is offline.

## Configured typed client

The prepared Data operation retains its logical name:

```blood
let client = openai.NewSdkClient(config)?
let operation = openai.PrepareExactGetVectorStoreFileBatch("vs-example", "batch-example")?
let batch = client.SendData(operation)?
let original = client.SendDataRecord(operation)?
```

`SendData` and `SendDataRecord` use the configured client retry/timeout/headers and preserve route-specific typed decoding. The record keeps original JSON and status/request ID metadata; detailed parse failures keep the original response body. They do not automatically turn on the strict contract catalog. Use `PrepareVerified` for strict wire-contract validation. A generic prepared raw operation can instead use `operation.ParseResponse(client.SendRaw(operation.AsPrepared())?)`, preserving the Data route's response-only vector batch discriminator compatibility. See [the compatibility exception](DataContracts.md#vector-file-batch-response-compatibility).

## Native vector workflows

The targeted clock tests reproduce the pinned helper's default/server-hint/explicit polling intervals, 625 ms clipped waits, elapsed in-flight time, terminal responses after deadline expiry, omitted and zero wait budgets, initial HTTP errors, and the deadline starting **after** upload/attachment. Native cancellation preserves the last observed record and stops dispatch. Creation-only request options are validated without replaying a mutation.

Actual native worker-pool fixtures measure overlapping upload opens for limits 1 and 2 (subject to available host workers), check the original SDK multipart request path, purpose, distinct filenames and payload bytes, return distinct mock file IDs, join started workers on failure and keep input-ordered partial outcomes. The injected mock adapter alone selects a synthetic reply URL after checking the actual original request; there is no network traffic. No incomplete batch attachment occurs on failure/cancellation, and all body handles are closed.

Intentional differences remain: exact polling has explicit safe bounds, and a zero custom interval remains rejected. Native owned file bytes do not reproduce Python caller stream identity or seek state. Exact upload outcomes and batch attachment IDs retain stable input order instead of exposing Python async completion order. Already-started native work is joined rather than imitating each Python asyncio/trio error propagation/cancellation variant. These cases must not be reported as literal one-to-one behavior.

## Reproduce

With an explicit checkout of the pinned Python SDK, Python 3.10+ (standard library only), and the pinned Blood toolchain:

```console
python -B tools/GenerateDataBehaviorFixtures.py --python-sdk ../openai-python --blood-sdk . --check
blood test tests/DataBehaviorBatchesTests.blood --engine native
blood test tests/DataBehaviorFineTuningTests.blood --engine native
blood test tests/DataBehaviorEvalsTests.blood --engine native
blood test tests/DataBehaviorVectorStoresTests.blood --engine native
blood test tests/DataSdkClientParityTests.blood --engine native
blood test tests/DataVectorPollBehaviorTests.blood --engine native
blood test tests/DataVectorUploadConcurrencyTests.blood --engine native
```

Use smaller test groups when compiler memory is constrained. Source changes require regeneration and a fresh native test gate. The fixtures use only synthetic offline credentials, injected mock HTTP and simulated time except for bounded worker-overlap measurement. No CI or automatic network update is installed.
