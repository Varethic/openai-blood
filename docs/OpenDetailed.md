# Detailed opened responses

`PreparedRequest<T>.OpenDetailed(config)` returns the owned successful
`http.OpenedResponse` without buffering or consuming its bytes.
The caller must close its linear handle. It uses the same relative-path,
credential, safe-header and timeout validation as other prepared requests.

For a failed HTTP status, the SDK consumes at most the smaller of 64 KiB
and the configured response byte limit, closes the handle even on read failure,
and raises `PreparedFailure.Status` (structured status kind, explicit
request ID and error body) or `ResponseTooLarge`. Default error formatting
excludes the provider body and secret values. Connection/timeouts are typed;
no automatic retry occurs. Use explicit `OpenWithRetry` when appropriate.
