# Behavioral parity evidence

This is a bounded, reproducible audit, not an estimate of all possible SDK behavior.
The reference is [openai-python at 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73),
with an exact official source archive SHA-256 of
`8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949`.
Initial audit baseline: v0.16.0 (`727772013499f33b15fc2df909af7a979874c511`). Latest tested increment builds on published v0.31.0 (`0d6e2b4d7bccf74ad4ac9fc359e6cd289faf5f4f`).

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

## Accepted-source audit snapshot for v0.27.0

Reviewed 116 previously unreviewed definitions: 29 complete native alternates, 55 partial, nine missing and 23 reviewed unverified. The 14 pinned Agent budget/default-environment definitions are complete explicit native alternatives. Added 15 verified trace/Decisions definitions, not claiming Python global log handlers, arbitrary streamed request input, WebSocket queue diagnostics or reusable concurrent Decisions admission. The remaining 54 reviewed Agents tool/file obligations have related fixture or source review only. No N/A addition: original SDK-facing 6,078, 27 individually justified N/A, unchanged 6,051 denominator. Prior v0.25→v0.26 +27 verified/−9 eligible is preserved in the historical snapshot above; current +29 whole verified is entirely numerator progress.

Reviewed 5,845/6,422 (91.02% review). Overall six equivalent +4,176 explicit alternate = **4,182/6,395 = 65.394840%**; strict 0.093823%. [SDK-facing](BehaviorScopes.md): **4,182/6,051 = 69.112543%**, strict 0.099157%; 870 partial, 484 missing, 156 reviewed unverified, 359 not reviewed. Optimistic non-missing ceiling 92.001322% is not estimated functionality. All3,793 generated-resource definitions retained.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,793 | 0 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 207 | 385 | 397 | 120 | 8 | 234 |
| Cross-cutting SDK candidates | 934 | 6 | 176 | 485 | 87 | 36 | 19 | 125 |
| SDK-facing candidate subtotal | 6,078 | 6 | 4,176 | 870 | 484 | 156 | 27 | 359 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 4,176 | 875 | 585 | 176 | 27 | 577 |

All 875 partial rows reference named related native fixtures. The machine ledger tracks 78 separate source cases (1 equivalent, 59 alternate, 11 partial, 4 missing, 3 unverified), excluded from the declaration denominator; 229 fixture files byte-fingerprinted. See the [durable goal checklist](ParityGoal.md).

## Accepted-source audit snapshot for v0.28.0

Reviewed 109 previously unreviewed pinned definitions and reassessed 14 earlier incomplete rows; 46 new whole verified native alternatives among 123 reviewed or updated definitions. No N/A or eligibility change. Source-exact Agent output/collection, local typed function invocation, schema formatting and authoritative typed errors provide explicit native evidence. Reassessment retains partial for automatic tool submission, Python reflection/v1-runtime-specific discriminator behavior, unsupported hosted actions, broader HTTPX2/WebSocket auth and redirect cases, and late collection/awaitable callbacks. All 3,793 generated definitions stay complete native alternate.

Reviewed 5,954/6,422 (92.71% review). Overall six equivalent +4,222 explicit alternate = **4,228/6,395 = 66.114152%**; strict 0.093823%. [SDK-facing](BehaviorScopes.md): **4,228/6,051 = 69.872748%**, strict 0.099157%; 917 partial, 502 missing, 154 reviewed unverified, 250 not reviewed. Optimistic non-missing ceiling 91.703851% is not a functionality estimate.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,793 | 0 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 251 | 410 | 415 | 118 | 8 | 149 |
| Cross-cutting SDK candidates | 934 | 6 | 178 | 507 | 87 | 36 | 19 | 101 |
| SDK-facing candidate subtotal | 6,078 | 6 | 4,222 | 917 | 502 | 154 | 27 | 250 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 4,222 | 922 | 603 | 174 | 27 | 468 |

