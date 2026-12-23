# Rechecking data and job models against openai-python

The field auditor compares the **serialized names** of selected Batch, fine-tuning, eval and vector-store models. A Python attribute and its wire key can differ. For example, Python calls the grader token map `api_model_grader_token_usage_per_model` but the service sends `model_grader_token_usage_per_model`. Comparing attribute names alone misses that mistake.

Run from this repository, with a separate local copy of [the reference revision of openai-python](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73):

```console
python -B tools/AuditDataShapes.py --python-sdk ../openai-python --blood-sdk .
python -B tools/tests/TestDataShapes.py
```

Python **3.10 or newer**, standard library only. The comparator does **not** import or install either SDK, contact GitHub/the API, read repository history, inspect environmental credentials, create files, or use CI. It reads only its explicit model/route sources and the reference API index. `-B` also disables Python bytecode caches. Do not point the arguments at a home directory: provide the two checkout roots.

## Read the result

| Group | Pairs | Pinned field occurrences | Expected mapping |
| --- | ---: | ---: | --- |
| Request/query | 26 | 96 | 93 Blood members plus 3 path arguments, checked against the encoder and route template |
| Response/model | 41 | 263 | 263 matching wire names |
| Selected nested aliases | 5 | 38 | Grader error flags and per-model usage across four eval run response aliases |

The count is **per named upstream shape**: e.g. four API response class names can map to one equivalent Blood struct. Counts aren't route counts, unique wire keys, or a percentage of the upstream SDK.

The source fingerprint covers 67 explicitly mapped upstream source files plus `api.md`; CRLF and LF compare equally. The pinned input fingerprint is `4fbef6cf94e1f18071a0c03a235349222460e686c6342c623fc1599e00a74438`. This comparison certifies only those file contents, not the provenance of an entire checkout. Blood wire keys use `@std.Json(rename: ...)`; Python keys use literal field-level `FieldInfo`/`Field`/`PropertyInfo` aliases where present. Inputs with unsupported syntax fail for manual review.

- Exit **0**: the mapped wire names match and reference inputs match the pin (or drift was explicitly permitted).
- Exit **1**: known members differ, or the source fingerprint differs from the pin. See `missing` and `extra` per shape.
- Exit **2**: input missing, unsupported or unreadable; this is **not** a passing audit.
- Add `--json` for the full per-pair report. It goes to standard output; you choose whether and where to save it.

## Reviewing a new upstream revision

Run the same command against the new local checkout. A changed fingerprint is expected. Use `--allow-upstream-change` only to continue comparing the **existing** shape map; it does not accept missing/extra members or redefine the pinned baseline. Check the new API index for operations and models not in the old map, inspect the actual diff, update the map and fingerprint deliberately, then run the model/endpoint tests with the chosen Blood version.

This is deliberately narrower than an SDK parity proof. It cannot prove all nested types, default behavior, required/null semantics, HTTP behavior, Python runtime features, or model availability. The Blood codec regressions in `tests/DataAliasTests.blood` specifically check required grader fields, optional server details and the eval model-name alias. Native tests, the public parity inventory and a human review still matter.

### Migration of formerly mislabeled members

Blood's public member spelling stays `apiModelGraderTokenUsagePerModel`, but it reads/writes the real **model_grader_token_usage_per_model** key as a required map. The corresponding three `apiModelGrader*Error` flags are required booleans; `apiModelGraderServerErrorDetails` stays optional. `EvalRunPerModelUsage.runModelName` reads/writes the required **model_name** string. Code that previously checked the map, flags or model name with `.Some(...)` should read the value directly. A provider payload omitting required members is rejected rather than silently decoded with missing values.
