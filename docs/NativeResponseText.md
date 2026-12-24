# Explicit bounded native text response encoding

For caller-managed response decoding use `DecodeNativeTextResponse` on
an actual buffered response or `SdkProviderClient.SendNativeText` to make
one configured ordinary bearer call and decode its returned bytes. The
caller selects UTF-8 (strict) or Latin-1 (lossless ISO-8859-1 octet
mapping). The result explicitly retains encoding name, original bytes and
redacted response metadata, with a separate finite decode-size bound.
The call tightens the buffered response cap without raising any narrower per-call or prepared bound. Transport limits still apply and the SDK performs no
automatic charset inference or resend. Printed summaries do not expose
raw response content.

Pinned [X509 transport tests](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/test_x509_workload_identity_transport.py)
exercise a text/plain response with raw bytes caf\xE9 and client-default
Latin-1 returning café. Explicit encoding at the native call is an
alternative to a mutable Python HTTP client's default charset setting.
No actual certificates, live service, implicit Python wrapper identity,
or automatic arbitrary-codec selection is involved.