All 922 partial rows reference named related native fixtures. The machine ledger tracks 84 separately reviewed source cases (1 equivalent, 65 alternate, 11 partial, 4 missing, 3 unverified), excluded from the declaration denominator; 237 fixture files byte-fingerprinted. See the [durable goal checklist](ParityGoal.md).

## Accepted-source audit snapshot for v0.29.0

Reviewed 50 previously unreviewed pinned definitions and reassessed four earlier partial rows; 34 new complete native-alternate definitions among 54 reviewed or updated cases. No N/A or eligibility change. Explicit registered Agent function receipt, source-exact nullable session wire, cursor/metadata, monotonic file processing, path template and delta cases, and actual provider request isolation have native offline evidence. Complete generated-resource stratum remains 3,793/3,793. Automatic tool orchestration, Python signature reflection, strict scalar testing-helper identity, and mutable auth override behavior stay partial or missing; fail-closed empty WS remains a deliberate limitation. No eligibility change.

Reviewed 6,004/6,422 (93.49% review). Overall six equivalent +4,256 explicit alternate = **4,262/6,395 = 66.645817%**; strict 0.093823%. [SDK-facing](BehaviorScopes.md): **4,262/6,051 = 70.434639%**, strict 0.099157%; 931 partial, 504 missing, 154 reviewed unverified, 200 not reviewed. Optimistic non-missing ceiling 91.670798% is not a capability estimate.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,793 | 0 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 261 | 421 | 417 | 118 | 8 | 126 |
| Cross-cutting SDK candidates | 934 | 6 | 202 | 510 | 87 | 36 | 19 | 74 |
| SDK-facing candidate subtotal | 6,078 | 6 | 4,256 | 931 | 504 | 154 | 27 | 200 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 4,256 | 936 | 605 | 174 | 27 | 418 |

All 936 partial rows reference named related native fixtures. Machine ledger tracks 89 separately reviewed source cases (1 equivalent, 69 alternate, 12 partial, 4 missing, 3 unverified), excluded from the definition denominator; 246 byte-fingerprinted fixture files. See the [durable Goal checklist](ParityGoal.md).

## Accepted-source audit snapshot for v0.30.0

Reviewed 102 previously unreviewed pinned definitions and reassessed 25 previously unverified rich progress rows; 39 new complete native-alternate definitions among 127 reviewed or updated cases. No N/A or eligibility change. Source-derived rich progress, routing, usage, Agent message/error/spend and Decisions raw request cases have native evidence. Complete generated-resource stratum remains 3,793/3,793. Shell values are inert; exact Python exception prose on three rich cases, mixed Content-Length wire case and reflection are still partial. The 49 Browser declarations reviewed missing and 31 socket reviewed (27 partial, three missing, one unverified) do not imply implementations. No eligibility change.

Reviewed 6,106/6,422 (95.08% review). Overall six equivalent +4,295 explicit alternate = **4,301/6,395 = 67.255668%**; strict 0.093823%. [SDK-facing](BehaviorScopes.md): **4,301/6,051 = 71.079160%**, strict 0.099157%; 966 partial, 556 missing, 130 reviewed unverified, 98 not reviewed. Optimistic non-missing ceiling 90.811436% is not a capability estimate.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,793 | 0 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 287 | 451 | 469 | 94 | 8 | 42 |
| Cross-cutting SDK candidates | 934 | 6 | 215 | 515 | 87 | 36 | 19 | 56 |
| SDK-facing candidate subtotal | 6,078 | 6 | 4,295 | 966 | 556 | 130 | 27 | 98 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 4,295 | 971 | 657 | 150 | 27 | 316 |

All 971 partial rows reference named related native fixtures. Machine ledger tracks 90 separately reviewed source cases (1 equivalent, 70 alternate, 12 partial, 4 missing, 3 unverified), excluded from the definition denominator; 255 byte-fingerprinted fixture files. See the [durable Goal checklist](ParityGoal.md).

## Accepted-source audit snapshot for v0.31.0

