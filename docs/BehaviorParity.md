# Behavioral parity evidence

This is a bounded, reproducible audit, not an estimate of all possible SDK behavior.
The reference is [openai-python at 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73),
with an exact official source archive SHA-256 of
`8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949`.
Initial audit baseline: v0.16.0 (`727772013499f33b15fc2df909af7a979874c511`). Latest reviewed increment builds on published v0.18.0 (`d5314272c8d97ee031ab0c4c6e33a52b4ce3b475`).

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

## Accepted-source audit snapshot for v0.19.0

The review incorporates the reviewed, native-tested Responses typed request
and explicit function-runner additions, Common native model/wire and parser
fixtures, Media/Azure cases, Advanced positive/multipart and SSE operations
and transcript grouping, and Core retry summary, redirect and Bedrock copy
behavior on the published v0.18.0 baseline. The full integrated release gate
is a separate verification step. The evidence has reviewed
5,067/6,422 definitions (78.90% review progress),
including 147 newly reviewed declarations and 494 additional verified
alternate classifications compared with the v0.18 ledger. The complete
inventory retains examples and Python repository workflow tests:
6 equivalent + 1,847 explicit native-alternate =
**1,853/6,393 = 28.984827%**
whole-definition verified floor, after 29 individually justified
not-applicable rows. Strict equivalent only is 0.093853%.

For the SDK-facing candidate review universe, the separate reproducible
[scope audit](BehaviorScopes.md) identifies 6,078 definitions; after
the 29 explicit Python-only N/A rows, 6,049
remain applicable or unknown. **1,853/6,049 =
30.633163%** is the conservative
whole-definition verification floor including native alternates. Strict
equivalent alone is **6/6,049 =
0.099190%**. The optimistic non-missing
ceiling is 95.090098%; that assumes all
other incomplete or unreviewed non-missing definitions might eventually be
verified, not that they pass today. Neither bound estimates all possible
SDK behavior. The native test count and the complete indexed route/helper/type
name reconciliation are separate evidence dimensions.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 1,621 | 2,172 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 152 | 214 | 269 | 118 | 12 | 586 |
| Cross-cutting SDK candidates | 934 | 6 | 74 | 252 | 28 | 6 | 17 | 551 |
| SDK-facing candidate subtotal | 6,078 | 6 | 1,847 | 2,638 | 297 | 124 | 29 | 1,137 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 1,847 | 2,643 | 398 | 144 | 29 | 1,355 |

The generated resource subset has 1,621/3,793
(42.736620%) complete verified
native-alternate definitions. The remaining 2,172 generated
definitions have narrower actual evidence. Exact route fixtures cover the
pinned literal request parameters, typed result, raw/open ownership and
explicit pre-network parameter rejection as applicable. In particular, the
115 Responses/Conversations paired tests exercise all 117 literal cases
mapped to 230 upstream declarations; 40 remain partial for typed native
path-error diagnostics or the normal empty-result representation. The 437
separate request-codec tests and 15 foreground function-runner fixtures add
typed and durable lifecycle behavior but are not counted as hundreds of
upstream declarations. Streaming/eager, hosted tools and Python reflection
still differ. Advanced non-deprecated special/multipart/SSE fixtures map
48 whole alternate declarations; 30 deprecated SSE declarations remain
partial due to Python warning assertions. Sixteen container/skill attachment
cases with earlier narrower evidence were upgraded by exact fixture matches,
not counted twice.

All 2,643 partial rows reference actual native fixture
declarations, not proof of every upstream assertion. The 101 missing example
app rows remain separate application implementations, not 101 missing public
SDK methods; portable SDK assertions in example modules remain eligible for
review. The [machine ledger](BehaviorEvidence.json) lists 48 separate
source-only capabilities (1 equivalent,
29 alternate, 11 partial,
4 missing, 3 unverified), not added to the
6,422 test-declaration denominator. Its 200 referenced
native fixture files are byte-fingerprinted. Actual execution and semantic
review remain necessary; this static checker does not certify either.

## Other measured dimensions

At v0.16.0 the independent declaration audits identify 429/429 named HTTP methods
(427 distinct verb/path pairs), 30/30 named helpers, and 1,252/1,252 indexed public
type references (1,216 direct and 36 evidenced alternate). The published v0.18.0 joint native Blood 0.0.21 gate passed
7,836/7,836 fresh offline fixtures and 41/41 independent native consumers. These are separate denominators; do not combine, average,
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
