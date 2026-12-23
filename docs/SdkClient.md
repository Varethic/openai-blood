# Configured SDK client and compatible defaults

`NewSdkClient(SdkConfig {...})` binds a caller-supplied credential and endpoint
to an immutable, reusable client. `SdkClientFromEnvironment()` consumes only
the explicitly provided Blood environment service and the existing OpenAI
configuration variable names. It does not read a dotenv file.

`SdkClient.WithOptions(SdkClientOptions {...})` returns a copy: merge default
headers and queries, or replace each collection with `setDefaultHeaders` /
`setDefaultQuery` (not both merge and replace in one call). Explicit
`ClientSetting.Inherit`, `.Set`, and `.Clear` distinguish unchanged, replaced,
and removed organization/project or timeout. Set a different base URL only
with a credential intended for that endpoint.

`SdkClient.Build(prepared, options)` constructs an HTTP request without I/O.
`Send`, `SendRaw`, `SendParsed`, and `Open` dispatch any prepared endpoint
with the injected HTTP client and clock services. All methods accept
`SdkCallOptions` for immutable request options, structured query overrides and
per-call retry policy/count. The old direct and PreparedRequest methods keep
their original opt-in retry and default-header behavior.

The client opts into the Python SDK's connect=5s/read=600s defaults, mapped
to Blood header and idle timers with no transport total ceiling; Blood has
no independent HTTPX write/pool timeout field. Existing explicit timeout
settings are preserved. A bounded overall retry deadline remains enforced.
It uses two retries for safe idempotent methods by default. For mutating
POST/PATCH, retries remain disabled unless the caller explicitly requests
non-idempotent replay and supplies a stable nonempty idempotency key; this
safety constraint intentionally differs from unconditional Python retries.
Retry only before successful headers; a released or interrupted body is
never replayed. Excessive server retry delays are not silently shortened.

The optional client identity headers accurately identify Blood and the
SDK's actual version, with retry count incrementing per attempted send and
read timeout seconds. They do not impersonate Python or disclose OS/device
telemetry. Explicit custom values or omissions take precedence; use
`includeClientHeaders: .Some(false)` to disable automatic identity/retry
headers. A configured client enables extension headers within the existing
security constraints; turn them off with `allowCustomHeaders: .Some(false)`.

Custom transports are supplied through Blood's `http.Client` effect;
the SDK does not own a live network/session by default. An opened success is
linear and must be consumed or closed by the caller. No live native TLS or
provider operation is required for the test suite.

`NewRegionalSdkClient(apiKey, DataResidency.EU)` and its regional enum use
all seven exact pinned upstream regional HTTPS endpoints (`global`, `us`, `eu`,
`ae`, `au`, `in`, `jp`). `SdkClient.WithOptions` rejects simultaneous explicit
`baseUrl` and `dataResidency`. Changing the origin (host or port) of an existing
client requires an explicitly supplied credential; same-origin path changes do
not. This prevents accidental reuse of a credential at a different provider.
Normal formatting of the client, config and client options redacts all fields.
The explicit caller-owned configuration and HTTP request remain inspectable;
do not log those fields or raw requests. No regional service availability or
regional processing guarantees are inferred from the routing table.
