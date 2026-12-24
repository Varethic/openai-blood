# Behavioral parity evidence

This is a bounded, reproducible audit, not an estimate of all possible SDK behavior.
The reference is [openai-python at 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73),
with an exact official source archive SHA-256 of
`8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949`.
Initial audit baseline: v0.16.0 (`727772013499f33b15fc2df909af7a979874c511`). Latest tested increment builds on published v0.19.0 (`4f89e57aebb8a90f44e5b108299a497f28ae9dd8`).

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

## Accepted-source audit snapshot for v0.20.0

This reviewed-source increment builds on published v0.19.0. The exact
pinned ordinary Advanced matrix now renders all 479 literal argument
groups (2,222 generated Python declarations), including 431 newly
exercised groups with exact native direct and task lanes. 1,826 previously
partial definitions now have complete native-alternate evidence; 176
retain explicit deprecation-warning limitations. Five stream-capable
ordinary request DTOs preserve the pinned explicit false/null distinction
with a separately tested buffered-true refusal and explicit SSE lifecycle.
The 78 specialized multipart/SDP/SSE declarations retain their separate
verified fixture/partial accounting.

The 100 source-pinned Media warning assertions now have exact explicit
native notice metadata; 88 are complete alternate, 12 remain partial for
exact Python path-error diagnostics. The source-generated 73 media groups
retain request/response/ownership/worker checks. Twenty-five Chat
recorded-source fixture declarations verify 11 ordinary completion
snapshots, 11 SSE snapshots (376 raw chunks and 756 event projections),
and three edge cases; 24 prior partial declarations have complete
native-alternate evidence, one retains exact Python diagnostic limits.
This is an assertion-level increase, not a route inventory increase.

A fresh review also caught 42 Advanced empty-path definitions counted as
complete in v0.19.0 despite an additional unimplemented deprecation-warning
assertion. They are now partial (the zero-dispatch proof remains valid). This
corrects historical overcredit rather than hiding the missing assertion. The
net increase over the previously published ledger is 1,896 complete cases.

Reviewed 5,067/6,422 (78.90% review progress). All 2,127 updated
declarations were already reviewed with partial evidence; 1,938 are now
complete native alternate. The complete inventory retains examples and
Python repository workflow tests: 6 equivalent + 3,743 explicit native
alternate = **3,749/6,393 = 58.642265%** whole-definition evidence floor
after 29 individually justified N/A. Strict equivalent only is 0.093853%.

The narrower [SDK-facing candidate stratum](BehaviorScopes.md) retains
6,078 definitions, after 29 individually N/A: **3,749/6,049 =
61.977186%** verified whole-definition floor, strict 6/6,049 = 0.099190%.
Its optimistic non-missing ceiling of 95.090098% is not a measured
implementation estimate. Generated resource tests are 3,493/3,793 =
92.090693% wholly verified alternate, with 300 remaining partial.
No route name, example namespace or partial case is silently counted
as complete. This is not a claim of 61.98% total SDK functionality.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,493 | 300 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 176 | 190 | 269 | 118 | 12 | 586 |
| Cross-cutting SDK candidates | 934 | 6 | 74 | 252 | 28 | 6 | 17 | 551 |
| SDK-facing candidate subtotal | 6,078 | 6 | 3,743 | 742 | 297 | 124 | 29 | 1,137 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 3,743 | 747 | 398 | 144 | 29 | 1,355 |

All 747 partial rows reference actual native fixture declarations. The
101 missing example app definitions remain separate from SDK-facing API
obligations. The machine [evidence ledger](BehaviorEvidence.json) has
49 separate source-only capabilities (1 equivalent, 30 alternate, 11
partial, 4 missing, 3 unverified), not added to the 6,422 declaration
denominator. Its 189 referenced fixture files are byte-fingerprinted;
exact source-mapped matrix references replace some broader earlier fixture
references. Static ledger validation is distinct from the integrated
native package and independent consumer gates. Follow the durable
[1:1 goal checklist](ParityGoal.md) for unresolved cases and release gates.

## Other measured dimensions

At v0.16.0 the independent declaration audits identify 429/429 named HTTP methods
(427 distinct verb/path pairs), 30/30 named helpers, and 1,252/1,252 indexed public
type references (1,216 direct and 36 evidenced alternate). The v0.20.0 joint native Blood 0.0.21 gate passed
9,004/9,004 fresh offline SDK fixtures and 69/69 independent native consumers. These are separate denominators; do not combine, average,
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
