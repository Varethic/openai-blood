# Exact native data models

The original data/job models remain available for permissive, provider-compatible use. The `DataExact…` models provide a second, source-derived native Blood representation with stricter field presence and nested type semantics. They are generated from the same pinned [data wire contracts](DataContracts.md), not from guesses or Python runtime reflection.

```blood
let input = openai.DataExactBatchCreateParams {
    completionWindow: .Hours24,
    endpoint: .V1Responses,
    inputFileId: "file-example",
    metadata: .Missing,
}
let op = openai.PrepareExactCreateBatch(input)?
let contracts = openai.LoadPinnedDataContracts()?
let response = op.SendVerifiedRecord(config, contracts)?
let batch = response.model
```

The 46 `PrepareExact…` counterparts return native typed `DataOperation<ResultType>`, preserve the exact source operation binding, and support the existing request options. The 46 `Exact…` convenience calls prepare and send the same typed request directly. Use `.SendVerifiedRecord` for both pinned request/response preflight and raw provider JSON plus the exact native result; the direct convenience methods use the exact native codec and ordinary transport only.

The [type binding inventory](DataExactBindings.json) lists all 449 file-qualified and reexported shape names, including the 60 public API-index data references. The [operation binding inventory](DataExactOperationBindings.json) links the exact typed request/result and callable names for each method. The [transitive source-name map](DataExactSourceNames.json) resolves all 512 reachable Python class/alias declarations (509 native type expressions and three private inherited-field helper records mapped to their actual native child), including nested imported Response/tool types. This is a lookup map of the already compiled declarations, not another set of native types. Structurally identical source aliases use one native declaration; e.g. `EvalCreateResponse` and `EvalRetrieveResponse` both map to `DataExactEval`. Genuine equivalent required-field records, numeric and literal enums are reused rather than cloned simply to increase a type count. Name prefixes avoid breaking the prior public API.

## Native field semantics

| Pinned field | Native representation |
| --- | --- |
| Required and not nullable | Concrete field type; absence and null are rejected |
| Required and nullable | `DataRequiredNullable<T>` (present `.Null` or `.Value(value)`) |
| Optional and not nullable | `Option<T>`; `.None` omits the property, explicit null during decoding is rejected |
| Optional and nullable | `DataOptionalField<T>`; `.Missing`, `.Null`, and `.Value(value)` have distinct encodings |
| Literal or a closed union | Native enum; one variant per distinct literal/allowed wire arm |
| Unconstrained upstream JSON | `std.json.Value` (with field presence semantics where needed) |

The schema reader checks duplicate keys in each parsed native record before reading its fields. Wire names are written explicitly, including Python aliases and reserved keywords such as `model_name`, `model_grader_token_usage_per_model` and `async`. Nested unions, arrays, maps and response pagination envelopes use their own native member types, not one blanket dynamic JSON placeholder. Shared response-versus-request schemas deduplicate only when the wire structure **and requiredness/nullability** match.

For three operations the upstream typed request itself includes a URL argument. The exact prepare method reads that field from the typed request and excludes it from the body/query (rather than accepting a second contradictory ID):

- `PrepareExactListEvalOutputItems(runId, input)`: `input.evalId` is the URL eval ID.
- `PrepareExactUpdateVectorStoreFile(fileId, input)`: `input.vectorStoreId` is the URL vector store ID.
- `PrepareExactListVectorStoreFileBatchFiles(batchId, input)`: `input.vectorStoreId` is the URL vector store ID.

```blood
let patch = openai.DataExactFileUpdateParams {
    vectorStoreId: "vs-example",
    attributes: .Null,
}
let op = openai.PrepareExactUpdateVectorStoreFile("file-example", patch)?
let checked = op.SendVerifiedRecord(config, contracts)?
```

Only `{"attributes":null}` is sent as the body; the vector store ID goes in the escaped path. Fine-tuning job list metadata follows the pinned SDK's logical query merge. `.Missing` inherits client defaults; `.Null` and `.Value(empty map)` remove inherited metadata members and send no metadata pairs; a populated map replaces the entire inherited metadata root and sends deep-object `metadata[key]=value` pairs. A literal raw `metadata=null` query remains an explicit provider extension, not the typed null representation. See the pinned [query serializer](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/_qs.py#L65-L117), [logical default merge](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/_base_client.py#L851), [typed transform](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/_utils/_transform.py#L323), and [job-list signature](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/resources/fine_tuning/jobs/jobs.py#L251-L294).

Exact vector file batch route responses additionally recognize the server's singular discriminator spelling through [response-only compatibility](DataContracts.md#vector-file-batch-response-compatibility). The original logical wire value and raw response remain accessible; the exact enum intentionally stays canonical to the published standalone model literal.

## What this does and does not prove

The generated slice contains **420 distinct native declarations**: 243 typed records, 68 unions, 109 literal enums. An independent static comparison inspects each declaration's writer/reader actions, actual field type expressions, required/nullable semantics, literal values and typed union arms. It matches 984 fields (473 required, including 3 required nullable; 180 optional non-null and 331 optional nullable), 223 typed union arms and 208 literal values. These are canonical distinct generated shapes, not a claim of 984 independent upstream type identities. Reused equivalent existing types are tested separately.

429 generated native test definitions exercise 970 positive codec cases and 269 negative required/non-null cases. Synthetic fixtures cover all generated distinct types, mapped native root expressions and exact page results, with all union arms and literal alternatives. 49 separate exact route and field-presence tests check the actual SDK entrypoints and captured mock transport path, query and body, including all 46 named routes. There are no credentials or live service calls in those tests.

- The graph comes from declared **wire annotations**. Service-dependent constraints described only in prose (e.g. resource existence, support for retired endpoints, ranges not encoded in annotations, conditional request fields) still need separate semantic checks. Use the stricter job helpers and contract validation for available bounds.
- Open `object`/Any and caller-authored JSON schemas remain dynamic by design. Explicit provider extras not in known native record fields are preserved in the raw wire record, not in the native record itself. Ordinary permissive operations remain available for future unrecognized literal/union values.
- A non-discriminated union uses its declared branch order to select the first arm whose native codec accepts the JSON. When several arms are structurally ambiguous, this can differ from Python runtime union selection. It does not execute tools, grader source, formulas or prompts.
- Native numbers use the corresponding Blood `i64` / `f64` or an existing exact numeric wrapper. Out-of-range integers and nonrepresentable floating values may differ from Python; keep the wire record if lexical/large-number fidelity matters. This is not a full reproduction of Pydantic coercion, validation hooks, model methods, Python async APIs or native TLS/live behavior.
- The strict codec validates actual model types and field presence, but only the optional bounded catalog checks the whole pinned request/response shape and transport operation. The two layers are complementary.

## Reproduce and audit

After verifying the schema catalog itself against the pinned Python checkout, run the portable generators/checker (Python 3.10+, standard library only):

```console
python -B tools/GenerateExactDataModels.py --blood-sdk . --check
python -B tools/GenerateExactDataRoutes.py --blood-sdk . --check
python -B tools/AuditExactDataModels.py --blood-sdk .
python -B tools/CheckExactSourceNames.py --python-sdk ../openai-python --blood-sdk . --check
python -B tools/tests/TestExactDataModels.py
blood test 'exactmodels.*' --engine native
```

The inventory includes a test-to-native-type map and positive/negative case counts for each generated codec test. On memory-constrained machines run the native tests in smaller named batches; the checked fixture source is identical. Explicitly revalidate both the upstream catalog and these generated files when updating the SDK pin or the Blood compiler. See [compatibility guidance](Compatibility.md). No CI is installed and there is no automatic network/schema or dependency update.
