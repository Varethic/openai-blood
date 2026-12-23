# Videos

These methods implement the **historical compatibility surface** in the pinned Python SDK. Its Videos resource marks this API deprecated and gives September 24, 2026 as its scheduled shutdown date. An offline route passing does not mean a provider still offers it.

- Create a job with `CreateVideo` using optional file data, an image file ID or an image URL as a reference. Read with `RetrieveVideo`, page through `ListVideos`, or remove with `DeleteVideo`.
- `EditVideo` and `ExtendVideo` accept an uploaded clip or a typed existing video ID; `RemixVideo` takes JSON.
- `CreateVideoCharacter` and `GetVideoCharacter` use the character subresource.
- `DownloadVideoContent` returns exact bytes, optionally selecting a thumbnail or spritesheet. `OpenVideoContent` instead returns a streamed response; the caller must close its body.
- `PollVideo` and `CreateVideoAndPoll` return terminal completed **or failed** jobs. They send the pinned polling-helper headers and respect an explicit interval or the first valid server polling hint (otherwise 1 second), reusing that interval for subsequent polls. Scheduled waiting is bounded; the HTTP transport has its own request timeout. Inspect `status` and `error`, not only whether the request succeeded.

Run `blood test tests/MediaVideosTests.blood` for exact mock routes, multipart references, binary bodies, terminal failures and timeout coverage. Real video generation is not a test prerequisite.
