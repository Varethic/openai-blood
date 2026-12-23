# Azure client defaults and copies

The versioned Azure client accepts credential-free `AzureDefaults` on its validated connection, shared by both static-principal and injected-provider request modes.

```blood
let settings = AzureSettings {
    location: .Resource {
        endpoint: "https://my-resource.openai.azure.com",
        deployment: .Some("my-deployment"),
    },
    apiVersion: "2024-10-21",
    defaults: AzureDefaults {
        organization: .Some("example-org"),
        defaultQuery: [QueryParam { name: "locale", value: "en" }],
        defaultHeaders: [QueryParam { name: "X-Client-Request-Id", value: "example" }],
        timeout: .Some(http.ClientTimeout { total_ms: 30_000 }),
        maxResponseBytes: .Some(8_388_608),
    },
}
let client = NewAzureClient(settings, azureCredential)?
let copy = client.Copy(AzureCopyOptions {
    apiVersion: .Some("preview"),
    deployment: .Set("test-deployment"),
    organization: .Clear,
})?
```

Defaults are explicit, not derived from a generic OpenAI key. Organization/project, default headers and query pairs, transport timeouts, response byte bounds, and the default same-origin Realtime WebSocket root are supported. `allowCustomHeaders` is opt-in, and still excludes authentication, origin/Host, forwarding and HTTP framing override names. Azure authentication-like metadata and credential-like query names are blocked. Do not put secrets in caller-supplied metadata.

**Routing:** `apiVersion` wins over an inherited `api-version` query default, exactly one explicit per-request version override is allowed, and the required version is not removed by default omission. A configured deployment still affects only the pinned deployment-scoped routes; other Azure APIs remain at the resource root.

**Per-call options:** The standard `PreparedRequest<T>` / `RequestOptions` options replace matching default query/header values, can omit supported inherited fields, override timeout/response bounds, and retain structured query-root replacement behavior. Explicit operation values survive default omission. `AzureConnection.Url` / `UrlWithOptions` build the same validated route as an actual prepared request but do not resolve or transmit any credential.

**Immutable copy:** `AzureClient.Copy` / `WithOptions` and corresponding `AzureConnection` methods preserve the same origin and root; settings such as API version, resource deployment, organization/project and timeout can be inherited, set or cleared. Default header/query values are merged, or wholly replaced with `setDefaultHeaders` / `setDefaultQuery`; merge and replace are mutually exclusive. A deployment change is available only for explicit resource mode, not an arbitrary preconfigured base URL. To change origin, create a **new validated connection and explicitly select its credential**, rather than forwarding an existing principal through a copy. `AzureClient.WithCredential` remains the separate same-origin principal change.

`ResolveAzureFromEnvironment()` reads only the existing Azure endpoint/API-version and optional OpenAI organization/project metadata names, never a key. It can be combined with a rotating credential provider. `AzureClientFromEnvironment()` explicitly selects Azure credentials (Entra before key) and may accept the same defaults; it never falls back to a generic OpenAI key. Explicit metadata defaults take precedence over ambient metadata.

**Realtime:** Inherited query/header defaults and a same-origin WSS root may be overridden by `AzureRealtimeOptions`; version and deployment remain controlled by the connection and auth is exclusively selected by that connection/credential. An invalid destination, header or query is rejected before consulting a credential provider.

Test against an injected HTTP/credential fixture, not real Azure: `blood test tests/AzureOptionTests.blood tests/AzureProviderRetryTests.blood`. For native TLS limitations and explicit retry/cancellation semantics, see [Azure.md](Azure.md), [AzureRealtime.md](AzureRealtime.md), and [AzureBehavior.md](AzureBehavior.md). This remains the classic versioned Azure adapter, not a claim of native production TLS, Azure GA-v1 support, or Python runtime equivalence.
