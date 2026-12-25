# Request-owned dynamic provider credentials for trusted WebSockets

Focused v0.29 native candidate. Explicit provider
client preparation checks full same-origin WSS endpoint and protected
headers using a routing placeholder before any resolution. The caller-owned
provider supplies one request-local ordinary bearer; the credential is never
stored in the reusable client, reused by another request, or replaced by an
administrator credential. Actual upgrades use the trusted injected transport
only, with no implicit redirect, unauthenticated WebSocket fallback, or
production TLS claim. Exact synthetic fixtures for seven public endpoint
plans, reverse-order dispatch and native two-worker A/B preparation with an
actual future-message receive on every route; actual HTTP A/B dispatch
isolation and empty HTTP credential refusal, empty and
protected-header refusal, and beta Realtime ordinary credential scope. The
pinned Python behavior permits intentionally absent WS Authorization and
manual auth header overrides; these remain distinct safety limitations.
