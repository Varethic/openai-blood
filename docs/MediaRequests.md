# Raw responses and request options

Every raw/streaming resource method for Files, Uploads, Parts, Content Provenance Checks, Images, Audio, and Videos in the pinned Python SDK has a typed `Prepare…` function. Use the same Blood operation name as the usual convenience function, prefixed by `Prepare` and without the client configuration argument. Preparing a request does not open a connection or read credentials.

```blood
let plan = PrepareGenerateImages(ImageGenerationRequest { prompt: "draw an oak tree" })?
let opts = MediaCallOptions {
    extraHeaders: [QueryParam { name: "X-Client-Request-Id", value: "example-request" }]
}
let raw = SendMediaCall(config, plan, opts)?
let requestId = raw.headers.get("x-request-id")
let images = raw.json<ImagesResponse>()?
```

- `SendMediaCall`: buffered HTTP status, headers and untouched body bytes.
- `OpenMediaCall`: unbuffered response body, including SSE or binary bytes. Always close the linear handle after reading; `SaveMediaBody` can take ownership to write a new file.
- `ReadMediaCall<T>`: decode a JSON success body into a caller-selected type. Use the normal typed operations or raw bytes for non-JSON formats.
- `BuildMediaCall`: render an HTTP request without sending. Treat the result as sensitive because its headers contain authentication; do not log it.
- `MediaCallOptions`: per-call timeout phases, response byte bound, extra headers from the SDK allowlist, extra query pairs and optional structured JSON body additions. Extra query keys replace matching original keys; repeated values survive. Extra body keys override the original request at the top level (including explicit null in JSON); multipart options flatten using bracket notation, omit null values (including null array items) as the pinned Python Querystring serializer does, retain explicit empty strings, and preserve unrelated file data. A GET or DELETE cannot acquire a request body through these options.
- HTTP failures raise an SDK status error. Opening an unsuccessful response closes its body. A non-2xx payload is not exposed through the ordinary typed convenience result. Authorization overrides are rejected; keep the key in the configuration instead.

The 34 endpoint tests in `tests/MediaPlan*Tests.blood` compare each buffered and unbuffered wrapper to the typed operation's exact HTTP method, target, Accept/Content-Type and bytes. `tests/MediaOptionsTests.blood` checks per-call overrides, binary multipart data, credentials, malformed input and response lifecycle. Helpers that orchestrate multiple HTTP calls (for example `CreateVideoAndPoll`) do not have a Python raw-response wrapper; prepare the individual requests when finer control is needed.
