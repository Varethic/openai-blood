# Azure OpenAI (classic versioned REST)

This adapter implements the routing and authentication conventions of the [pinned Python Azure client](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/lib/azure.py). It accepts any typed `PreparedRequest<T>`. It is tested with an offline HTTP transport, not a real Azure subscription.

```blood
let settings = AzureSettings {
    location: .Resource { endpoint: "https://my-resource.openai.azure.com", deployment: .Some("my-deployment") }
    apiVersion: "2024-10-21"
}
// azureKey is supplied outside the repository by the caller.
let client = NewAzureClient(settings, AzureCredential.ApiKey { value: azureKey })?
let operation: PreparedRequest<std.json.Value> = PreparedRequest<std.json.Value> {
    method: .Post, path: "/chat/completions",
    body: .Json { data: r#"{"model":"my-deployment","messages":[{"role":"user","content":"Hello"}]}"# }
}
let result = client.Send(operation)?
```

### Routing

- `.Resource` appends `/openai` to the resource endpoint. The pinned deployment-scoped endpoints are Completions, Chat Completions, Embeddings, Audio Transcriptions, Audio Translations, Audio Speech, Images Generations and Images Edits. These use a configured deployment or the encoded JSON model name. Other paths, such as Responses, Models, Files and Images Variations, remain resource-level even with a configured deployment.
- `.BaseUrl` preserves a preconfigured base path. An existing `deployments` segment is not inserted again. An existing base deployment remains part of the base path for all operations, matching explicit base-URL mode.
- Multipart prepared requests are already bytes. For model-based discovery, supply the original model as `modelHint` when there is no configured deployment. A conflicting JSON model and hint is rejected. The adapter does not reinterpret file bytes as model configuration.
- API version is required. `api-version` and other query values are percent-encoded. A single per-request version override is supported; duplicate or case-conflicting version keys are rejected. Absolute request URLs, traversal, fragments and embedded credentials are refused.
- Standard Azure HTTPS resource domains are recognized directly. For private gateways or other DNS hostnames, also set `trustedCustomOrigin` to that exact HTTPS origin (including non-default port, and **no path**). This is an explicit authorization to send the supplied Azure principal there. An Azure connection is bound to that origin; arbitrary URL/host or authentication-header overrides are not available. IPv6-literal gateway origins are not supported by this adapter.

### Defaults and immutable copies

See [AzureOptions.md](AzureOptions.md) for safe inherited headers/query/timeout, explicit per-call omission and overrides, resource deployment/version changes, same-origin Realtime options and credential-free environment resolution. A copied client cannot silently move an existing Azure principal to another origin. Authentication-looking headers and query names remain protected even with explicit custom-header opt-in.

### Authentication and transport

Choose `.ApiKey` (`api-key` header) **or** `.Entra` (Bearer authorization). `WithCredential` changes the principal without changing the validated origin. `AzureConnection.BuildWithProvider`, `SendWithProvider`, `SendRawWithProvider` and `OpenWithProvider` use an injected `AzureCredentialProvider` and resolve a fresh principal for each request, only after routing validates. A provider is responsible for acquiring and refreshing a token, identifying its audience, and not logging it. No identity SDK or external login flow is bundled.

The explicit `AzureClientFromEnvironment()` constructor reads `AZURE_OPENAI_ENDPOINT`, `OPENAI_API_VERSION`, optional organization/project metadata from `OPENAI_ORG_ID` / `OPENAI_PROJECT_ID`, and either `AZURE_OPENAI_AD_TOKEN` or `AZURE_OPENAI_API_KEY` (Entra token takes precedence). `ResolveAzureFromEnvironment` resolves only the credential-free connection/metadata for an injected provider. It **never** falls back to `OPENAI_API_KEY`. The connection and ordinary settings contain no credentials; raw HTTP requests returned by `Build` do, so never log them.

`SendRaw` preserves HTTP status/headers/bytes and `Open` returns an owned stream. Always close its body. Use a trusted **single-hop** HTTP provider that validates TLS and does not automatically forward redirects; the adapter itself never follows a redirect. Do not stack redirect-following middleware beneath Azure authentication. Provider-supplied transport code can see request headers. See [Azure Realtime](AzureRealtime.md) and [Azure behavior](AzureBehavior.md) for the separately implemented connection planning, rich errors, retry and cancellation semantics. Python awaitable token callbacks and live Azure service interoperability remain unverified. This is not an Azure v1 GA client configuration.

Test: `blood test tests/AzureClientTests.blood`. Fixtures exercise all eight deployment routes, fixed versus inferred models, custom origins and ports, protected headers/credential modes, synthetic environment precedence, per-call token refresh, per-request options, response lifecycle and rejection of redirects.
