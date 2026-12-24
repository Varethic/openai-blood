# Exact vector-store uploads

The earlier upload/attachment helpers remain unchanged. These additional typed workflows combine the pinned SDK's vector file upload convenience methods with existing exact Files response types, bounded structured tasks, and [verified exact data workflows](DataVerifiedWorkflows.md).

- `ExactUploadVectorStoreFile` uploads one caller-provided `MediaFile` using purpose `assistants`, then attaches the returned ID once. It does not poll.
- `ExactUploadAndPollVectorStoreFile` performs the same two explicit mutations and then uses the bounded retrieval poll.
- `ExactUploadAndPollVectorStoreFileBatch` uploads a bounded group of caller-provided files, joins every started request, and attaches at most one batch containing existing file IDs followed by the ordered successful new IDs. The default maximum concurrency is five, with a maximum of 256 and at most 2,000 total file IDs (the pinned batch limit). Any rejected, failed, or not-started upload prevents batch attachment. Existing IDs do not get uploaded again.

```blood
let contracts = openai.LoadPinnedDataContracts()?
let result = openai.ExactUploadAndPollVectorStoreFile(
    config, contracts, "vs-example",
    openai.MediaFile { filename:"example.txt", contentType:"text/plain", data:std.bytes.of_str("example text") },
    openai.ExactVectorAttachmentOptions {},
    openai.ExactPollPolicy { maxWaitMs:30_000 },
)?
```

`ExactVectorAttachmentOptions` preserves explicit null/omitted attributes and the native chunking union. The file upload uses the already implemented exact `MediaFile` multipart transport, and the subsequent attachment is validated against the pinned exact data contract. The workflow checks vector path, a positive explicitly selected vector poll interval, and static attachment settings before uploading; filenames, content types and allowed multipart header names are checked before any batch upload is dispatched. Multipart serialization itself remains bounded by the caller's input bytes and transport. Only caller-owned bytes are uploaded: the helper does not read arbitrary filesystem paths, fetch external references, or acquire credentials.

## Recoverable partial progress

Each upload outcome is an exact Files response plus raw wire metadata (`Uploaded`), a retained uploaded response with invalid ID/purpose/error status (`Rejected`), a detailed transport error (`Failed`), or `NotStarted` with a cancellation/earlier-failure reason. An upload is not automatically retried. A later attachment or polling failure retains the prior upload records and any checked attachment. A pre-cancelled token prevents dispatch; cancellation after upload stops attachment, and cancellation during polling stops further retrieval. The result records a remote file's creation and processing status separately; a terminal poll does not imply ingestion succeeded.

The batch helper returns one ordered outcome per input file, not just the first error. Already-started requests are joined after a sibling failure; they may have completed successfully, and those returned IDs stay available for explicit recovery. Cancellation signals are cooperative; a mutation already sent cannot be recalled. There is no automatic duplicate upload, batch creation, retry, file deletion or remote rollback. Recover using the successful IDs if a later step fails. A failed transport cannot prove that the remote operation did not occur.

This is Blood-native bounded task execution, not Python event-loop or file-object equivalence. The offline fixtures test the actual multipart purpose, upload/attachment sequence, identity preservation on failure, ordered batch IDs, cancellation, and prevention of a batch mutation on any failed upload. No real API, credentials, native TLS or external filesystem fixtures are used in the native test gate.
