# Lossless JSON response envelope

`OpenAIJsonEnvelope<T>` extends the existing [DataModelRecord](DataModelRecords.md)
instead of introducing another wire representation. It retains the exact
original UTF-8 body text and a typed model with its original logical JSON
node, plus status and request ID when obtained through HTTP.

- `ParseOpenAIJsonEnvelope<T>(text)` parses a local body.
- `PreparedRequest<T>.SendJsonEnvelope(config)` and
  `SendJsonEnvelopeDetailed(config)` send the same prepared request once.
  Invalid UTF-8 or typed JSON is reported; use raw response APIs for arbitrary
  binary bodies.
- `Reproject<T,U>()` creates a new native type view from the unchanged original
  text without sending another request.
- Existing `record.wire.Field`, `At`, `FieldsSet`, `ExceptFields`,
  and `As<T>` continue to work. New `AtPath` accepts explicit key/index
  segments and preserves the missing/null/value distinction. Traversal into
  an explicit null or the wrong container type is invalid, rather than silently
  fabricating a field.
- `record.ModelExtra()` reports unknown original fields when the native
  model implements the shared `DataModelWireShape`. The strict Common AI
  graph now provides 125 record inventories, 14 closed record-union inventories
  (selecting the actual union branch), and one parsed Chat wrapper. These
  are generated from [the pinned wire catalog](CommonTypedAI.json);
  they do not add nominal public type references.
- `TypedEmbeddingPlan.SendJsonEnvelope` / `SendJsonEnvelopeDetailed` apply
  the default embedding post-parser to the model while preserving the original
  base64 text and wire node.
- `TypedChatParsePlan.SendParsedJsonEnvelope` applies the structured native
  Chat parser while preserving the provider's original extra fields,
  missing/null distinction, exact text and response metadata.

Only the requested response body and its status/request ID are retained here;
there is no automatic logging, credential storage or retention policy. A
caller handling private responses is responsible for the data it chooses
to store or share. The envelope does not emulate arbitrary Pydantic model
coercion or mutate the raw provider JSON.

The native fixtures exercise these methods in a separate consumer package,
including detailed error responses, single-call transport, post-parsing,
exact text, extra fields, selected union-arm fields and nested wire paths.
