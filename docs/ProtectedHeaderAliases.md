# Protected custom header aliases

The pinned X.509 security boundary explicitly lowercases and replaces
underscores with hyphens when identifying API-key and proxy-authorization
header aliases. The shared SDK now applies that comparison only to protected
names, before defaults or per-call custom headers can reach any credential
resolver or transport. Ordinary permitted names are not renamed; the exact
wire spelling stays intact. Cloud signing reserves its signing metadata
under the same comparison. Parsed response metadata also removes underscore
aliases of sensitive auth/cookie response headers, without discarding
ordinary repeated extension headers. Raw HTTP responses remain caller-owned.

Source: [pinned X.509 request validation](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/auth/_x509.py)
and [security boundary tests](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/test_x509_security_boundaries.py).

Native direct/task fixtures exercise all fourteen exact source spellings in
client defaults and per-call headers, zero trusted exchange or API requests on
forbidden input, accepted Bearer spellings and exact typed list result, and
separate explicit admin scope followed by rejection of an absolute foreign
target. Constructor validation rejects bad defaults earlier than Python's
lazy request validation; typed error variants do not reproduce Python
OpenAIError text/identity. The same fixture-only synthetic exchange and API
injection is used, not live endpoints or native production mTLS.


## Redacted issuer response diagnostics

The explicit `DecodeWorkloadExchangeDetailed` API distinguishes invalid
Bearer type, unsafe Bearer access token, unsupported lifetime, malformed
object, duplicate field and response-size failures without including the
response body or credential in display. Existing `DecodeWorkloadExchange`,
cached provider and retry APIs retain their legacy coarse failures and
status handling; no credential service interface changes. The exact pinned
six invalid type and ten unsafe token variations also assert their safe
diagnostic reason, with actual direct/task provider no-cache/no-dispatch
behavior still tested.
