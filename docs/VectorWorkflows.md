# Vector store workflows

These seven helpers compose the [data resource operations](DataResources.md) and Files upload client. No live credentials are needed for the tests.

| Upstream vector store helper | Blood function |
| --- | --- |
| `files.create_and_poll` | `CreateAndPollVectorStoreFile` |
| `files.poll` | `PollVectorStoreFile` |
| `files.upload` | `UploadVectorStoreFile` |
| `files.upload_and_poll` | `UploadAndPollVectorStoreFile` |
| `file_batches.create_and_poll` | `CreateAndPollVectorStoreFileBatch` |
| `file_batches.poll` | `PollVectorStoreFileBatch` |
| `file_batches.upload_and_poll` | `UploadAndPollVectorStoreFileBatch` |

## Polling

A poller performs real SDK GETs until a file leaves `in_progress`, or until a batch's `file_counts.in_progress` reaches zero. A terminal failure is returned as an object: inspect its status and errors. Unfamiliar terminal statuses are preserved, not mapped to success. An HTTP or decoding failure is still a failure.

By default the first pending result's `openai-poll-after-ms` selects the delay; if absent the default is one second. Override it with `VectorPollOptions { pollIntervalMs: .Some(200) }`. The SDK rejects malformed server hints rather than spinning, and sends the upstream polling helper headers. For a monotonic time bound, pass `maxWaitMs: .Some(30_000)`. The maximum wait applies **after** uploading and attaching, and sleeping never exceeds the remaining wait. A request already in flight is not interrupted. With no maximum wait, a stalled operation can poll indefinitely. A timeout raises `VectorPollError.TimedOut`; SDK failures remain `SdkError`. No automatic cleanup or deletion of remote files is attempted.

## Uploading

`UploadVectorStoreFile` accepts a `MediaFile` containing a name, content type and bytes. It uploads with purpose `assistants` and attaches the resulting file ID. The batch helper additionally accepts pre-uploaded IDs and an explicit concurrency limit (default 5). It preserves input order for IDs and creates the batch only if all uploads succeeded. Successfully uploaded files can remain if another upload fails, just as with separate Files API calls.

All workflows require `http.Client`; pollers also require `std.sys.Clock` and concurrent bulk uploads `std.tasks.Tasks`. This interface exposes Blood effects rather than Python clients, futures, or filesystem path overloads. Provider-specific request overrides are not part of these convenience signatures. Run `blood test` to exercise multipart uploads, request ordering, timeouts, clamped sleeps, terminal failures, invalid headers and no-batch-on-failure with local fixtures.
