# Known data variants

The original functions in [Data resources](DataResources.md) preserve open-ended unions as `std.json.Value`. The additional typed entry points below let Blood check known shapes when constructing requests, and reject unfamiliar discriminators when decoding a response. Choose the original function when a compatible provider adds variants that the pinned version doesn't yet know.

| Area | Typed operations | Supported nested variants |
| --- | --- | --- |
| Vector stores | `CreateTypedVectorStore`, `SearchTypedVectorStore`, `CreateTypedVectorStoreFile`, `GetTypedVectorStoreFile`, `UpdateTypedVectorStoreFile`, `CreateTypedVectorStoreFileBatch` | Single/multiple queries; recursive AND/OR and all eight comparison filters; mixed string/number arrays; boolean/number/string attributes; auto/static request chunking and static/other response chunking. |
| Evals | `CreateTypedEval`, `GetTypedEval`, `CreateTypedEvalRun`, `GetTypedEvalRun` | Custom, logs and stored-completion evaluation definitions; JSONL, Chat Completions, and Responses runs with different source types; file-ID and inline row data; sampling, format, input messages and grading criteria. |
| Fine-tuning | `CreateTypedFineTuningJob`, `GetTypedFineTuningJob`, `RunTypedFineTuningGrader`, `ValidateTypedFineTuningGrader` | Supervised, DPO and reinforcement settings; integer/float or literal `"auto"` hyperparameters; string check, text similarity, Python, score-model, label-model and multi-graders in their respective upstream contexts. Grader source is serialized as data; the SDK never executes it. |

```blood
let req = openai.DataTypedSearchRequest {
    query: .Text("billing"),
    filters: .Some(.Compare { op: .Eq, key: "published", value: .Bool(true) }),
}
let hits = openai.SearchTypedVectorStore(config, "vs-example", req)?
```

Grader messages accept text, typed multimodal content blocks, or lists of text and typed blocks. Numerical vector attributes use `std.json.Number` to avoid rounding large integer values. Known discriminator/metric spellings are checked on decoding. Arbitrary user JSON schemas, eval row content, and heterogeneous Responses tools intentionally remain JSON. These types do not implement Python/Pydantic validation or every provider extension. Construct optional nullable fields with outer `.None` to omit them or `.Some(.None)` to transmit JSON null. Reading JSON into a nested `Option` does not preserve the distinction between an absent field and one explicitly null; use the raw body if that distinction matters.
