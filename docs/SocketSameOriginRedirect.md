# Explicit same-origin trusted WebSocket handshake redirects

Additive
`TrustedSocketRedirectHandshake` capability represents exactly one WSS upgrade
attempt and a single status/Location, with provider-owned rejected-upgrade
closure; existing `TrustedSocketTransport` handles the returned issuer-owned
socket. Explicit caller opt-in `OpenSocketAdapterSameOriginRedirects` resolves
relative or WSS Locations via the pinned HTTPS resolver, validates original
canonical scheme/host/port, reruns existing protected header, private IP and
WSS upgrade checks, then allows a bounded number of same-origin attempts only.
No cross-origin credentials, plaintext TLS downgrade, automatic application
frame/queue replay, reconnect policy alteration, or implicit live network.
Original default socket APIs remain fail-closed. The provider must enforce
actual WSS peer verification and private-destination policy, and return no
open resource on redirect or failure. Synthetic injected fixtures only; native
Blood WebSocket HTTP redirect interoperability/production security unclaimed.

The pinned Python grid also forwards both Authorization and `api-key` plus a
Cookie together. The existing native one-credential/protected-header design
is intentionally not weakened. The fixture represents the admitted single
credential and explicit custom header, including Azure api-key, so the full
Python redirect declaration remains partial even though these safe native cases
pass. Plaintext `ws://` refuses before the first attempt, not after it.
