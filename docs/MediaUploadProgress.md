# Bounded uploads with progress and explicit cancellation

For the pinned upload helper, the provider first reserves an Upload of a declared byte count, then receives ordered parts and a completion request containing their IDs and optional MD5. In addition to `UploadFileChunked` and `UploadPathChunked`, these variants use the same protocol with explicit progress and partial-failure reporting:

- `UploadReaderChunked(config, createRequest, onProgress, options)` consumes an injected [MediaInputReader](MediaInputs.md) whose total byte count the caller declares. `UploadReader` accepts the same source without a callback.
- `UploadBufferWithProgress(config, move file, purpose, onProgress, options, expiresAfter)` consumes a buffered file.
- `UploadPathWithProgress(config, path, contentType, purpose, onProgress, options)` opens a regular file and reads **one bounded part at a time**, checking source size and modification time around reads. The default basename and file size can be overridden/checked via `PathReaderUploadOptions`.

```blood
let result = UploadPathWithProgress(config, "/work/report.pdf", "application/pdf", "user_data",
    |tick: ReaderUploadTick| -> bool {
        // Continue after each acknowledged part; return false to stop.
        true
    },
    PathReaderUploadOptions {
        transfer: ReaderUploadOptions { partSize: 1048576, readSize: 65536 },
    })?
```

A progress callback is first invoked after reservation with zero committed bytes. Then it is invoked after each acknowledged part. It reports total and confirmed bytes, confirmed part count, and the latest part ID; it does not claim progress inside an in-flight HTTP request. Returning false stops subsequent reads/requests and returns `ReaderUploadOutcome.Cancelled { progress }` with the reservation ID and already confirmed IDs. An empty source produces a completion request with no parts.

Before any reservation, validate filename, MIME, requested part size (at most 64 MiB), per-read size (at most 16 MiB), part-count budget (default 10,000) and safe metadata. The source can deliver smaller chunks; short, oversized, stalled or overlong input never silently completes. Confirm EOF and the exact declared byte count, validate the server reservation identity/size/status, require fresh part IDs belonging to the same upload, and require a completed result with matching upload ID/byte count. The MD5 string, if supplied, is **forwarded rather than calculated**. Expiration can be supplied in the creation request or path/buffer options.

An API, source or response failure after reservation produces `ReaderUploadError.Interrupted` with the failed phase and a snapshot of confirmed progress. Detailed API status and body are available through the existing `PreparedFailure` when appropriate. A failure to obtain a valid reservation response is `Start` (the server may have acted even without an acknowledged result). Reader ownership remains with the caller; path readers close their own descriptor, including on failure or cancellation.

**No automatic replay, cancellation or rollback:** an unacknowledged part or completion might have reached the provider. Confirmed progress is not proof that an ambiguous request did not succeed, and is not an automatic resume token. Inspect provider state. To explicitly cancel a pending upload, call `CancelReaderUpload(config, progress)`; it performs the ordinary Cancel Upload API operation and returns the provider's actual result. This differs deliberately from an automatic cancellation policy and protects partial/uncertain server work.

Fixture tests exercise varied reader delivery, file mutation through an open descriptor, zero-byte uploads, wrong sizes, ordered parts/digest/expiry, progress, cancellation, malformed server IDs, HTTP failures and no unrequested replay/cleanup. `blood test tests/MediaReaderUploadTests.blood` uses only local capabilities and HTTP stubs; no live provider/native transport claims.
