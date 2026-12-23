# Azure Realtime WebSocket

Use the **versioned Azure OpenAI** Realtime endpoint with an Azure API key or Microsoft Entra token. Construct the client as in [Azure REST](Azure.md).

```blood
let options = AzureRealtimeOptions { model: "my-deployment" }
let plan = client.RealtimeHandshake(options)?
// plan.Url() contains encoded routing parameters, never the auth header.
let socket = plan.Connect()?
// Use SendSocketEvent / ReceiveSocketEvent, then CloseSocket(move socket).
```

For rotating credentials, use `connection.RealtimeHandshakeWithProvider(options)` under an `AzureCredentialProvider` implementation; build a fresh handshake for each connection. The credential is sent in exactly one header. The SDK does not put it in a URL or expose it through printable representations.

The optional per-call `websocketBaseUrl` (or inherited `AzureDefaults.websocketBaseUrl`) accepts a `wss://` root on the **same host and effective port** as your validated Azure HTTPS connection. A fixed deployment configured on the resource takes precedence over the per-call model. The SDK owns `api-version` and `deployment`: additional query values cannot change either. Pass extra query values in `options.query`, not embedded in the base URL. Safe default query/headers are inherited, and per-call query/header overrides or default omissions work through `AzureRealtimeOptions`. The two routing parameters remain SDK-controlled. Header overrides are screened before asking a credential provider, including when custom headers are explicitly enabled. Credential-like query names are rejected; never put a secret in any query parameter.

**Verification boundary:** offline checks exercise routing, authentication, cross-origin refusal and mocked credential resolution. Native `Connect()` uses Blood’s default WSS dial policy and system certificate roots. It was type-checked but not dialed against Azure. Do not send real credentials through an unaudited native TLS stack. This does not claim live Azure service availability or Python async callback parity.
