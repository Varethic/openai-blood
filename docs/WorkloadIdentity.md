# Explicit OpenAI workload identity

The pinned Python SDK's subject-token and X.509 identity mechanisms have an
explicit Blood analogue: exact token-exchange wire plans, caller-supplied
credential/transport effects, and a scoped monotonic cache. No metadata
endpoint, mounted token file, certificate or secret is discovered by this SDK.

WorkloadIdentitySettings selects JWT, ID-token, or X.509 mode, provider
resource ID, service-account ID, a bounded refresh buffer and a refresh wait
deadline. BuildWorkloadExchangeRequest targets only the pinned
https://auth.openai.com/oauth/token or https://mtls.auth.openai.com/oauth/token
authentication route. It sends the appropriate source grant/token-type
constants, identity IDs, and a subject assertion only for non-X.509 mode;
the request has per-phase timeouts capped at ten seconds and a bounded response; explicit smaller phase limits may be selected in the settings. The response requires a positive finite lifetime and safe bearer syntax; a present token_type must be Bearer (case-insensitive), and duplicate raw object keys are rejected.

The caller supplies WorkloadSubjectTokenProvider and WorkloadExchangeTransport,
with independent certificate validation, origin protection, and no redirects
or logging. SubjectWorkloadHttpExchange is an opt-in wrapper of a trusted HTTP
effect and refuses the X.509 mode. Certificate credentials and native mTLS are
not implemented here; X.509 requires expressly installed audited mTLS
exchange and API transport effects. NoWorkloadSubjectToken provides the unused
subject effect. Never substitute ordinary TLS for mTLS or use real secrets with
Blood's unaudited native cryptography/TLS.

NewWorkloadIdentityClient binds the canonical OpenAI /v1 API region and
selects global/US/EU mTLS hosts only in X.509 mode. Arbitrary provider origins, nonstandard ports and implicit static API keys are rejected. For administrator routes the optional explicit ScopedWorkloadAdminProvider wraps the existing bearer authority with a separately supplied admin credential on the same trusted origin. A missing admin credential never borrows/refreshes a bearer, and an admin 401 does not trigger workload exchange or replay.
ExchangeWorkloadToken returns a typed redacted bearer token and finite positive
lifetime; error categories/status codes omit potentially sensitive auth bodies.

CachedWorkloadIdentityProvider uses the monotonic clock and a single-refresh
state lock, releasing the lock before token acquisition or HTTP. It refreshes
at expiry minus the smaller of configured buffer and half-life. Waiters are
bounded, failed refreshes never hand out expired tokens, and 401 invalidates
only the actual used generation. X.509 cache refresh uses a bounded issuer retry
policy (max two retries even when a larger outer budget is supplied; the
default is two, with a separate maximum elapsed time, server hints, no
redirects, no permanent OAuth rejection retries). An explicitly configured
transient proactive failure can reuse the same still-unexpired generation for
a bounded 500ms refresh delay. Permanent errors clear the cached value and
expired credentials are never used. The original one-attempt
ExchangeWorkloadToken API remains available; ExchangeWorkloadTokenWithRetry
returns the explicit detailed issuer failure from the trusted exchange
effect. Non-X.509 subject exchange remains single-attempt. API replay still
obeys bounded retry and idempotency rules. The generic credential provider
interface maps issuer failures to safe SDK credential/config errors; callers
requiring detailed issuer status can use the explicit issuer API.

The native tests exercise exact mock exchange JSON, cache refresh, concurrency,
generation-aware API 401 refresh, explicit mTLS selection and no-dispatch
scope guards. Python async/condition-variable semantics, actual issuer
credential acquisition, native certificates and live provider behavior
remain outside this offline evidence.

Pinned source: [subject token](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/auth/_workload.py) and [X.509](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/auth/_x509.py).
