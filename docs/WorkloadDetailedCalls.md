# Typed workload issuer failures

The pinned openai-python tests/test_httpx2_workload.py exercise a subject-token
exchange and cached Models requests, 401 re-exchange, OAuth rejection and
timeout vs connection failure before an API request. Native workload issuer
already classified the failures internally; the public cached credential
provider had deliberately collapsed them to InvalidConfig.

CachedDetailedWorkloadIdentityProvider explicitly offers
WorkloadDetailedCredentialProvider for an explicit opt-in detailed lane,
sharing exactly the same cache and generation invalidation with legacy calls.
SendWorkloadDetailed, SendParsedWorkloadDetailed, SendRawWorkloadDetailed and
OpenWorkloadDetailed retain the issuer's WorkloadExchangeFailure while API
request/transport/status/parse errors use PreparedFailure. The same existing
provider attempt loop governs request budgets, no implicit unsafe replay,
two-attempt safe 401 refresh and ownership. Bearer authority remains scoped
to official OpenAI origins. No new admin authority; no real subject assertion,
metadata request, live OAuth call or client certificate is involved.

The source test's custom api.example.test origin and HTTPX2 exception
request/response identity are deliberately not emulated. The native explicit
typed issuer error does not expose raw credential-bearing exchange bodies;
the bounded OAuth inspector remains a separate explicit API. All fixtures
use synthetic transports and tokens only; no production TLS claim.
