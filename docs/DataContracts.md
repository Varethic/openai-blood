# Pinned data wire contracts

The ordinary Batch, FineTuning, VectorStore and Eval methods are still permissive. Callers who want strict request and response validation can explicitly load the **pinned data contracts**. This complements the native typed models, not Python's runtime classes or an execution engine.

```blood
let contracts = openai.LoadPinnedDataContracts()?
let request = openai.PrepareGetBatch("batch-example")?
let checked = request.SendVerifiedRecord(config, contracts)?
let batch = checked.model
let suppliedFields = checked.wire.FieldsSet()?
```

Every existing data prepared operation and its typed variants carry their exact pinned logical operation name; `.WithOptions` preserves the binding. `.ContractName()` exposes that name without a URL, body or credential. The 46 bindings distinguish even the two permission retrieval/list methods that share the same HTTP verb and path. `.ValidateContract(config, contracts)` is a read-only preflight; `.SendVerifiedRecord(config, contracts)` preflights prepared inputs, sends exactly one request through the configured `http.Client`, validates the raw buffered response, then decodes the existing typed model. No retry, hidden fetch, or tool execution occurs. Raw logical response JSON is preserved in the returned `DataModelRecord<T>`.

The preflight checks the actual method/path shape, declared URL arguments, JSON body fields, and effective query settings after inherited defaults are merged. It handles the fine-tuning deep-object metadata query after logical root replacement: typed null and an empty map omit all inherited metadata members, while a missing argument inherits defaults. A literal raw `metadata=null` provider extension is parsed as null; conflicting scalar/repeated known values are errors. Path IDs are checked as nonempty already-encoded strings, not dereferenced or looked up. Arbitrary headers, timeouts, authorization and URL security remain the responsibility of the existing Core transport. The schema is not a server-side authorization check.

## What the catalog covers

The generator reads the pinned public [openai-python source](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73) as Python syntax, not imported executable Python code:

| Scope | Count |
| --- | ---: |
| Data/job model source modules | 102 |
| Explicit source inputs including imported model definitions, reexports, resource files, pagination and API index | 211 |
| Named class shapes in that closure | 408 |
| Named type-alias definitions in that closure | 104 |
| File-qualified data/job shapes exposed for validation | 347 |
| Additional public reexport names | 102 |
| API-index data/job public type references verified against actual reexports (included above) | 60 |
| Named HTTP method contracts | 46 |
| Deduplicated graph nodes including records, unions, literals, references, containers and page wrappers | 949 |

This is a recursive **wire-schema validation** catalog, not a count of native Blood structs, exact Python public class identities, route compatibility against a live service, or a claim of full one-to-one SDK behavior. Every input is pinned by a normalized content fingerprint, `bbacb482237a61a549badbb1ec62d27cc3f7febec6ce29911a101ec6c3fbec62`.

Call `contracts.Validate("openai.types.Batch", rawJsonValue)` for a public type, or use a file-qualified nested model name (for example `openai.types.evals.run_retrieve_response.PerModelUsage`). `.ShapeNames()`, `.EntryRule(name)` and `.Rule(index)` expose the frozen shape descriptors; these are source-derived records, not runtime type reflection. `.RouteNames()`, `.Route(name)` and `.ValidateRouteResponse(name, rawJsonValue)` use the real resource return annotations and pagination envelope, including required `object` on `SyncPage` and optional pagination cursors on other page classes.

## Vector file batch response compatibility

