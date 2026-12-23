# Images

`GenerateImages(config, ImageGenerationRequest { prompt: "draw an oak tree" })` sends JSON to `POST /images/generations`. `EditImages` accepts typed reference objects in its request; attachments in `ImageEditFiles` switch it to multipart. `CreateImageVariation` takes one `MediaFile` and variation options. All three return `ImagesResponse` with optional image data, usage, and provider metadata.

`StreamGeneratedImages` and `StreamEditedImages` enable streaming and invoke a callback for each decoded `ImageStreamEvent`. Returning `false` cancels and closes the body. A valid terminal event returns `MediaEventFinish.Completed`; malformed SSE, wrong media type and premature EOF return `SdkError.InvalidResponse`. Files and multipart bodies are buffered. No route was tested with a live provider.

Run `blood test tests/MediaImagesTests.blood` for recorded-wire JSON/multipart, split SSE, cancellation, malformed/truncated stream, handle-closure and optional field tests.
