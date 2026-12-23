# Shared public model identifiers and reasoning

These types reflect the schemas at the [pinned OpenAI Python revision](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types). They do not assert which models a live provider currently serves.

## Known and open model names

- `ChatModel` (93 literal names), `EmbeddingModel` (3), and `ModerationModel` (4) are native Blood string-enum representations of their pinned literal sets. The SDK retains the original extensible string request model fields; `.WithKnownModel(...)` is an optional typed convenience.
- `AllModels` represents the pinned open string union: a known Chat literal, a known additional Responses literal (31), or an arbitrary provider string. Both known variants encode as single JSON strings; unknown values preserve their exact string. `ParseResponsesModel` returns the same representation because the pinned AllModels and ResponsesModel unions have identical domains. It is an actual shared wire representation, not a new nominal alias class.
- `OAuthErrorCode` distinguishes the two pinned known strings from an unknown provider code and preserves all strings.

To reproduce the exact model literals and fixture source in a new output directory:

```sh
python tools/GenerateCommonModelTypes.py /path/to/openai-python-pinned.tar.gz /path/to/new-output
```

The stdlib-only generator parses pinned type annotations with Python's AST; it does not import upstream Python modules or run upstream code.

## Reasoning

`Reasoning` is the public response schema with six top-level properties: context, effort, experimental persistent reasoning, legacy generateSummary, mode, and summary. Known context, effort and summary literals are typed; the execution mode preserves new string values. Experimental persistence has a strictly typed required 24-hour deadline.

`ReasoningParams` models the request schema separately: the nullable optional context, effort, generateSummary and summary use the shared `DataOptionalField<T>` missing/null/value representation. Optional non-null experimental and mode fields reject an explicit JSON null; the nested persistent configuration rejects null and requires its known deadline. `EncodeReasoningParams` returns a JSON value that can be supplied to a compatible typed Responses request without dropping explicit null fields.

```blood
let reasoning = openai.ReasoningParams {
    effort: .Null,
    summary: .Value(.Detailed),
    experimental: .Some(openai.ReasoningExperimentalParams {
        persistent: .Some(openai.ReasoningPersistent {
            deadline: .Hours24,
        }),
    }),
}
let wire = openai.EncodeReasoningParams(reasoning)?
```

Persistent reasoning eligibility and behavior depend on the service and model; the codec does not automatically enable tools, alter deadlines, or execute requests.

Native offline tests cover every generated literal, strict and open model string codecs, OAuth code extension preservation, typed request helpers, Reasoning response fields and malformed values, explicit null vs omission, and required/non-null nested request semantics. The source remains independent from live API availability.
