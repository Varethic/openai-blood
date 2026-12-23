# File, buffer and reader inputs

The pinned Python SDK accepts a binary stream or bytes, a path, and multipart tuples carrying an optional filename, content type and part headers. The Blood SDK exposes the same input forms explicitly without overloading runtime Python objects. All helpers produce an ordinary `MediaFile`, usable by existing Files, Upload Parts, Images, Audio, Video, Containers, Agent files and other multipart calls.

```blood
let fromDisk = MediaFileFromPath("/work/report.pdf")?
let fromBytes = MediaFileFromBytes(pdfBytes, MediaInputOptions {
    filename: .Named { value: "report.pdf" },
    contentType: .Explicit { value: "application/pdf" },
    headers: [QueryParam { name: "Content-ID", value: "document-1" }],
})?
let result = CreateFile(config, fromBytes, "user_data")?
```

| Python file form | Blood representation |
| --- | --- |
| `bytes` | `MediaFileFromBytes(data)`, default name `upload` |
| `PathLike` | `MediaFileFromPath(path)`, inferred basename/type |
| `IO[bytes]` over a regular file | `MediaFileFromDescriptor(fd, basename, offset, length, options)` |
| Binary reader/file-like stream | `MediaFileFromReader(name, options)` with an injected `MediaInputReader` |
| `(filename, data)` | `MediaInputOptions.filename = .Named { value: filename }` |
| `(None, data)` | `filename = .Omit`; default inferred content type is also omitted |
| `(filename, data, content_type)` | `contentType = .Explicit { value: ... }` or `.Infer` / `.Omit` |
| `(filename, data, content_type, headers)` | `headers = [QueryParam { name: ..., value: ... }]` |

**Ownership and size:** Readers are supplied through an explicit capability. Each read reports bytes and whether EOF was reached; a reader must not return more than requested or stall with an empty nonterminal chunk. The caller owns that reader's lifecycle. The descriptor helper borrows a regular file, leaves its position untouched, reads the requested slice and never closes a caller-owned descriptor. The path helper opens and closes its own descriptor. Both check file size/mtime across reading. Inputs are buffered up to the caller's `maxBytes` limit (default 512 MiB); `readSize` bounds individual reads (default 64 KiB). Use [chunked path uploads](MediaTransfer.md) for genuinely large files. Native streaming multipart request bodies are not claimed.

**Metadata:** Common MIME types are inferred deterministically from the filename's extension (including Unicode filenames); unknown types default to `application/octet-stream`. You can explicitly override or omit content type, including safe MIME parameters. The encoder preserves binary bytes and safe custom part headers in order. It rejects CR/LF/control injection, duplicate case-insensitive part headers, unsafe path-like filenames and caller overrides of auth, Host, multipart framing or hop-by-hop headers. Filename/content type use dedicated options. Multipart boundary selection checks values, file data and part metadata.

Tests: `blood test tests/MediaInputTests.blood tests/MediaMultipartTests.blood`. Fixtures use MemoryFS, injected readers and HTTP stubs, not live providers. The original `MediaFile` constructor defaults and multipart body format are unchanged. Python classes, interpreter-specific file objects and its operating-system MIME registry are not literally emulated.
