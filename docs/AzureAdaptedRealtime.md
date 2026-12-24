# Azure Realtime through an explicitly trusted adapter

The classic versioned Azure Realtime handshake can use the shared `TrustedSocketTransport` abstraction. This is an injected transport contract, not a native TLS implementation/audit. The caller's provider must verify WSS hostname/certificate and peer destination policy, enforce bounds, and own network handle cleanup. Never use a layer that bypasses verification or logs credential headers.

```blood
let socket = client.ConnectAdaptedRealtime(
    AzureRealtimeOptions { model: "deployment-name" },
)?
defer socket.Abort()
socket.SendEvent(std.json.Value.parse(
    r#"{"type":"session.update","session":{}}"#,
)?, deadline)?
let event = socket.ReceiveEvent(deadline)?
```

`AzureRealtimeHandshake.ConnectAdapted` uses a validated same-origin handshake. `AzureClient.ConnectAdaptedRealtime` builds one using an explicit static principal. `AzureConnection.ConnectAdaptedRealtimeWithProvider` validates version, deployment, destination, headers and bounds before resolving the exact origin, then sends one API key or Entra bearer token. Structural validation never sends a synthetic credential.

An `AdaptedSocket` is linear and must be closed or aborted. The shared adapter supplies raw/typed event methods, frame limits and close/failure states. For a caller-observed recoverable close, `AzureClient.ReconnectAdaptedRealtime` and `AzureConnection.ReconnectAdaptedRealtimeWithProvider` share the bounded jittered policy. The callback may abort or replace non-auth query/header metadata; the origin/version/deployment remain protected. The dynamic provider resolves immediately before each permitted attempt. Only eligible transport failure/timeouts are retried; TLS verification failure stops immediately. No frames, user actions or tools are replayed.

Run `blood test tests/AzureAdaptedRealtimeTests.blood`. These fixtures exercise exact authenticated URL, static and rotating principals, frame exchange/closure, validation-before-resolution, reconnect metadata, and refusal to retry TLS failures. See [AzureRealtime.md](AzureRealtime.md) and [AdvancedSocketAdapter.md](AdvancedSocketAdapter.md). No live connection, native TLS or production readiness is asserted.
