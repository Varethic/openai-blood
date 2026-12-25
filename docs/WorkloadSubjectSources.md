# Explicit workload subject sources

The pinned Kubernetes token-file, Azure IMDS JWT and GCP metadata ID-token
providers have explicit native alternatives. A caller supplies the particular
file and a bounded `std.sys.Fs` capability, or a separate trusted
`TrustedWorkloadMetadataTransport` for the fixed metadata endpoint. There is
no default ambient file access or SDK-wide private-IP/proxy/redirect exception.
Plans carry fixed route, exact encoded options and metadata header, timeout and
response cap. The provided authority must honor these constraints and never
follow redirects; the decoder rejects non-success responses.

Subject token values and metadata plans have redacted ordinary display. An
explicit caller obtains the selected mode/value for the existing trusted
issuer exchange/cache. `InspectWorkloadOAuthRejection` exposes original bounded
OAuth details only when explicitly invoked, without changing redacted default
errors or logging. These are synthetic offline fixtures, not real cloud
metadata requests or production identity/cryptography certification.
