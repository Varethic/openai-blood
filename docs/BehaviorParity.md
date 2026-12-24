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

## Accepted-source audit snapshot for v0.23.0

The v0.22.0 checkpoint finished the finite generated-resource
test-definition stratum (3,793/3,793 native-alternate). This release
retains those exact results while deepening cross-cutting and specialized
library evidence. All 30 new native test declarations and 83 selected
regressions passed before the full integrated gate.

Explicit foreground function caller-policy admission checks before
argument/effect handling, preserves immutable captured declaration and
durable checkpoint identity, and never re-executes completed imported
history. The selected pure nonstream precedence source declaration has
complete native-alternate evidence; other stream/eager/hosted or context
cases remain partial. A basic caller-fed Responses WS accumulator retains
two exact 2,048-element sparse numeric grids and detached snapshots, raw
terminal/presence and basic text/tool/metadata projection. This does not
implement a native socket session, multiplexed lanes or all rich events.

Explicit buffered response parsing verifies bool/model/text, UTF-8/BOM
and UTF-16, exact large JSON/numbers and per-reader numeric bounds.
Three public pinned synthetic Bedrock signature vectors match exact
canonical hashes/date/authorization; explicit buffered framing guards
are native-tested. Explicit native WSS initial status classification and
trusted captured response decode are separate; native runtime exposes
status but not rejected body/headers. The synthetic local fixture checks
eleven representative real rejected statuses, a redirect not followed,
malformed upgrade and TLS hostname/CA boundaries. X509 exact matching
Host assertions and explicit Latin-1 text read exercise pinned native
mock direct/task behavior; raw Host overrides and unconfirmed origins
remain refused.

226 additional source declarations were reviewed: 116 X509 identity,
authority, hardening, regression and transport; 88 Bedrock/Vertex/socket
upgrade cases; 22 buffered-response cases. Former unverified accumulator
and missing runner declarations now have specific evidence where tested.
Only seventeen newly complete whole definitions are credited. Partial,
missing, unverified, language-specific identity/metadata and transport
limits are retained individually.

Reviewed 5,364/6,422 (83.53% review progress). Overall
6 equivalent + 4,080 native alternate = **4,086/6,404 = 63.803873%**
whole-definition evidence floor after 18 justified N/A, strict 0.093691%.

The [SDK-facing candidate stratum](BehaviorScopes.md) retains 6,078
definitions; 18 individually justified N/A: **4,086/6,060 = 67.425743%** verified
whole-definition floor, strict 6/6,060 = 0.099010%. Optimistic non-missing
ceiling 94.306931% is a hypothetical boundary, not estimated coverage.
All 3,793 pinned generated-resource definitions remain complete explicit
native alternate, not an exhaustive SDK/runtime/functionality estimate.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,793 | 0 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 181 | 293 | 274 | 97 | 8 | 498 |
| Cross-cutting SDK candidates | 934 | 6 | 106 | 376 | 71 | 23 | 10 | 342 |
| SDK-facing candidate subtotal | 6,078 | 6 | 4,080 | 669 | 345 | 120 | 18 | 840 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 4,080 | 674 | 446 | 140 | 18 | 1,058 |

All 674 partial rows reference actual related native fixtures.
The 101 missing example app definitions remain separate from SDK-facing
obligations. The [machine evidence ledger](BehaviorEvidence.json) tracks
61 source-only cases (1 equivalent,42 alternate,11 partial,4 missing,
3 unverified), not added to the declaration denominator. Its
207 referenced fixture files are
byte-fingerprinted. See the durable [goal checklist](ParityGoal.md).

## Other measured dimensions

At v0.16.0 the independent declaration audits identify 429/429 named HTTP methods
(427 distinct verb/path pairs), 30/30 named helpers, and 1,252/1,252 indexed public
type references (1,216 direct and 36 evidenced alternate). The v0.23.0 joint native Blood 0.0.21 gate passed
9,062/9,062 fresh offline SDK fixtures and 82/82 independent native consumers. These are separate denominators; do not combine, average,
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
