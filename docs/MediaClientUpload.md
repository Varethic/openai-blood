# Configured chunked upload

`UploadBytesWithClient` requires explicit filename and declared byte count, plus MIME type, purpose, and callback. `UploadPathWithClient` derives the basename and actual stat size unless explicit metadata is supplied. Both use the caller's configured `SdkClient` for creation, each part and completion, including safe client headers/query and timeouts. They allocate a bounded part at a time, respect actual source length and modification time, and release the path reader's owned descriptor before issuing completion. Cancellation by progress callback or a failed part leaves confirmed progress; no implicit cancellation/completion/replay is performed.

The default `ClientUploadMetadataPolicy.Exact` requires local source length, requested reservation bytes and provider reservation/completion byte counts to agree. **Only** explicit `.ProviderDeclared` opts into Python's authoritative caller-supplied metadata behavior, allowing declared and returned reservation/completion metadata to differ while keeping all source and chunk bounds intact. The report records `declaredBytes`, actual `progress.expectedBytes`/`confirmedBytes`, both server objects and `metadataMatchesSource`. A provider's completed status is not proof of local/declared integrity: inspect the flag, especially with compatibility mode. Do not imply an upload containing the declared number of bytes if the flag is false.

```blood
let result = UploadPathWithClient(client, "document.pdf", "application/pdf", "assistants", |tick:ReaderUploadTick|->bool {
    // tick.confirmedBytes is actual acknowledged source content.
    true
})?
```

No provider calls are made by the offline fixtures. This API does not emulate Python subclass monkeypatches to mutable module-wide default size/loggers, and does not automatically retry non-idempotent part or completion requests. Use existing strict `UploadReaderChunked` or `UploadPathWithProgress` if an explicit default avoids the metadata compatibility choice. See [MediaInputs.md](MediaInputs.md) and [MediaTransfer.md](MediaTransfer.md).
