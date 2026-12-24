# Behavioral parity evidence

This is a bounded, reproducible audit, not an estimate of all possible SDK behavior.
The reference is [openai-python at 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73),
with an exact official source archive SHA-256 of
`8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949`.
Initial audit baseline: v0.16.0 (`727772013499f33b15fc2df909af7a979874c511`). Latest reviewed increment builds on published v0.17.0 (`e15bb015e7ad09335043bfd40097908083d2e15f`).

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

## Accepted-source audit snapshot for v0.18.0

The review incorporates exact accepted native-tested Common, Data, Media,
Responses and Advanced increments on the v0.17.0 baseline, plus reviewed
Core and Advanced assertions where actual prior fixture evidence exists.
It has reviewed 4,920/6,422 definitions (76.61% review progress). The complete
review inventory retains examples and Python repository workflow tests:
6 equivalent + 1,353 explicit native-alternate = **1,359/6,397 =
21.244333%** whole-definition verified floor, after 25 individually justified
not-applicable rows. Strict equivalent only is 0.093794%.

For the SDK-facing candidate review universe, the separate reproducible
[scope audit](BehaviorScopes.md) identifies 6,078 definitions; after the
25 explicit Python-only N/A rows, 6,053 remain applicable or unknown.
**1,359/6,053 = 22.451677%** is the conservative whole-definition
verification floor including native alternates. The strict equivalent floor
is **6/6,053 = 0.099124%**. The optimistic non-missing ceiling is
95.076821%; it assumes every other incomplete or unreviewed non-missing
definition could eventually be verified, not that they pass today.
Neither boundary estimates all possible SDK behavior. In particular neither
the 100% indexed route/helper/type-name coverage nor the native test count
is a substitute for this audit.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 1,218 | 2,542 | 0 | 33 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 89 | 216 | 276 | 119 | 12 | 639 |
| Cross-cutting SDK candidates | 934 | 6 | 46 | 199 | 22 | 3 | 13 | 645 |
| SDK-facing candidate subtotal | 6,078 | 6 | 1,353 | 2,957 | 298 | 155 | 25 | 1,284 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 1,353 | 2,962 | 399 | 175 | 25 | 1,502 |

The generated resource subset has 1,218/3,793 (32.111785%) complete
verified native-alternate definitions, after exact argument/route/body,
typed result, raw/open lifetime or pre-network path rejection fixtures came
through native gates. Deprecation warnings, Python runtime/class identity
and remaining modes are explicitly limited where not verified. The
2,962 partial rows all still reference actual native fixture declarations,
a substantial evidence base without proof of all upstream assertions.
The 101 missing example-app rows are separate application implementations,
not 101 missing public SDK methods; portable SDK assertions in example
modules remain eligible for separately reviewed capabilities.

The [machine ledger](BehaviorEvidence.json) also lists 48 separate
source-only capabilities: 1 verified-equivalent, 29 verified-alternate,
11 partial, 4 missing and 3 unverified. They are not added to the
6,422 test-declaration count. The ledger's 177 referenced native fixture
files are byte-fingerprinted; semantic verification still requires actual
reviewed tests and documented release gates, not just this static checker.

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
python tools/AuditBehaviorScopes.py --upstream-archive /path/to/pinned-source.tar.gz --repo .
python tools/tests/TestAuditBehaviorScopes.py
```

Review new upstream test definitions on every upstream pin update and keep
source-only obligations separate rather than inventing an arbitrary combined
denominator. The assertion review and actual test execution are distinct from
this static crosswalk.
