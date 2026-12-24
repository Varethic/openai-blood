# Behavioral parity evidence

This is a bounded, reproducible audit, not an estimate of all possible SDK behavior.
The reference is [openai-python at 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73),
with an exact official source archive SHA-256 of
`8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949`.
Initial audit baseline: v0.16.0 (`727772013499f33b15fc2df909af7a979874c511`). Latest tested increment builds on published v0.20.0 (`cbcd3c2485d61cbb0944fb90bd3ba647c172e69d`).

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

## Accepted-source audit snapshot for v0.21.0

This tested-source increment builds on published v0.20.0. Exact source
deprecation notices on 24 Advanced operations are explicitly exposed and
tested in 66 fixture groups covering 248 warning declarations; 206 valid
ordinary/stream declarations now have complete alternate evidence. The
42 invalid-path warning definitions remain partial for exact field-specific
diagnostic text. Six stable/Beta Responses ordinary delete definitions use
configured native unit success with bounded ownership rather than a raw
surrogate. Forty additional cross-cutting streaming definitions were
individually reviewed; 20 raw decoder/owned-body cases have complete
native alternate evidence including the finite opt-in 64 MiB+1 frame.
Other Python subclass, byte position, DONE-drain and transport obligations
remain explicitly partial, missing or unverified.

The pinned inventory and 6,078 SDK-facing candidate identities are unchanged.
Re-review restored 11 previously N/A declarations to the applicable denominator
because they contain portable assertions in addition to Python-specific ones.
The restored cases cover five selective file-copy value assertions, Bedrock
copy/reconfiguration values, vector upload preflight without effects, loose
mutable response snapshot preservation, incompatible callback handling,
public retry reason discriminants, and Assistants warning message/count.
All eleven remain partial, not credited as complete. This changes the
denominator from 6,049 to 6,060 without rewriting the historical v0.20
checkpoint. The ledger records the exact IDs, fixture references and
remaining limitations.

Reviewed 5,107/6,422 (79.52% review progress). The complete
inventory retains examples and Python repository workflow definitions:
6 equivalent + 3,975 explicit native alternate =
**3,981/6,404 = 62.164272%** whole-definition evidence floor, after 18
individually justified N/A. Strict equivalent only is 0.093691%.

The narrower [SDK-facing candidate stratum](BehaviorScopes.md) retains
6,078 definitions, after 18 individually N/A: **3,981/6,060 =
65.693069%** verified whole-definition floor, strict 6/6,060 = 0.099010%.
Its optimistic non-missing ceiling of 95.066007% is not a measured
implementation estimate. Generated resource definitions are
3,705/3,793 = 97.679937% wholly verified alternate, with 88 remaining
partial (42 Advanced warning paths, 34 Responses/Conversations paths,
12 Media paths). No route name, example namespace or partial case is
silently counted as complete. The 232 newly complete definitions are
distinct from the 11 denominator corrections.

| Scope | Total | Equivalent | Alternate | Partial | Missing | Unverified | N/A | Not reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Generated SDK resources | 3,793 | 0 | 3,705 | 88 | 0 | 0 | 0 | 0 |
| Specialized SDK library candidates | 1,351 | 0 | 176 | 194 | 269 | 118 | 8 | 586 |
| Cross-cutting SDK candidates | 934 | 6 | 94 | 275 | 30 | 8 | 10 | 511 |
| SDK-facing candidate subtotal | 6,078 | 6 | 3,975 | 557 | 299 | 126 | 18 | 1,097 |
| Example-app tests (separate scope) | 236 | 0 | 0 | 5 | 101 | 20 | 0 | 110 |
| Python repository workflow (separate scope) | 108 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| All test definitions | 6,422 | 6 | 3,975 | 562 | 400 | 146 | 18 | 1,315 |

All 562 partial rows reference actual native fixture declarations.
The 101 missing example app definitions remain separate from SDK-facing
API obligations. The machine [evidence ledger](BehaviorEvidence.json) has
52 separate source-only capabilities (1 equivalent, 33 alternate, 11
partial, 4 missing, 3 unverified), not added to the declaration denominator.
Its 198 referenced fixture files are byte-fingerprinted.
Static ledger validation is distinct from integrated native execution.
Follow the durable [1:1 goal checklist](ParityGoal.md).

## Other measured dimensions

At v0.16.0 the independent declaration audits identify 429/429 named HTTP methods
(427 distinct verb/path pairs), 30/30 named helpers, and 1,252/1,252 indexed public
type references (1,216 direct and 36 evidenced alternate). The v0.21.0 joint native Blood 0.0.21 gate passed
9,021/9,021 fresh offline SDK fixtures and 72/72 independent native consumers. These are separate denominators; do not combine, average,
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
