# WebSocket initial upgrade diagnostics

The pinned reference has native and SDK-error modes in [test_websocket_open_errors.py](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/lib/test_websocket_open_errors.py).
The original Blood `ConnectSocket` and trusted transport remain supported. The explicit
`ConnectSocketDetailed` uses the same authenticated WSS request and public destination
policy, without plaintext fallback, redirect following, initial-open retries, or exposing a
raw request. It maps timeout, cancellation, TLS failure and protocol errors into redacted
native values, and a reported 400–599 rejection into the same status kind as HTTP.

Blood 0.0.21's native websocket transport returns the rejected status but not the HTTP
rejection body or response headers. In particular, a `Status` failure does not imply an
HTTP response object can be recovered. A caller-authorized trusted transport that
has captured the actual status, response headers and optionally an already-decoded
body can explicitly use `DecodeTrustedSocketStatus`. It preserves the SDK's existing
error details, repeated safe response headers, request ID and bounded body; it omits
oversized body data, redacts credential-bearing response headers, and never logs a
body. No automatic compression/decompression or proxy is supplied. None of the
mapping-only fixtures asserts a production network connection or native rejection
response bytes.

Upgrade planning rejects protected header aliases with underscores as well as hyphens
and retains allowed extension spelling. Plan printable representations redact
credential and query data. Explicit trusted transport accessors still expose the
needed headers to caller-supplied transport. These checks complement, not replace,
destination and certificate validation by that transport.

The separate synthetic localhost transport gate exercises the same private
native opening path with ephemeral test roots: all eleven pinned HTTP
rejection statuses, one redirect rejected without follow-up, one malformed
upgrade and a wrong-hostname rejection before HTTP. Its allowance for
loopback addresses is fixture-only; the public native SDK default retains
the public-destination policy.
