# Explicit credential-provider client

`NewSdkProviderClient(options, refreshOnUnauthorized: false)` constructs a
configured SDK client whose private state contains no real credential. It
accepts the same timeout, regional or explicit base URL, default header/query,
retry and client identity options as `NewSdkClient`, but rejects an API key
argument. The validated HTTPS origin is immutable; the callback can check
`client.Origin()` before dispatch. Custom transport implementations must enforce
single-hop HTTPS and never redirect credentials to other hosts.

Implement the shareable `openai.SdkCredentialProvider` service in trusted caller
code. `resolve(origin, scope)` supplies the current bearer value and an
optional opaque generation. Resolution is called before **every** actual API
attempt, including ordinary transport/status retries, after endpoint, scope,
options, and retry policy have been checked. Provider failures or malformed
credentials fail as redacted invalid-configuration errors. Provider latency
counts against the bounded call deadline. The SDK never automatically reads a
credential, launches an external process, or contacts a token issuer.

`scope: .Bearer` is the default; administrative `/organization` and `/projects`
endpoints require explicit `.Admin` scope, and that scope cannot be applied to
ordinary resource prefixes. Encoded first path-segment aliases are rejected
before credential resolution. The provider is responsible for keeping bearer
and administrator credentials separate. Both scoped credentials are applied as
Bearer headers; only the explicitly trusted caller can authorize or refresh
credentials.

If `refreshOnUnauthorized: true`, a 401 invalidates the used generation through
`invalidate(origin, scope, generation)`. One additional safe replay can occur
within the same retry-budget attempt. Non-idempotent operations need both
explicit replay authorization and a stable idempotency key, even if ordinary
retry count is zero. Before replay the failed response is closed; a subsequent
401 terminates and invalidates the last generation. With default false, 401
neither refreshes nor retries. Returned successful streams remain caller-owned.

Use `client.Send`, `.SendRaw`, `.SendParsed`, and `.Open` with the same prepared
requests and per-call options as the static client. Explicit caller-controlled
credential or raw request field access is sensitive; standard formatter output
for the provider/client/credential is redacted. The contract supports local
callable/token-cache style authentication without claiming a built-in cloud
workload identity, X.509/mTLS, external OAuth exchange, arbitrary provider
normalization, or production TLS implementation. All fixtures use fake values
and in-memory HTTP effects.

For static keys, use `SdkCredentialSet` and `StaticSdkCredentialProvider`
with the exact `client.Origin()`. Ordinary and administrator key fields are
independent and never fall back to each other. `SdkCredentialsFromEnvironment`
reads only `OPENAI_API_KEY` and `OPENAI_ADMIN_KEY` through the caller-injected
environment service; an administrator-only configuration is valid. Real keys
must remain outside source/test files and never be formatted or logged.
