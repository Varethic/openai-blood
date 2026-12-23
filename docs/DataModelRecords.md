# Reading what the server actually returned

`DataOperation.SendRecord(config)` buffers **one** successful HTTP response. The returned `DataModelRecord<T>` has the normal typed `model`, an inspectable `wire` JSON node, and `statusCode` / `requestId` if supplied by HTTP. It uses the same configuration, status checks and transport as `SendRaw`; it doesn't retry or issue a second request. `DataReply.ParseRecord()` does the same from an existing buffered response. For any SDK resource using the shared interface, use `PreparedRequest<T>.SendDataRecord(config)`. To parse offline use `ParseDataModelRecord<T>(jsonText)`.

```blood
let batch = openai.PrepareGetBatch("batch-id")?.SendRecord(config)?
let supplied = batch.wire.FieldsSet()?
let extra = batch.ModelExtra()?
if supplied.contains_str("metadata") && batch.wire.Field("metadata")? is .Null {
    // "metadata": null was present, rather than omitted.
}
if extra.contains("provider_detail") {
    // An extension wasn't silently dropped by decoding as Batch.
}
```

| Need | Use |
| --- | --- |
| Check field presence, including explicit nulls | `wire.Field("key")` returns `.Missing`, `.Null`, or `.Value(node)`. |
| Inspect nested arrays | `node.At(i)` has the same three states; an out-of-range index is missing. |
| Decode nested data | `node.As<T>()` returns a typed value; `node.AsRecord<T>()` retains its JSON too. |
| Ask which keys arrived | `node.FieldsSet()`, independent of typed defaults. |
| Read unknown server properties | `record.ModelExtra()` for the 64 included response/nested structures and page forms. Or use `node.ExceptFields(knownKeys)` with any object. |
| Forward logical JSON including provider extras | `node.Json()` / `node.Encode()`; unlike encoding the typed model, this retains absent vs null, nested data and JSON number values. |

Field traversal on the wrong JSON kind and mismatched typed decodes fail with `SdkError.InvalidResponse`, rather than appearing absent. The `DataModelWireShape` trait is extendable by custom models. The ordinary `Send` and typed values retain their previous semantics; this is opt-in because storing typed and raw data costs memory. Nodes are snapshots: mutating your separate typed model doesn't mutate the wire JSON. This is not byte-preserving (use the buffered raw body for whitespace or signatures), Pydantic reflection, or logging: provider extras and raw payloads may be sensitive.

## Typed Evals sampling tools

Evals' Responses sampling references the stable Responses tool union; Chat sampling takes a different function-tool shape. `DataEvalResponsesSampling.TypedTools()` and `.WithTypedTools(...)` translate between the open wire field and `DataEvalTool`, a discriminated union backed by the SDK's 18 existing stable Responses parameter structs. Known variants validate their tag and required fields; dated web-search aliases are supported. A properly tagged, unknown provider tool is returned as `.Provider(value)` without data loss. A known tool with a malformed payload is an error, not a provider extension. Known variants model the fields of the pin; use the wire record for unmodeled future fields on those variants.

```blood
let tool: openai.DataEvalTool = .FileSearch(openai.ResponseToolParamShapeFileSearchToolParam {
    vectorStoreIds: ["vs-example"],
})
let sampling = (openai.DataEvalResponsesSampling {}).WithTypedTools(.Some([tool]))?
let noTools = sampling.WithTypedTools(.Some([]))?  // explicit empty list
let inherit = sampling.WithTypedTools(.None)?      // omit the tools field
```

The grader, Evals Chat and Evals Responses sampling types share `.WithReasoning(.Value(.High))` / `.KnownReasoning()` and the pinned seven `ChatReasoningEffort` levels. Outgoing `.Null` and `.Missing` remain distinct. `NewGraderEvalItem(role, content)` enforces the four roles permitted by `EvalItem`; the looser simple-message variant may still use provider-defined role strings. Nested tool configuration and caller-authored JSON schemas can still be open JSON; this does not imply every nested Python type is statically modeled. No helper executes a tool.

See [job schemas](JobSchemas.md), [prepared data operations](PreparedDataOperations.md), and [stable Responses shape catalog](ResponseShapeCatalog.md).
