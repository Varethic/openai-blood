# Advanced resource bindings

This module maps the HTTP resource surface of `openai-python` at
[`3e432ed`](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73) to Blood functions.
See [the operation index](AdvancedOperations.json) for the exact Python method,
Blood function, HTTP method, path and request/result type for each binding.
Being in the index means there is an offline route test; it does not mean every
Python helper, union variant, event callback, or async mode is implemented.

## Pick the right client

All project-scoped operations use `SdkConfig`. Organization administration
operations that the upstream SDK authenticates with an organization admin key
instead require `AdminConfig { adminApiKey: ..., baseUrl: ... }`. Never pass
an admin key to a third-party provider, commit a key, or print request headers.
The SDK never silently reuses a project key as an admin key.

For example, to list containers, a caller supplies an authenticated HTTP
provider and a previously configured `cfg: openai.SdkConfig`:

```blood
let query = openai.ContainersListQuery { limit: .Some(10) }.ToQuery()?
let page = openai.ContainersList(cfg, query)?
for container in page.data { let _ = container.id }
```

REST requests enforce relative paths, encode path IDs, and use common Core
error handling. Lists also accept a `Vec<QueryParam>` if callers need query
parameters from a newer server. Request DTOs use Blood-style field names;
wire aliases retain the original JSON keys. For optional nullable inputs,
`.None` omits the field, `.Some(.None)` sends JSON null, and
`.Some(.Some(value))` supplies a value. Nested or heterogeneous schemas
represented as `std.json.Value` can carry any valid JSON shape. A received
typed top-level record is not a lossless representation of unknown extra fields.

## Uploads, events, and verification

- Skills accept one file or a list (wire names `files` and `files[]`).
  Container file creation accepts an existing file ID or an upload.
- Realtime call creation returns an SDP body as a raw HTTP response. A lone
  SDP offer uses `application/sdp`; a supplied session is encoded as a
  separately typed JSON part, not stringified a second time.
- `WebhooksVerifySignature` authenticates the original UTF-8 body with the
  signing secret (not an API key), honoring the timestamp window.
  `WebhookHeaders.FromHttp` reads the three case-insensitive HTTP headers.
  Use `WebhooksUnwrap` to verify before parsing. Its stable event envelope
  retains the nested `data` object; per-event typed dispatch is not implied.
- `ConnectSocket` opens experimental WSS connections for Realtime,
  Translations, Live, Live sideband, or Live forks. Use `ReceiveSocketEvent`,
  `SendSocketEvent`, and always consume the linear connection with
  `CloseSocket` or `http.WsConn.abort`. The adapter uses Blood's native TLS
  and system trust roots, with no cleartext fallback. The request builder
  and event framing were checked offline; no live native TLS/WebSocket
  interoperability or automatic reconnection is claimed.
- The deprecated Assistants/Threads API is exposed for compatibility, not
  recommended for new projects; prefer Responses for new integrations.

## Verification

Tests in `tests/Advanced/` dispatch each indexed method against an in-memory
HTTP stub; none require an API key or actual service. Additional tests cover
webhook signature interoperability and timestamp bounds, optional/null
semantics, and offline WebSocket upgrade/event behavior.
