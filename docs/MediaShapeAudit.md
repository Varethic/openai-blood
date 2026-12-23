# Media wire-shape verification

This scoped audit targets openai-python commit `3e432ed070623e8b2ea7e131d06b297ca0d36b73`, not a live service or a Python interpreter. See [MediaTypeBindings.json](MediaTypeBindings.json) for the machine-readable canonical source path, symbol, ordinary binding, optional exact binding, field/type/required/null mapping, literal/discriminant checks and per-source SHA-256.

- 48 indexed public media references: 7 actual same-name declarations and 41 alternative representations (including intentional shared shapes and literal/union representations).
- 32 response records/union branches, 24 additional nested response records/branches, and 24 request records; 427 audited wire-field occurrences with requiredness comparisons.
- 52 closed wire-literal occurrences checked against the exact Blood enum or tagged branch. Six tagged union aliases verify the upstream members and `type` discriminator sets.
- 15 other request-class shapes mapped through explicit function arguments or attachments, distinguished from the AST record checks. Their encoding is covered by the operation fixtures.

Existing convenient media models remain forward-compatible with provider strings and permissive optional fields. The additive `ExactMedia…` response records validate closed pinned literals, nested media usage/provenance/video-error/deletion discriminants, and required fields. Choose them via a prepared operation rather than being forced to use strict decoding:

```blood
let plan = PrepareRetrieveFile("file-id")?
let result = ReadExactMediaCall<ExactMediaFileObject>(config, plan)?
let typed = result.value.typed
// result.response.body is the original response bytes.
// result.value.raw preserves extra properties and explicit JSON null.
let expiry = result.value.Presence([MediaPropertyPath.Key { name: "expires_at" }])
```

For image/audio streams use `StreamExactGeneratedImageEvents`, `StreamExactEditedImageEvents` or `StreamExactTranscriptionEvents`; these require branch-specific fields and validate closed event literals. The audio completion-event usage is token accounting only, while verbose transcription usage is duration accounting only. `CreateExactTranscription` supports JSON, verbose, diarized, or text/SRT/VTT results using the effective requested response format. `ImageInputReferenceParam` is a direct dictionary-style media reference; use `PrepareCreateVideoWithImageReference` or `CreateVideoWithImageReference` for its two separately optional nested fields.

Verification commands, using the pinned Python source extracted/checked out locally:

```sh
python tools/tests/TestMediaShapes.py
python tools/AuditMediaShapes.py --upstream /path/to/pinned/openai-python
blood test tests/MediaExactFileTests.blood tests/MediaExactImageTests.blood tests/MediaExactAudioTests.blood tests/MediaExactVideoTests.blood tests/MediaExactOperationTests.blood
```

The exact native fixtures exercise valid shapes, each selected required field missing/null, wrong literals and nested invalid branches, split SSE, raw presence, response metadata and reference wire encoding. The AST tool checks declared field names, requiredness, literal sets and structural family annotations. It does not prove every nested constraint, numerical range, Pydantic coercion or provider validation rule. Blood machine-sized integers constrain representations compared with Python's arbitrary-size integers. Request `Option` fields commonly omit absent values; external nullable/raw extensions can use `MediaCallOptions.extraBody`. The records and their original JSON preserve different views by design. Neither the named crosswalk counts nor these mock tests establish full SDK/runtime parity, native TLS, or live service interoperability.
