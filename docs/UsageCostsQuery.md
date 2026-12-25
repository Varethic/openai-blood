# Pinned cost-model query constraint and raw usage dimensions

Focused v0.29 native candidate. The Python cost query
performs an explicit empty-iterable preflight, whereas the generic prior query
encoder silently omitted empty arrays. The guarded native method keeps the
ordinary SdkError signature and additionally exposes the exact typed error
and safe diagnostic through ToQueryChecked. Nonempty scalar and repeated
bracket query modes remain unchanged. No credentials, real API or billing
effects. Exact focused native tests also exercise typed cost dimension alias and
omitted/null raw membership, and vault/credential empty string metadata
filters. Source files: pinned tests/test_costs_dimensions.py and
tests/test_vault_metadata_filters.py.
