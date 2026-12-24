# Media plans with the general SDK client

All credential-free media route planners can convert to the shared `PreparedRequest<T>` interface without changing request body bytes, multipart boundary, route, ordered queries, media Accept, per-call headers, timeout or byte limit.

```blood
let request = PrepareCreateTranscription(file, TranscriptionRequest { model: "whisper-1" })?
    .Prepared<ExactMediaAudioTranscription>()?
let result = client.Send(request)?
```

Choose the response type that fits the route and requested format. Use a buffered raw response for binary files, media, or non-JSON text, or use an owned opened body and the media byte/text/line visitors. The conversion is local serialization only; the returned operation does not store an API key or endpoint host. Supply those only through the selected SDK client. Protected headers such as authorization, Host, Content-Type and framing cannot be introduced via media extra headers. Custom allowed header names are still checked against the actual client's custom-header policy.

A checked media call also offers `checked.Prepared<T>()`. It transfers the body and call-query values that were already validated. The resulting generic operation is deliberately no longer an immutable strict media call: later generic body/query overrides and inherited configuration are governed by the general client validation, not the pinned media schema. Use the checked call directly to retain its final effective query validation.

Shared [client instructions](SdkClient.md) describe the client copy/configuration, detailed errors and retry policy. General prepared-request tasks can run media requests concurrently, preserving order, failure slots, binary response bytes and per-call limits. Only buffered results cross these task boundaries, not a live opened body. All fixtures are offline; adapters and native runtime versions must still be reviewed before production use.

See [MediaRequestValidation.md](MediaRequestValidation.md) for checked calls, [MediaInput.md](MediaInputs.md) for file inputs and [MediaDownload.md](MediaDownloads.md) for owned response bodies.
