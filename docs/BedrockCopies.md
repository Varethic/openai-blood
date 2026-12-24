# Explicit Bedrock routing copies

`CloudProviderClient.WithBedrockOptions` is an immutable routing/configuration
copy. It preserves source routing provenance: changing the region recomputes
a derived host, while an explicitly trusted custom URL remains explicit.
Clearing a URL, including a blank string in the dedicated copy option, restores
the concrete region-derived route. Existing endpoint consistency and trusted
custom-origin rules still apply; invalid provider/region/auth settings are
rejected rather than silently reinterpreted.

A copy keeps ordinary timeout/default query/header and retry settings unless
the caller explicitly replaces them. A caller may select a different explicit
bearer versus signing mode. No credential is stored in the CloudProviderClient,
and the routing placeholder is internal; actual requests always require the
caller-provided origin-scoped capability. Moving to another origin will never
reuse an old origin's static bearer. Generic API key, admin/project credentials,
data-residency and unsafe auth headers may not be injected into the provider
copy. No default profile/ADC/metadata lookup, implicit credential-file reads,
live provider, or Python mutable client state is added.

Three isolated native Windows groups exercise repeated derived copies,
auth mode change, explicit custom base retention, both blank forms restoring
derived provenance, configured timeout preservation and actual scoped credential
refusal/success. Total redirect + provider isolated gate: 45/45 fresh native
tests (eight new, 37 regressions), checks/lint0. Exact integrated gate required
before release.
