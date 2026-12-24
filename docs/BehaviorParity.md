# Behavioral parity evidence

This is a bounded, reproducible audit, not an estimate of all possible SDK behavior.
The reference is [openai-python at 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73),
with an exact official source archive SHA-256 of
`8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949`.
Initial audit baseline: v0.16.0 (`727772013499f33b15fc2df909af7a979874c511`). Latest tested increment builds on published v0.21.0 (`d66cb4d4a903d24a64c24e35639788cc6fb387bc`).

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

## Accepted-source audit snapshot for v0.22.0

This tested-source increment builds on published v0.21.0. Native
PathChecked planners make all 233 Advanced empty-parameter route families
and 32 specialized Media/Responses planners expose exact pinned field
and diagnostic text. All 315 Advanced individual empty-ID cases and
multiple-ID guard ordering, 17 Response and 16 Media paired negative
fixture groups (70 individual specialized source assertions) are verified
in direct and structured-task lanes. The 538 mapped source declarations
retain previous route, notice and zero-dispatch evidence. The final
88 generated-resource partial definitions now have complete native
alternate evidence (42 Advanced deprecated path, 34 Responses/Conversations
path, 12 Media deprecated path). No live API is required or claimed.

Protected credential aliases (including the exact fourteen X.509
spellings), separate scoped credentials and redacted detailed issuer
response reasons gain native safety/transport-boundary assertions.
Thirty-one previously unreviewed source X.509 definitions now have
explicit review: 23 partial, seven missing, one unverified; no new
complete claim for those mixed hook/constructor/cookie/identity contracts.
The legacy Assistants helper now latches its first interval, checks six
terminal states by three pinned delays in direct/task lanes and returns
requires_action without automatic tool calls. Its larger source declaration
remains partial for actual caller HTTP option overrides. All original
language and live provider boundaries remain explicit.

Reviewed 5,138/6,422 (80.01% review progress). The complete
inventory retains examples and Python repository workflow definitions:
6 equivalent + 4,063 alternate = **4,069/6,404 = 63.538413%**
whole-definition evidence floor after 18 individually justified N/A.
Strict equivalent only 0.093691%.

The [SDK-facing candidate stratum](BehaviorScopes.md) retains 6,078
definitions; 18 justified N/A: **4,069/6,060 = 67.145215%** verified
whole-definition floor, strict 6/6,060 = 0.099010%. Its optimistic
non-missing ceiling 94.950495% is not a measured implementation estimate.
**All 3,793/3,793 pinned generated-resource test declarations have
complete native-alternate evidence, zero remaining partial in that
finite stratum.** This does not establish all possible input cases,
full SDK behavior, Python identity, or live API parity.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,793 | 0 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 176 | 194 | 269 | 118 | 8 | 586 |
| Cross-cutting SDK candidates | 934 | 6 | 94 | 298 | 37 | 9 | 10 | 480 |
| SDK-facing candidate subtotal | 6,078 | 6 | 4,063 | 492 | 306 | 127 | 18 | 1,066 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 4,063 | 497 | 407 | 147 | 18 | 1,284 |

All 497 partial rows reference actual related native fixtures.
The 101 missing example app definitions remain separate from SDK-facing
API obligations. The [machine evidence ledger](BehaviorEvidence.json)
tracks 55 separate source-only capabilities (1 equivalent,36 alternate,
11 partial,4 missing,3 unverified), not added to the declaration
denominator. Its 200 referenced fixture files are byte-fingerprinted.
See the durable [goal checklist](ParityGoal.md).

## Other measured dimensions

At v0.16.0 the independent declaration audits identify 429/429 named HTTP methods
(427 distinct verb/path pairs), 30/30 named helpers, and 1,252/1,252 indexed public
type references (1,216 direct and 36 evidenced alternate). The v0.22.0 joint native Blood 0.0.21 gate passed
9,032/9,032 fresh offline SDK fixtures and 76/76 independent native consumers. These are separate denominators; do not combine, average,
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
