# Prepared HTTP requests and API errors

Use `PreparedRequest<T>` when you need to inspect a response, read it incrementally, customize a single call, or distinguish a rate limit from a rejected request. `T` is the JSON result you expect. Creating a request does not contact the provider. Supply your `SdkConfig` only when sending it.

```blood
let request = openai.PreparedRequest<openai.Batch> {
    method: .Get,
    path: "/batches/batch-example",
}
let limited = request.WithOptions(openai.RequestOptions {
    timeout: .Some(http.ClientTimeout { total_ms: 15_000 }),
    maxResponseBytes: .Some(1_048_576),
})?
let batch = limited.SendDetailed(config)?
```

Prefer the typed resource constructor over building your own path when one exists. For example, `openai.PrepareGetBatch(batchId)?.AsPrepared()` produces the same typed request with an encoded ID. All 46 data/job operations support that conversion.

| Method | Successful result | Failure |
| --- | --- | --- |
| `.Send(config)` | Parsed `T` | Existing `SdkError` |
| `.SendRaw(config)` | Buffered `http.ClientResponse` with status, headers and bytes | Existing `SdkError` |
| `.Open(config)` | `http.OpenedResponse` with a caller-owned, linear body handle | Existing `SdkError`; a rejected response is closed |
| `.SendDetailed(config)` | Parsed `T` | `PreparedFailure` |
| `.SendRawDetailed(config)` | Buffered `http.ClientResponse`, including non-JSON success bodies | `PreparedFailure` |

Each call sends a **new** request: use exactly one method for a create, upload or other operation you do not want to repeat. The prepared layer adds no retries or redirects. The chosen `http.Client` provider may implement its own transport policies.

## Status, validation and transport errors

`.SendDetailed` distinguishes a transport connection failure from a timeout (including its phase), an invalid SDK config/request, a response size limit, invalid response JSON for `T`, and an unsuccessful HTTP status. To handle one failure differently:

```blood
let outcome = try request.SendDetailed(config)
if outcome is .Err(.Status { error }) {
    if error.kind == openai.APIStatusKind.RateLimit {
        let supportId = error.requestId // from the response's x-request-id, when present
    }
}
```

Status kinds mirror the Python client's principal HTTP exceptions: `400 BadRequest`, `401 Authentication`, `403 PermissionDenied`, `404 NotFound`, `409 Conflict`, `422 UnprocessableEntity`, `429 RateLimit`, and `5xx InternalServer`. Other rejected statuses are `Other`. `APIStatusError` includes the actual status, optional request ID, and optional provider-supplied `message`, `errorType`, `code` and `param`. The full body is retained as `.Json { value }`, `.Bytes { data }` for raw or malformed UTF-8/JSON, or `.Empty`. Non-JSON error responses never replace the actual HTTP category with a JSON decode error. When a buffered body exceeds the configured byte limit, reading stops early and the error reports bytes observed rather than the provider's total body length.

The SDK does not log requests or responses. Error display omits the URL, headers, request ID, raw body, and provider message. Callers have to opt into inspecting these fields; they can contain customer data and must not be blindly copied to logs, bug reports or analytics. The prepared error objects intentionally do not retain a copy of the credential-bearing outbound request.

## Per-request settings and streaming

- Query extras replace matching names. Repeating a name in the extras keeps every supplied value in order. Names and values are encoded by Core, not interpolated into the URL.
- Extra request headers compare without case and must pass Core's allowlist. Neither `Authorization` nor `Host` may be overridden; invalid header values fail before any I/O.
- `body` replaces the full body (including binary payloads). `extraJson` merges top-level fields into a JSON object; it cannot alter a GET/HEAD/DELETE body, a non-object, or non-JSON content. If both are given, the replacement is applied before the merge. `contentType` explicitly sets the content type.
- `timeout` controls the Blood HTTP provider's connect/header/total/idle phases; the provider defines their behavior. `maxResponseBytes` caps buffered reads. For a streaming body enforce any additional total-byte or elapsed-time policy while consuming chunks.
- Keep the same HTTP provider active from `.Open` through read and close. Use `http.OpenedResponse.into_parts(move opened)` and `defer http.Client.close_body_quiet(move handle)` to release the handle on success, error or early exit. This streams a raw response body; it does not itself parse SSE events.

This is the shared Blood interface, not a Python exception hierarchy, and it does not implement every upstream helper. Tests are offline and use no provider credentials.
