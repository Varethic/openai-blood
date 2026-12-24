# Bounded large media SSE events

Blood 0.0.21's native HTTP SSE parser limits a line to 1 MiB and an event's data to 4 MiB. The pinned Python SDK SSE decoder has no corresponding fixed limits, and image streams can contain much larger base64 JSON strings. This additive SDK parser supports larger frames with explicit finite limits.

`BoundedSdkSseParser` processes incremental byte slices and returns the existing HTTP `SseEvent` type. It handles split CR, LF, CRLF, first-line UTF-8 BOM, comments, multiple data lines, event names, persistent IDs and numeric retry metadata. The representation follows Blood HTTP defaults: an absent event name is `message` and metadata-only blocks do not dispatch API data events. This and finite limits are intentional stricter behavior than Python's raw decoder, which can emit metadata-only events. Invalid or over-limit parsing permanently closes the parser; EOF never invents a terminal event. Default limits are 16 MiB line, 32 MiB event data and 8 KiB metadata, configurable within finite maximums. The parser itself owns no transport.

```blood
let call = PrepareCheckedGenerateImages(
    ImageGenerationRequest { prompt: "draw an oak", stream: .Some(true) },
)?
let result = call.StreamPinned<ExactMediaGeneratedImageEvent>(
    config, .GeneratedImage, |event:PinnedMediaStreamEvent<ExactMediaGeneratedImageEvent>|->bool {
        // event.frame.data is original complete SSE JSON data.
        // event.value.raw and event.value.typed are separate views.
        true
    },
)?
```

For GeneratedImage, EditedImage and Transcription families the checked call must be an effective streaming request. It validates the request before dispatch and each original event's canonical wire shape before typed decoding. Alternatively, use `ConsumePinnedMediaEvents<T>` with an already opened successful response from another configured SDK client.

`PinnedMediaStreamOptions` controls total bytes, chunk size and event count, line/data/metadata bounds and raw JSON tree validation. An explicit per-call response byte limit caps the visitor as well. Cancellation is checked before dispatch and between reads/events using the Blood task service; a callback returning false is a normal consumer stop. The owned response closes on success, cancellation or failure. The expected terminal API event must arrive; malformed frames, wrong event tags, server error events and EOF without terminal fail closed. Error event data is available only via explicit rich error inspection. No automatic retry or prior frame replay occurs.

Offline fixtures check a 1.1 MB data line, event data over 4 MiB across multiple lines, split Unicode/BOM/CRLF, metadata, checked image/audio streams, duplicates, terminal/error/cancellation and limits. Ordinary streaming APIs remain available. No real provider, native TLS or production claim.
