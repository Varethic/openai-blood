# Explicit external storage provider and external key wire behavior

The pinned `ExternalStorageConfiguration.Provider` and audit event provider
aliases retain raw JSON. `ProjectExternalStorageProvider` accepts a caller-owned
bounded `AdvancedWireRegistry`, validates the exact pinned union for either
configuration or registered-audit context, and projects into a distinct native
AWS, Azure, GCP, OCI or custom-endpoint variant. The original validated JSON
retains provider extras. Configuration and audit custom-endpoint shapes remain
separate. The default provider and provider-record `Show` are redacted; explicit
raw or typed inspection may expose sensitive content and must not be logged.
This is a wire projection only, not a cloud storage or key driver.

The pinned external storage and external key requests use explicit `AdminConfig`,
which cannot silently fall back to a project API key. An empty admin bearer is
rejected before HTTP. Existing route bodies and cursor models remain intact.
The exact native fixtures use the source's four storage providers and
three key providers, two-page filters, selected OCI audit event, extra fields,
raw/owned response lifecycle and synthetic admin authorization. All fixture
literals and minimal reachable catalog slices are deterministic from the pinned
archive and the exact SDK wire catalogs.

Eight exact fresh native offline fixtures passed, including direct/task and
actual owned HTTP response lifecycles. Check and lint passed. No real storage, key, connector, credentials, or provider
requests; no Python Pydantic subclass/object identity or context manager claim.
