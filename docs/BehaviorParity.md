# Behavioral parity evidence

This is a bounded, reproducible audit, not an estimate of all possible SDK behavior.
The reference is [openai-python at 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73),
with an exact official source archive SHA-256 of
`8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949`.
The baseline SDK release is v0.16.0 (`727772013499f33b15fc2df909af7a979874c511`).

## A denominator distinct from declarations

The checker inventories each uniquely qualified, module- or class-level
`test_*` function/async function declaration in pinned `tests/**/*.py`. It
finds 6,422 exact unique test definitions in 362 files, including 3,019 synchronous
and 3,403 asynchronous declarations. 5,423 definitions have a syntactic
`parametrize` decorator (including `@parametrize` aliases). Fixture parameters,
pytest plugins, skipped tests, dynamic or parameter-expanded instances, and
all possible service inputs are not evaluated. Therefore these are upstream
**test declarations**, not a count of all runnable scenarios. Each sync/async
definition is separate even when their assertions overlap. The inventory includes
Python internals, SDK library tests, generated API tests and example application
tests; the latter are identified as such rather than counted as SDK endpoints.

The crosswalk records each reviewed definition's exact pinned identity,
classification, actual named Blood fixture references, upstream sync/async
mode and syntactic parameter flag, offline evidence lane, evidence,
limitations, and source paths. Source-only and non-native/language-specific
review rows are explicit. Native means the compiled Blood execution engine;
it does not imply a live provider, and a mock HTTP transport is still a mock.
For a Python-specific assertion inside a portable case, retain the case and
describe the unmatched assertion or idiomatic substitute rather than excluding
the whole case from the denominator. A route, type, or helper name alone earns no behavioral credit.

| Classification | Meaning |
| --- | --- |
| Verified-equivalent | All material assertions and represented upstream parameter cases explicitly matched by native passing test evidence. |
| Verified-alternate | All material observable behavior matched by an explicitly described idiomatic Blood adaptation; Python class/error identity is not silently counted as equivalent. |
| Partial | Actual related fixture or concrete source evidence, but some assertions/cases/modes remain unmatched. |
| Missing | An identified behavior has no equivalent implementation in the audited source. |
| Unverified | A reviewer inspected the upstream declaration but has not established sufficient behavior evidence. |
| Not-applicable | A concrete language-specific Python mechanism itself has no Blood analogue (e.g. NumPy lookup introspection), not a blanket waiver of async behavior. |
| Not-reviewed | Exact upstream definition with no evidence row yet. Unknown, not failed. |


Both verified percentages divide only their corresponding complete counts by
the complete test-definition denominator minus individually justified
not-applicable rows. Unknown/partial/missing cases stay in the denominator.
The strict numerator excludes alternate representations; a second percentage
includes them. Neither figure is a statistical or weighted estimate of total
SDK parity. Reviewed fraction is audit progress, never implementation progress.

## Accepted-source audit snapshot for v0.17.0

The review covers the exact accepted source slices on top of the v0.16.0
baseline, excluding the larger pending API fixture matrices. It has reviewed
4,690/6,422 definitions (73.03% review progress). Of the 6,404 definitions
remaining after the 18 individually justified not-applicable rows,
6 are verified-equivalent (strict floor **0.093691%**) and 80 additional
verified-alternate. The combined complete verified floor is **86/6,404 =
1.342911%**. This is a conservative count of whole upstream test definitions
with explicit reviewed evidence, **not** a claim that just 1.34% of the SDK is
implemented or that the remaining definitions would fail.

| Upstream area | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated API resources | 3,793 | 0 | 0 | 3,250 | 0 | 543 | 0 | 0 |
| Library tests | 1,352 | 0 | 47 | 201 | 241 | 123 | 10 | 730 |
| Other tests and examples | 1,277 | 6 | 33 | 88 | 118 | 22 | 8 | 1,002 |
| All test definitions | 6,422 | 6 | 80 | 3,539 | 359 | 688 | 18 | 1,732 |

Every partial row now references actual named Blood native fixture declarations;
those 3,539 partial cases are evidence of substantive implemented behavior,
not proof of all upstream assertions. The 359 missing rows include non-indexed
example application obligations (including the pinned embedding queue example)
and advanced multi-lane/runner behaviors, not 359 missing REST routes.
Whole-case promotion requires exact evidence for all applicable assertions and
parameter cases, with a documented native adaptation where needed. Partial and
unknown rows remain in the denominator.

The [machine ledger](BehaviorEvidence.json) also lists 39 separately reviewed
source-only capabilities: 1 verified-equivalent, 21 verified-alternate,
9 partial, 5 missing, and 3 unverified. These are useful engineering checklist
items; they may overlap tests and are **not** combined with the 6,422 count.

## Other measured dimensions

At v0.16.0 the independent declaration audits identify 429/429 named HTTP methods
(427 distinct verb/path pairs), 30/30 named helpers, and 1,252/1,252 indexed public
type references (1,216 direct and 36 evidenced alternate). The joint native
Blood 0.0.21 gate passed 7,272/7,272 fresh offline fixtures and 23/23 independent
consumer fixtures. These are separate denominators; do not combine, average,
or equate them to behavior parity. Source-derived field names, discriminant,
required/nullable/default and nested schema audits, request construction, raw
response and streaming lifecycles, transport and retry behavior, authentication
provider and live-provider/OS verification remain distinct. No exhaustive live
provider, production TLS/WebSocket, Python Pydantic/reflection, or event loop
identity has been established. A separate opt-in [synthetic localhost
transport verifier](LocalTransportVerification.md) passed 4/4 native Linux
HTTPS/WSS tests (including wrong hostname/unknown CA rejection) with a temporary
CA and fixture-only authorization. This is neither a live service nor a
production/native TLS security certification; it does not increase the pinned
upstream whole-case numerator.

## Reproduction

The evidence ledger records explicitly reviewed rows; omitted exact inventory
entries are not-reviewed, not silently excluded. `tools/AuditBehaviorParity.py`
checks an already downloaded exact official archive and a local SDK checkout
without executing upstream Python, making network requests, reading credentials,
or running native code. It rejects invalid or duplicate test IDs, unknown or
ambiguous Blood test names, unpinned source paths, and verified claims without
native fixture references. The stored summary is compared to its recalculated
result. It reports exact counts and strict/alternate verification floors. The
checker cannot independently establish semantic equivalence or certify test
execution; those require source review and the documented release native gate.

```sh
python tools/AuditBehaviorParity.py --upstream-archive /path/to/pinned-source.tar.gz --repo .
python tools/tests/TestAuditBehaviorParity.py
```

Review new upstream test definitions on every upstream pin update and keep
source-only obligations separate rather than inventing an arbitrary combined
denominator. The assertion review and actual test execution are distinct from
this static crosswalk.