Reviewed all 98 previously unreviewed SDK-facing definitions: 29 new whole native-alternate, 41 partial, 9 missing and 19 reviewed unverified. No eligibility or N/A change. All 6,078 SDK-facing definitions now individually reviewed; this is review completion, not behavior completion. Exact Safety, credential, compressed transport, compact-trigger IDs, Agent environment/history, native raw stream and collection, Realtime/Sideband, PCM, typed constructor and foreground owned runner fixtures provide the new whole evidence. Three explicitly limited backend/replay cases and the custom Python subclass/options constructor remain partial. The 65 conservative source reviews do not infer missing functionality from class names or assign new whole credit. All 218 not-reviewed remaining definitions are examples or repository workflow, separately scoped.

Reviewed 6,204/6,422 (96.61% review); 6,078/6,078 SDK-facing individually reviewed. Overall **4,330/6,395 = 67.709148%** (6 equivalent +4,324 alternate), strict 0.093823%. [SDK-facing](BehaviorScopes.md): **4,330/6,051 = 71.558420%**, strict 0.099157%; 1,007 partial, 565 missing, 149 reviewed unverified, zero not reviewed. Optimistic non-missing ceiling 90.662700%, not an estimated capability percentage.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,793 | 0 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 292 | 478 | 475 | 98 | 8 | 0 |
| Cross-cutting SDK candidates | 934 | 6 | 239 | 529 | 90 | 51 | 19 | 0 |
| SDK-facing candidate subtotal | 6,078 | 6 | 4,324 | 1,007 | 565 | 149 | 27 | 0 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 4,324 | 1,012 | 666 | 169 | 27 | 218 |

All 1,012 partial definitions reference real named related native fixtures. Machine ledger tracks 90 separate source-only cases, unchanged (1 equivalent, 70 alternate,12 partial,4 missing,3 unverified), excluded from the definition denominator; 271 byte-fingerprinted fixture files. Review completion does not mean 100% SDK behavior. Follow [durable Goal](ParityGoal.md).

## Accepted-source audit snapshot for v0.32.0

Reassessed 26 already reviewed exact SDK-facing source definitions: 20 newly wholly verified native alternatives and six still partial. No new definition, eligibility or N/A change. Every 6,078 SDK-facing definition remains individually reviewed; this is not implementation completion. Exact visible null/sparse response snapshot projection and raw events, completed provider read histories and compaction progress are evidenced by actual native fixture matrices. Six incomplete sources remain partial: Python mutable event attribute override across await, two stream/eager file-search and one compaction restore source, and two context-budget reasoning sources; explicit foreground native behavior is not their missing mode.

Reviewed 6,204/6,422 (96.61% review); 6,078/6,078 SDK-facing individually reviewed. Overall **4,350/6,395 = 68.021892%** (6 equivalent +4,344 alternate), strict 0.093823%. [SDK-facing](BehaviorScopes.md): **4,350/6,051 = 71.888944%**, strict 0.099157%; 1,008 partial, 557 missing, 136 reviewed unverified, zero not reviewed. Optimistic non-missing ceiling 90.794910%, not estimated SDK functionality.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,793 | 0 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 312 | 479 | 467 | 85 | 8 | 0 |
| Cross-cutting SDK candidates | 934 | 6 | 239 | 529 | 90 | 51 | 19 | 0 |
| Example applications | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |

All 1,013 partial definitions reference actual related named native fixtures. 90 source-only obligations are unchanged, excluded from the source-definition denominators. No live provider or Python runtime identity claim.

## Other measured dimensions

At v0.16.0 the independent declaration audits identify 429/429 named HTTP methods
(427 distinct verb/path pairs), 30/30 named helpers, and 1,252/1,252 indexed public
type references (1,216 direct and 36 evidenced alternate). The v0.32.0 joint native Blood 0.0.21 gate passed
9,357/9,357 fresh offline SDK fixtures and 131/131 independent native consumers. These are separate denominators; do not combine, average,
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
