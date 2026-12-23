# Typed job schemas and validation boundaries

These helpers target the `openai-python` types at `3e432ed070623e8b2ea7e131d06b297ca0d36b73`. The original data methods remain available when providers use additional fields or new discriminator values. The stricter methods below do not change the behavior of the permissive ones.

## Batches

`CreateTypedBatch`, `GetTypedBatch`, `CancelTypedBatch` and `ListTypedBatches` use the same paths as the ordinary operations. Each also has a `Prepare…` form for raw responses, request options or streaming. The typed result preserves usage details, request counts, per-row errors, output/error file IDs and lifecycle timestamps. It requires `object: "batch"` and one of the eight published batch states. `batch.status.IsTerminal()` distinguishes completed/failed/cancelled/expired from intermediate states.

```blood
let request = openai.DataTypedBatchRequest {
    endpoint: .Responses,
    inputFileId: "file-example",
    metadata: .Null,
    outputExpiresAfter: .Some(openai.DataBatchOutputExpiry { seconds: 86_400 }),
}
let op = openai.PrepareCreateTypedBatch(request)?
```

`DataOptionalField<T>` distinguishes missing, explicit null and a value for batch request metadata. Decoding and re-encoding preserves all three states; `.Missing` sends no property, `.Null` sends `"metadata":null`. The completion window is `24h`. The pinned literals still include a retired `/v1/videos` entry, but the upstream documentation says new batch submissions reject it, so the strict helper refuses to submit it. Strictly validated expirations use the file-creation anchor and 3,600–2,592,000 seconds. Metadata is limited to 16 pairs and 64/512 Unicode characters per key/value.

## Vector stores

`DataStoreFileAttributesPatch` models the important distinction in the pinned file-update schema: the `attributes` property is **required**, but its value may be **null**. `{}` is invalid, while `{"attributes":null}` clears attributes. `PreparePatchVectorStoreFileAttributes` accepts this type and reuses the existing endpoint. Boolean false, Unicode text, and large JSON numbers remain distinct.

Use `.WithRanking(DataSearchRanking { ... })` on `DataTypedSearchRequest` for named rankers `None`, `Auto`, or `Default20241115`. `PrepareCheckedVectorSearch` validates the selected ranker and the published 1–50 maximum-result range. `PrepareCheckedVectorFile` and `PrepareCheckedVectorFileBatch` validate the file selections, bounded attributes, and static chunk settings (100–4096 tokens, overlap nonnegative and at most half the chunk). Batch selection must use either file IDs or per-file descriptors, not both, with up to 2,000 files. When selecting per-file descriptors the checked helper rejects global attributes or chunking instead of silently ignoring them.

## Fine-tuning and Evals

`.TypedStatus()` checks published lifecycle names of batches, fine-tuning jobs, vector stores, files and file batches. Fine-tuning job events expose `.TypedLevel()` and `.TypedKind()`. An unrecognized response literal gives `SdkError.InvalidResponse` without changing the original string fields. See [known data variants](DataVariants.md) for the supervised, DPO and reinforcement unions, grader forms and sampling formats. Job tests cover `"auto"`, numeric hyperparameters, unsupported methods, wrong numeric types, distinct eval run source variants and required-vs-optional grader thresholds.

## Remaining differences

- Pinned user-defined evaluation JSON schemas, JSONL item/sample values, fine-tuning event data, eval output-item samples, grader score/sub-reward maps, and provider-specific metadata are intentionally unstructured where Python types them as `object`. Grader code and formulas are never executed by this SDK.
- Responses evaluation sampling tools remain a list of JSON values at this boundary. In generic interfaces where Python permits arbitrary strings or extension fields the Blood API keeps the corresponding string/JSON escape hatch. It does not reproduce `pydantic` extra-field attribute access or retain unknown keys when a typed struct is re-encoded; use the prepared raw response to preserve them.
- Compact `Option` response fields collapse absent and null unless a model explicitly exposes field presence. The strict batch metadata and required-nullable vector patch above do not collapse them. Pinned validation, endpoint lifecycle policy and resource-specific quotas can still change; these checks are not server-side validation or a guarantee of remaining quota.
- All model, route and error fixtures here are local and credential-free. They are not live fine-tuning, batch creation, vector ingestion or paid evaluation runs.
