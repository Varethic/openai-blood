# Azure configuration inspection

`AzureClient.ConfiguredBaseUrl()` and `AzureConnection.ConfiguredBaseUrl()` return the validated configured Azure base URL with its trailing slash and any fixed resource deployment encoded as a single path segment. The value contains no authentication or request query. It describes configuration, not every outbound route: nondeployment resources still use the resource root, and Realtime uses its own same-origin WSS path and deployment query.

```blood
let base = client.ConfiguredBaseUrl()?
let changed = client.WithOptions(AzureCopyOptions {deployment:.Set("new-deployment")})?
let nextBase = changed.ConfiguredBaseUrl()?
```

Copying and changing a deployment or API version produce a new immutable configured client; the original remains unchanged. A custom base URL is an explicit new [`AzureSettings`](Azure.md) location with explicit host trust when required. Never silently reuse a credential for a new origin. This intentionally does not add Python's unrestricted mutable `base_url` or implicit cross-origin copy behavior.

`tools/GenerateAzureInspectionTests.py` reproduces the 36 pinned deployment/nondeployment/Realtime source-table inputs from `tests/lib/test_azure.py` at commit `3e432ed070623e8b2ea7e131d06b297ca0d36b73` (exact source file SHA-256 `dd0089cfe598cc3c4395f9a8a47c5b27c8ff0f654a843129c946dfa9b0aafddd`). The pinned tests deliberately use synthetic `*.azure.openai.com` hosts rather than the SDK standard Azure suffix allowlist, and a custom gateway hostname. The fixtures explicitly trust each exact synthetic origin; the SDK trust allowlist is unchanged. In the explicit custom base URL cases, the typed `AzureLocation.BaseUrl` represents the source's effective no-deployment override, while requiring explicit trust of the custom origin.

```sh
python tools/GenerateAzureInspectionTests.py --upstream /path/to/pinned/openai-python --output tests/AzureInspectionGeneratedTests.blood --mapping /tmp/AzureInspectionCases.json
blood test tests/AzureInspectionCases.blood tests/AzureInspectionGeneratedTests.blood
```

The fixtures use only synthetic credentials, explicit isolated fake environment and credential-free/offline builders. No live provider, real key, native TLS/WSS dial or credential redirection is performed.

Verified in isolated native Windows Blood 0.0.21: final 6/6 fixture declarations executed and passed, no failed/skipped/refused, scoped check passed and lint zero findings. All 36 exact source rows (10 deployment, 14 nondeployment, six synchronous and six asynchronous Realtime) reproduce byte-identically from the generator, each exercised directly and by a native task. Additional tests verify implicit deployment, copy and with-options preserving/changing API version, safe same-origin immutable reconfiguration, and missing Azure credentials through explicit test-only environment, without consulting an ambient OpenAI key. Initial fixture failures were fixed only by explicitly trusting the pinned synthetic origins; no production allowlist or auth bypass was added. Cross-origin implicit credential copy, unrestricted base_url mutation, Python implementation identity and live provider compatibility remain outside this evidence.
