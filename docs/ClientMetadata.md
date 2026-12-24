# Typed response metadata and query options

Existing direct methods retain their original behavior. An explicit
`PreparedRequest<T>.SendParsed(config)` or `SendParsedWithRetry(config, policy)`
returns the decoded value alongside status, request ID, and response headers.
`APIStatusError.Metadata()` exposes the same metadata on a failed detailed
request (including an opened error body that has been closed). The SDK strips
authorization/API-key/security-token/cookie headers from this metadata and
formats errors without response bodies or request details. Raw successful
responses still carry their full transport headers under explicit caller
control.

`ResponseMetadata.RateLimits()` exposes optional request/token limits and
remaining counts, reset strings, retry-after headers, and the exact true/false
retry directive. Malformed numeric headers remain available as raw header values
and do not turn a successful response into a decode error.

`EncodeStructuredQuery` accepts a JSON object and generates logical query items
using brackets by default, optional repeated/indexed/comma arrays, bracket or
dotted nesting, lowercase booleans, exact JSON numbers, and omitted nulls.
`MergeStructuredQuery` merges logical root keys before flattening so a nested
override cannot leave behind a prior value. `WithStructuredQuery` on a prepared
request also replaces inherited and explicit matching roots, including existing
flat bracket/dotted descendants. It does not mutate the original configuration.
The existing flat query adapter performs percent escaping; spaces on the wire
are percent escaped instead of using form '+' spelling. Encoder bounds are 32
levels, 16,384 traversed nodes, 4,096 pairs, 4,096-byte names, 32,768-byte values,
and 1 MiB of unescaped pair content.

By default, direct `SdkConfig` keeps the existing custom-header allowlist.
An explicit `allowCustomHeaders: true` enables validated extension headers while
still prohibiting credential, routing, cookie, framing, and content type
overrides. Prefer the explicit body/content-type options. HTTPS authorities are
parsed before a request can be dispatched; relative-path and query protections
remain in place. This is a safety-constrained Blood option rather than arbitrary
HTTPX header/URL injection.

All examples and fixtures use in-memory HTTP stubs. No production TLS, real
credential, or live provider was required.

The existing omission API rejects unrecognized header names. For callers
explicitly using `allowCustomHeaders: true`, `RequestOptions.omitCustomHeaders`
can remove validated safe extension defaults case-insensitively without changing
explicit request header overrides. This separate option rejects fixed/default
header names (use `omitDefaultHeaders` for those) and credential, cookie,
routing/framing/control headers, and cannot be applied without the custom-header
opt-in. No authenticated or protected header can be suppressed with it.
