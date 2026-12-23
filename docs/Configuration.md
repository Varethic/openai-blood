# Configuration

Supply a key explicitly to `SdkConfig` or call `ConfigFromEnvironment()` with
the Blood `std.sys.Env` service. The latter reads only the named process variables
`OPENAI_API_KEY` (required), `OPENAI_BASE_URL`, `OPENAI_ORG_ID` and
`OPENAI_PROJECT_ID`. It never reads a .env file; use your application or secret
manager to provide the environment. Do not put real credentials in source,
fixtures, commands, or logs. For a compatible third-party provider, explicitly
select its HTTPS base URL and use only a credential issued for that provider.

`SdkConfig` includes optional `organization`, `project`, `timeout`,
`defaultHeaders` and `defaultQuery`. Endpoint-specific query parameters replace
defaults with the same name; repeated explicit values retain their order. The
core uses a header allowlist: no bearer/Host overrides. Explicit safe headers
and timeouts override their defaults. Configuration errors do not include secret
values.

```blood
let cfg = openai.SdkConfig {
    apiKey: "fixture-placeholder",
    baseUrl: "https://example.test/v1",
    organization: .Some("org-fixture"),
    project: .Some("proj-fixture"),
    timeout: .Some(http.ClientTimeout {
        connect_ms: 1000,
        headers_ms: 5000,
        total_ms: 15000,
        idle_ms: 5000,
    }),
}
```

The shipped SDK still requires an injected HTTP client; choose an independently
trusted certificate-validating transport for a real provider. Current Blood
native TLS is experimental and unaudited. No automatic environment lookup in
legacy entrypoints, no ambient dotenv, no implicit network operation.
