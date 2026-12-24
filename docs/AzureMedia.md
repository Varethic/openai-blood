# Azure media requests

The [versioned Azure adapter](Azure.md) accepts the SDK’s existing image, audio, file, upload, video and provenance request plans. This is a **client-side** routing and serialization feature; it does not mean every resource or model is offered by Azure or by your chosen API version.

```blood
let plan = PrepareCreateTranscription(
    MediaFile { filename: "sample.wav", data: wavBytes, contentType: "audio/wav" },
    TranscriptionRequest { model: "my-audio-deployment" },
)?
let op = PrepareAzureMedia<AudioTranscription>(plan)?
let text = op.Send(client)?.text
```

- Pass `MediaCallOptions` as the second argument to `PrepareAzureMedia`; the same JSON/multipart encoders and credential-free prepared bridge are used as in [ordinary media calls](MediaRequests.md). Safe custom header names are allowed in the plan structure, but sending/building requires the actual Azure client to opt in with `AzureDefaults.allowCustomHeaders`. Protected authentication and framing names are refused during preparation regardless of any later configuration.
- A fixed Azure resource deployment takes precedence. Otherwise the adapter reads the effective JSON model or the original typed multipart model field, including overrides. It never scans file contents to choose a destination.
- Use `SendRaw` for buffered binary/text, or `Open` for a linear response body; always close the body. For rotating credentials, use the corresponding `BuildWithProvider`, `SendWithProvider`, `SendRawWithProvider`, or `OpenWithProvider` with a validated `AzureConnection`.
- The plan contains the request body, potentially including user-provided media. Treat it as private; it contains no Azure credentials until a caller explicitly builds or sends a request.

Offline fixture tests validate image generation, audio-file multipart encoding, resource-root file content, JSON/multipart overrides, headers, binary bytes and body ownership. No requests were sent to an Azure service.