The pinned Python transport has a narrowly scoped response-only compatibility path for the documented `vector_store.file_batch` spelling, although the generated standalone `VectorStoreFileBatch.object` literal is `vector_store.files_batch`. Blood mirrors that exception only for vector file-batch create, retrieve and cancel responses (including polling through retrieval), without changing the generated standalone shape. A copied top-level object is normalized for strict route validation and, when necessary, the exact typed decoder. All other fields are still validated, and malformed/duplicate discriminators are not rewritten. The explicit [Python transport exception](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/_base_client.py#L1006-L1022) and [upstream regression tests](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/test_vector_batch_compat.py) describe this behavior.

The exact typed enum remains the canonical plural member; use `record.wire.Field("object")` or the original buffered response for the received spelling and provider extras. Legacy permissive string models retain the original discriminator directly. `DataOperation.ParseResponse` applies the same route-aware typed decoding to a successful buffered HTTP response, for use with `SdkClient.SendRaw` or an explicitly trusted provider. The generic standalone `std.json.decode` and `contracts.Validate(shape, value)` retain the pinned literal exactly. This is an idiomatic alternate to Python's object mutation, not identical Pydantic model semantics.

## Exact semantics and limits

- Required fields are checked separately from nullability. A missing field, an explicit JSON null, and a non-null value are distinct during validation. Response aliases and inherited `TypedDict` fields (such as function tools' reserved `async`) use exact wire names.
- The validation uses the pinned annotations for string literals, JSON primitive types, unions, arrays, mappings and imported/nested models. Booleans are not treated as numbers, strings are not coerced to numbers, and integer annotations require integer JSON lexemes. An integer lexeme can exceed Blood's native integer range; the following typed decode may reject it.
- `object` and `Any` in upstream annotations are intentionally open JSON. For example, the pinned compound-filter child alias includes unconstrained `object`, even though the prose describes recursive filters. The existing `DataVectorFilter` is a stronger optional typed alternative. The contracts do not interpret caller-authored JSON Schema, grader source strings, tool definitions, formulas or prompts.
- Unknown object members are accepted by default and preserved in the wire record. Choose `DataContractOptions { rejectUnknownFields: true }` to reject extras within closed record schemas. Duplicate keys are rejected in visited record/map objects. Open `Any` subtrees are not recursively constrained.
- Resource use is bounded by configurable maximum rule-graph recursion depth, including references and union branches (default 48, cap 128), total schema visits including all union attempts (default 100,000, cap 1,000,000), and visited container items (default 10,000, cap 100,000). Any bound violation fails closed. The validator receives an already parsed value or a buffered body; set the existing prepared-request response byte limit where available and choose an appropriate transport timeout for untrusted network payloads.
- Errors contain a structured kind and a schema JSON pointer. Declared field names and array indices may appear; unknown input keys and dynamic map keys are represented by `*`. Payload values are not included. `.NoUnionVariant` means no allowed branch matched; it does not expose any Python validation internals. Existing HTTP failures still surface separately as `SdkError`. A raw contract may accept JSON that the narrower typed SDK result cannot represent; success requires both checks in `.SendVerifiedRecord`.

The source annotations do not encode every field constraint in prose (ranges, service capabilities, dependent fields, resource existence, etc.). The generator intentionally fails on unsupported syntax/literal kinds or changed source fingerprints, rather than replacing unknown type information with Any. It does not reproduce Pydantic coercion, custom validators, defaults, class identity, assignment mutation semantics or Python exceptions.

## Reproduce and review changes

With Python 3.10+ (stdlib only), an explicit pinned Python checkout and this SDK checkout:

```console
python -B tools/GenerateDataContracts.py --python-sdk ../openai-python --output src/Models/DataContractCatalog.blood --check
python -B tools/GenerateDataContractFixtures.py --blood-sdk . --output tests/DataContractRouteTests.blood --shapes-output tests/DataContractShapeTests.blood --check
python -B tools/tests/TestDataContractGenerator.py
blood test 'contracts.*' 'contractroutes.*' 'contractshapes.*' --engine native
```

The generated fixtures use synthetic values derived from required fields and literal choices; they test valid shape traversal and missing-required negatives across 449 named entries and all 46 prepared route entrypoints with an injected offline transport. Handwritten negative tests exercise aliases, required nullable values, inherited optionality, discrimination, wrong primitives, request preflights, page schemas, extras and resource budgets. These complement the separate [field-name comparison audit](DataShapeAudit.md) and original route tests.

For an upstream change, obtain a verified checkout, inspect the reported source fingerprint and actual changed annotations/resources, update the reference and expected fingerprint explicitly, regenerate, and rerun native SDK/consumer checks. For a Blood update, follow [compatibility checks](Compatibility.md). There is no CI, automatic upgrade or live-provider test here.
