# Behavioral parity evidence

This is a bounded, reproducible audit, not an estimate of all possible SDK behavior.
The reference is [openai-python at 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73),
with an exact official source archive SHA-256 of
`8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949`.
Initial audit baseline: v0.16.0 (`727772013499f33b15fc2df909af7a979874c511`). Latest tested increment builds on published v0.25.0 (`7626a1a0d6bb8ce393af24a0cd6e64c9a323351c`).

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

## Accepted-source audit snapshot for v0.26.0

Exact admin external storage/key behavior, caller-owned platform classification and
headers, foreground hosted clock receipt opt-in and configured Chat post-open
read timeout/error behavior. No real provider or local clock effect, no Python
exception object identity/runtime import mechanism, no eager/stream clock lane.

54 previously unreviewed source definitions: 26 whole native alternate, nine
partial, one missing, nine reviewed unverified, nine individually justified N/A.
One additional prior partial Chat stream root case now verified native alternate.
The additional N/A are precisely six Python Generic/TypeVar runtime subclass
reflection tests (`tests/test_utils/test_typing.py`) and three exclusively Python
optional-package/import loader or module-class identity cases in `tests/test_lazy_imports.py`:
`test_aiohttp_is_only_loaded_when_requested`, `test_import_does_not_load_assistants`,
`test_concurrent_first_access_preserves_class_identity`. No portable HTTP/wire/value
assertion in those nine. The two mixed import/actual request-result cases remain partial,
and the computer helper is missing. Historical v0.25 denominator 6,060 is unchanged;
the current denominator is 6,051 (6,078 original SDK-facing minus 27 justified N/A).

Reviewed 5,729/6,422 (89.21% review progress). Overall 6 equivalent
+ 4,147 explicit native alternate = **4,153/6,395 = 64.941360%** whole-definition
floor, strict 0.093823%. [SDK-facing stratum](BehaviorScopes.md): 6,078 original,
27 N/A, **4,153/6,051 = 68.633284%** complete floor, strict 0.099157%.
Optimistic non-missing ceiling 92.150058% is not a functionality estimate. All
3,793 generated definitions remain verified explicit native alternate.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,793 | 0 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 195 | 340 | 392 | 97 | 8 | 319 |
| Cross-cutting SDK candidates | 934 | 6 | 159 | 475 | 83 | 36 | 19 | 156 |
| SDK-facing candidate subtotal | 6,078 | 6 | 4,147 | 815 | 475 | 133 | 27 | 475 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 4,147 | 820 | 576 | 153 | 27 | 693 |

All 820 partial rows reference named related native fixtures.
The [machine ledger](BehaviorEvidence.json) tracks 74 separate source cases
(1 equivalent,55 alternate,11 partial,4 missing,3 unverified), excluded from
the declaration denominator; 222 fixture files are byte-fingerprinted.
See the [durable goal checklist](ParityGoal.md).

## Other measured dimensions

At v0.16.0 the independent declaration audits identify 429/429 named HTTP methods
(427 distinct verb/path pairs), 30/30 named helpers, and 1,252/1,252 indexed public
type references (1,216 direct and 36 evidenced alternate). The v0.26.0 joint native Blood 0.0.21 gate passed
9,139/9,139 fresh offline SDK fixtures and 96/96 independent native consumers. These are separate denominators; do not combine, average,
or equate them to behavior parity. Source-derived field names, discriminant,
required/nullable/default and nested schema audits, request construction, raw
response and streaming lifecycles, transport and retry behavior, authentication
provider and live-provider/OS verification remain distinct. No exhaustive live
provider, production TLS/WebSocket, Python Pydantic/reflection, or event loop
identity has been established. A separate opt-in [synthetic localhost
transport verifier](LocalTransportVerification.md) passed 6/6 native Linux
HTTPS/WSS tests (including actual rejected upgrades and wrong hostname/unknown CA) with a temporary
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
