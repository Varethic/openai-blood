# Opt-in pinned raw response validation

Typed decoding and original wire-shape validation answer different questions. The checked layer validates the original parsed JSON against canonical source annotations before separately decoding the selected DTO.

The generated 47 response/alias roots use pinned openai-python commit `3e432ed070623e8b2ea7e131d06b297ca0d36b73`: all indexed media exports except the request-only ImageInputReferenceParam (covered by [MediaRequestValidation.md](MediaRequestValidation.md)). Nested records, required/optional/nullable fields, closed and open string literals, tagged and untagged unions, arrays and typed dictionaries are checked. FileContent is a string alias; its pure shape accepts a JSON string value, but HTTP file content is normally raw bytes/text, not JSON.

```blood
let result = ReadPinnedMediaResponse<ExactMediaFileObject>(
    config, PrepareRetrieveFile("file-id")?, .FileObject,
)?
let typed = result.value.typed
let raw = result.value.raw
```

`ValidatePinnedMediaResponse` checks an already parsed value; `DecodePinnedMediaResponse<T>` accepts JSON text, `ValidatePinnedMediaHttp<T>` accepts an existing buffered HTTP response, and `checked.ReadPinned<T>` combines a checked request with raw response validation. Successful HTTP results retain status, headers and original response bytes. Malformed JSON or a wrong selected DTO yields a normal detailed parse error; `PinnedMediaResponseError` exposes a path and problem through explicit access, with a redacted printable message.

Choose the format-specific root for transcription/translation. Untagged response unions accept any valid canonical branch, so a simpler branch may accept unknown fields from a malformed verbose branch. Closed literals are checked, but provider-specific numerical ranges, Python/Pydantic coercion and service policy are not emulated.

Unknown named fields are allowed by default; set `rejectUnknownFields` to reject them. Typed dictionary entries (e.g. video error headers) allow arbitrary key names but check their value shape. Full raw-tree and schema traversal are each bounded by depth and node budgets; duplicate keys are rejected as WrongShape at the offending path, even inside unknown extensions.

```sh
python tools/tests/TestMediaResponseSchemas.py
python tools/GenerateMediaResponseSchemas.py --upstream /path/to/pinned/openai-python
blood test tests/MediaResponseSchemaTests.blood tests/MediaSchemaTreeTests.blood
```

The AST generator resolves relative imports and verifies all 47 canonical file hashes against the reviewed MediaTypeBindings audit. Unknown annotations fail generation, not silently widen to arbitrary JSON. Tests are offline and do not establish native TLS/live provider, Python runtime, or complete SDK behavioral equivalence.
