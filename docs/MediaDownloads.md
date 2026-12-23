# Binary response bodies and text iteration

The Python SDK's buffered file/speech/video response and streaming-response wrappers expose byte, text and line iteration, JSON decoding, and file writes. The Blood SDK keeps HTTP ownership explicit: normal byte-returning calls preserve the full `http.ClientResponse`; `OpenFileContent`, `OpenSpeech`, `OpenVideoContent` or `OpenMediaCall` return an owned, linear `http.OpenedResponse`.

For stream helpers, choose:

| Need | API |
| --- | --- |
| Process byte chunks without buffering all content | `VisitMediaBytes(move opened, callback, options)` |
| Process UTF-8 text incrementally | `VisitMediaText(move opened, callback, options)` |
| Process universal-newline-delimited UTF-8 lines | `VisitMediaLines(move opened, callback, options)` |
| Buffer status, headers and exact content bytes | `BufferMediaBody(move opened, options)`, then `.Text()` or `.Json<T>()` |
| Write to a caller-owned descriptor | `WriteMediaBodyToDescriptor(move opened, fd, options)` |
| Save content to a **new** file | `SaveMediaBody` for a stream, `SaveBufferedMedia` for buffered content |

```blood
let body = OpenFileContent(config, "file-id")?
let result = VisitMediaLines(move body, |line: str| -> bool {
    // Handle a complete line. Return false to stop and close.
    true
}, MediaTextOptions { read: MediaReadOptions { chunkSize: 4096, maxBytes: 8_388_608 } })?
```

The result contains HTTP status, response headers, bytes read from the transport and a `Complete` or `Cancelled` outcome. Returning false stops immediately; bytes already read in the current chunk count toward the result even if later lines in that chunk are not delivered. Each helper consumes and closes the owned HTTP response, including on failed status, size bounds, malformed text, callback cancellation or disk error. A failed visitor does not undo earlier callback work.

Text helpers retain only incomplete UTF-8 scalars across transport chunk boundaries. Strict UTF-8 is the default; select `MediaUtf8Policy.ReplaceInvalid` for replacement characters instead. Universal lines handle CR, LF, CRLF, VT, FF, FS/GS/RS, NEL and Unicode line/paragraph separators. Terminators are not delivered; empty lines inside the stream are preserved, with no phantom line after the trailing terminator. `maxLineBytes` (default 1 MiB) caps partial line buffering. Other character encodings and Python codec-registry behavior are not emulated; consume bytes when exact encoding is unknown.

The maximum total bytes and requested chunk size are bounded by `MediaReadOptions` (defaults 512 MiB and 64 KiB). Byte helpers preserve the entity bytes delivered by the injected HTTP transport, not necessarily compressed on-the-wire packets. The descriptor writer leaves the caller's descriptor open and may leave partial output on failure; path-saving helpers refuse overwrites and attempt to remove incomplete newly created files. No live or native TLS/transport interoperability is claimed.

Test: `blood test tests/MediaDownloadTests.blood` (split binary/UTF-8, invalid/truncated text, universal line separators, exact metadata, cancellation, bounds, descriptor and filesystem behavior).
