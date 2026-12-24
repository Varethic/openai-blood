# Opt-in pinned media request validation

This layer uses the canonical TypedDict request definitions from openai-python commit `3e432ed070623e8b2ea7e131d06b297ca0d36b73`. It checks the **request wire shape**, not provider-specific runtime policy, pricing, deployment availability, or Python's coercion/runtime behavior. Existing permissive media methods are unchanged.

## Checked prepared calls

Every pinned media request/query family has an opt-in checked constructor: Files, Upload creation/parts/completion, provenance, Images generation/edit/variation (including explicit attachment sequences), Audio transcription/translation/speech, voices and voice consent creation/update, and Videos creation/edit/extension/remix/character. The four scalar query families (file list, voice consent list, video list, video content variant) also have checked constructors.

```blood
let checked = PrepareCheckedGenerateImages(
    ImageGenerationRequest { prompt: "draw an oak", outputFormat: .Some("png") },
)?
let result = checked.ReadExact<ExactMediaImagesResponse>(config)?
```

A `PinnedMediaCall` owns its prepared plan and call options. It can render a request, send a buffered raw response (`SendRaw`), open an owned stream (`Open`), decode a typed JSON result (`Read<T>`), or retain an exact typed view plus original JSON/bytes (`ReadExact<T>`). It also converts to an `AzureMediaRequest<T>` without sending. Credentials are only supplied when building/sending through the chosen client. Re-prepare to change the checked body or options.

Validation occurs **after** applying top-level `extraBody` replacements. Actual multipart file slots are taken from the prepared plan; a replacement that removes a required attachment fails instead of silently claiming valid input. Stream/body overrides also set the corresponding event-stream or binary Accept default. Scalar query constructors check actual effective `extraQuery` overrides, including repeated scalar fields and integer lexical values; before ordinary SDK dispatch they recheck inherited `SdkConfig.defaultQuery` too. Unknown repeated provider extension query pairs remain unchanged unless strict unknown-field rejection is selected. Azure-specific routing query values are governed by [Azure's validation rules](AzureOptions.md).

## Pure shape validation

Use `ValidatePinnedMediaRequest(kind, body, attachmentNames, options)` for custom payloads and `ValidatePinnedMediaTyped<T>` for a serializable typed object. Attachment names are declared separately from JSON; they represent the actual multipart **root field names** (for example `file`, `image`, `video`). The validator rejects missing file slots, unknown file slots, JSON/file conflicts for the same field, wrong literal values, missing fields, non-nullable null values, malformed union branches and nested array elements.

The 23 generated request/query roots follow the Python source declarations, including image streaming/nonstreaming variants, image file/reference inputs, speech voice ID objects, transcription VAD objects, voice prompt/sample discriminants, video file or typed reference objects, file upload purpose and expiration, and format/model/literal choices. A canonical union that includes arbitrary `str` remains open to newer provider identifiers; a closed literal union does not become open silently.

By default, unknown JSON fields remain available for forward-compatible providers. Select `PinnedMediaValidationOptions { rejectUnknownFields: true }` to reject them as well. The whole parsed JSON tree (including forward-compatible unknown subtrees) and the schema traversal are each bounded by `maxDepth` and `maxNodes`. Duplicate property names and inconsistent object storage are rejected as WrongShape at the offending property/path, rather than allowing an ambiguous later serialization. An error exposes a JSON-pointer-like path and issue kind through explicit field access; its ordinary printable message does not contain caller data. Byte and request-body size limits are separate controls.

Python unbounded integer annotations are checked as integer JSON lexemes (not numeric string or fractional coercion); normal Blood request DTOs still have finite integer ranges. Missing optional keys remain distinct from explicit null in raw JSON. Multipart null encoding and HTTP transport behavior are governed by the media encoder; see [MediaRequests.md](MediaRequests.md). JSON requests retain explicit null. HTTP transport bounds are separate. The validator does not impose undocumented service-side numeric ranges.

## Reproducible generation and verification

```sh
python tools/tests/TestMediaRequestSchemas.py
python tools/GenerateMediaRequestSchemas.py --upstream /path/to/pinned/openai-python
blood test tests/MediaRequestSchemaTests.blood tests/MediaCheckedRequestTests.blood
```

The generator checks all 33 canonical Python source hashes against the reviewed MediaTypeBindings manifest and emits deterministic Blood schemas with a source fingerprint. When updating the upstream pin, review and regenerate the shape audit before regenerating this request schema. Unknown canonical annotations fail generation rather than silently becoming arbitrary JSON. Fixture tests cover valid and invalid forms for all 23 roots, nested literals, optional/nullable fields, unions, file attachments, bounds, and actual prepared wire parity. See [MediaShapeAudit.md](MediaShapeAudit.md) for the separate response/nested declaration crosswalk. All tests are offline; native production TLS, Python async runtime, and live provider acceptance are not claimed.
