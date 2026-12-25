# Behavior audit scope and interpretation

[BehaviorParity.md](BehaviorParity.md) defines the original pinned
test-declaration review inventory. This supplemental scope partition separates
SDK-facing candidates from example applications and Python-specific
repository workflows; it does not remove their definitions from the source
inventory or mark them not-applicable.

## Reproducible classification

`AuditBehaviorScopes.py` reads the exact same pinned upstream source archive
and the evidence ledger, revalidates evidence IDs, named fixture references,
stored whole-definition summary and fixture fingerprint, then classifies
test modules:

- **Generated resource SDK tests:** `tests/api_resources/**`.
- **Specialized SDK library candidates:** other `tests/lib/**`.
- **Cross-cutting SDK candidates:** remaining test declarations, including
  internal/runtime mechanisms that still require assertion-level review.
- **Example-app tests:** modules importing `examples` or `examples.*`
  explicitly (AST), and the pinned `tests/test_example_programs.py` runner.
- **Python repository workflow:** pinned `tests/test_uv_workflows.py`
  (UV/Python packaging, lockfile/source and dependency security workflow).

Example and repository categories take precedence. The report lists their
exact source files and classification rationale. Module classification
does **not** prove every assertion is confined to application code. An example
test may expose a portable SDK obligation; that assertion should be separately
mapped to its SDK behavior, not silently discarded. Conversely, an entire
missing example application is not a missing public SDK method.

The SDK-facing candidate universe is the first three strata combined.
It includes unreviewed and internal tests and is not an exhaustive denominator
of public SDK behavior. Only explicitly reviewed Python-only mechanisms are
marked not-applicable; mixed portable/Python identity assertions remain in
the denominator. Native structured concurrency and HTTP stubs are not
automatically equivalent to Python asyncio or a live provider.

```sh
python tools/AuditBehaviorScopes.py --upstream-archive /path/to/openai-python-pinned.tar.gz --repo .
python tools/tests/TestAuditBehaviorScopes.py
```

## Coverage boundaries, not estimated odds

For each scope, the denominator is all pinned definitions in that scope
minus explicit, individually reviewed not-applicable rows. Unknown,
unverified, partial and missing rows stay in the denominator. The report
includes:

- Strict whole-definition verification floor: verified equivalent / denominator.
- Whole-definition verification floor including explicit native alternates:
  (verified equivalent + verified alternate) / denominator.
- **Optimistic non-missing ceiling:** (denominator − explicitly missing rows)
  / denominator. This assumes every partial, unverified and unreviewed
  non-missing definition could ultimately be verified. It is not present
  implementation coverage, a statistical confidence interval, a live test
  result, or a claim these unknowns are likely to pass.

These boundaries describe the finite **review inventory** only, not the
percentage of all possible runtime behavior or literal Python syntax parity.
The source-only capability ledger, generated operation/type name counts,
native test-suite counts and independent transport checks remain separate
evidence dimensions.

For orientation, the initial v0.17 review snapshot contained 6,422 definitions:
3,793 generated SDK resources, 1,351 specialized SDK library candidates,
934 cross-cutting SDK candidates, 236 example-app and 108 Python repository
workflow definitions. The SDK-facing snapshot therefore had 6,078 candidate
definitions, or 6,060 applicable-or-unknown after 18 explicitly reviewed
Python-only N/A rows. This was 86 wholly verified definitions including
native alternates (1.419142% floor); six were strict equivalent (0.099010%).
That snapshot had 258 explicitly missing SDK-facing definitions
(95.742574% optimistic non-missing ceiling), 3,534 partial, 668 reviewed
unverified and 1,514 not reviewed. It was not 100% verified behavioral
parity despite complete public REST/helper/type-name inventories.

The v0.20 reviewed-source snapshot has the same 6,422 pinned definitions
and 6,078 SDK-facing candidates, 6,049 applicable or unknown after 29
individually reviewed N/A rows. 3,749/6,049 = **61.977186%** complete
whole-definition evidence floor including verified alternates; strict
6/6,049 = 0.099190%. There are 742 partial, 297 missing, 124 reviewed
unverified, and 1,137 not-reviewed SDK-facing definitions. The narrowed
generated component is 3,493/3,793 = 92.090693% verified native alternate.
The optimistic non-missing ceiling remains 95.090098%, a hypothetical
boundary not implementation completeness. Entire pinned inventory floor:
3,749/6,393 = 58.642265%. Source-only obligations are separate. See
[ParityGoal.md](ParityGoal.md) for the durable remaining-work checklist.

The v0.21 snapshot retains the same inventory and module-classification
scope. The pinned inventory and 6,078 SDK-facing candidate identities are unchanged.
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

3,981/6,060 = **65.693069%** SDK-facing verified whole-definition floor,
strict 6/6,060 = 0.099010%; 557 partial, 299 missing, 126 reviewed
unverified, and 1,097 not reviewed. Generated component:
3,705/3,793 = 97.679937%. Optimistic non-missing ceiling: 95.066007%.
Whole inventory: 3,981/6,404 = 62.164272%. The prior v0.20 snapshot above
is historical and unchanged. This is not estimated functionality.

The v0.22 snapshot retains the same pinned IDs, scope classifications
and 18 independently justified N/A. All 3,793 generated-resource
definitions now have complete verified native-alternate evidence.
**4,069/6,060 = 67.145215%** SDK-facing whole-definition floor, strict
6/6,060 = 0.099010%; 492 partial, 306 missing, 127 reviewed unverified
and 1,066 not reviewed. Optimistic non-missing ceiling 94.950495%.
Complete pinned inventory floor 4,069/6,404 = 63.538413%, with 5,138/6,422
reviewed. The previous v0.20 and v0.21 checkpoints above are historical.
The generated stratum result is not an exhaustive percentage of all
possible runtime behavior, SDK functionality or live-provider usage.


The v0.23 snapshot preserves the same denominator and 18 individually
justified N/A. All 3,793 generated-resource definitions are still
verified explicit native alternate. 226 additional pinned declarations
reviewed, plus earlier partial/unverified/missing cases deepened.
**4,086/6,060 = 67.425743%** SDK-facing verified whole-definition floor,
strict 6/6,060 = 0.099010%; 669 partial, 345 missing,
120 reviewed unverified and 840 not reviewed.
Optimistic non-missing ceiling 94.306931%. Complete pinned inventory floor
4,086/6,404 = 63.803873%, with 5,364/6,422 reviewed. Historical checkpoints
above remain unmodified. Neither count estimates total SDK functionality.

The v0.24 snapshot retains the same denominator and 18 individually
justified N/A. All 3,793 generated-resource definitions remain verified
explicit native alternate. 71 previously unreviewed definitions and
16 previously missing Responses session cases were reviewed/deepened.
**4,113/6,060 = 67.871287%** SDK-facing verified whole-definition floor,
strict 6/6,060 = 0.099010%; 725 partial, 330 missing,
123 reviewed unverified and 769 not reviewed.
Optimistic non-missing ceiling 94.554455%. Whole pinned inventory
4,113/6,404 = 64.225484%, 5,435/6,422 reviewed. Historical checkpoints remain
unchanged; neither metric estimates total SDK functionality.

The v0.25 snapshot retains the same pinned 6,078 SDK-facing definitions,
18 justified N/A, and all 3,793 generated definitions verified explicit
native alternate. 240 previously unreviewed exact definitions reviewed;
13 new complete alternates. **4,126/6,060 = 68.085809%** SDK-facing floor,
strict 0.099010%; 807 partial, 474 missing, 124 reviewed unverified, 529 not reviewed. Optimistic non-missing ceiling 92.178218% is a hypothetical
boundary. Whole pinned inventory 4,126/6,404 = 64.428482%, 5,675/6,422 reviewed.
124 source-reviewed gaps are explicit computer/browser toolset/driver
obligations, not a regression or a new denominator. Historical snapshots
remain unchanged.

v0.26 retains the same exact raw 6,078 SDK-facing definitions, but increases
explicit individually reviewed N/A from 18 to 27 (six pure Python Generic/TypeVar
reflection and three exclusively Python lazy import/optional-package/class identity).
See [review rationale](BehaviorParity.md) and the exact ledger rows. Mixed
portable assertions stay applicable; the prior 6,060 denominator is historical.
v0.26 evidence floor **4,153/6,051 = 68.633284%**, strict 0.099157%; 815 partial, 475 missing, 133 reviewed unverified, 475 not reviewed.
Overall 4,153/6,395 = 64.941360%, 5,729/6,422 reviewed; optimistic non-missing
ceiling 92.150058% is not a functionality estimate. All3,793 generated definitions retained.

The v0.27 audited snapshot retains the same pinned 6,078 SDK-facing definitions, 27 individually reviewed N/A (6,051 eligible or unknown), unchanged all3,793 generated whole native-alternate definitions. Added 116 source review rows: 29 whole verified,55 partial,nine missing,23 reviewed unverified. No eligibility change: **4,182/6,051 = 69.112543%**, strict 0.099157%; 870 partial, 484 missing, 156 reviewed unverified, 359 not reviewed. Whole inventory 4,182/6,395 = 65.394840%, 5,845/6,422 reviewed. Optimistic non-missing ceiling 92.001322%, not estimated SDK functionality. Earlier v0.25→v0.26 +27 verified and −9 eligibility is historical and fully auditable in the exact nine source IDs/rationale.

The v0.28 audited snapshot retains the same pinned 6,078 SDK-facing definitions and 27 individually justified N/A. Reviewed 109 previously unreviewed pinned definitions and reassessed 14 earlier incomplete rows; 46 new whole verified native alternatives among 123 reviewed or updated definitions. No N/A or eligibility change. No eligibility change: **4,228/6,051 = 69.872748%**, strict 0.099157%; 917 partial, 502 missing, 154 reviewed unverified, 250 not reviewed. Whole inventory 4,228/6,395 = 66.114152%, 5,954/6,422 reviewed. Optimistic non-missing ceiling 91.703851%, not estimated functionality. All 3,793 generated cases unchanged.

The v0.29 audited snapshot retains the same pinned 6,078 SDK-facing definitions and 27 individually justified N/A. Reviewed 50 previously unreviewed pinned definitions and reassessed four earlier partial rows; 34 new complete native-alternate definitions among 54 reviewed or updated cases. No N/A or eligibility change. **4,262/6,051 = 70.434639%**, strict 0.099157%; 931 partial, 504 missing, 154 reviewed unverified, 200 not reviewed. Whole inventory 4,262/6,395 = 66.645817%, 6,004/6,422 reviewed. Optimistic non-missing ceiling 91.670798%, not estimated functionality. All 3,793 generated definitions unchanged.

The v0.30 audited snapshot retains the same pinned 6,078 SDK-facing definitions and 27 individually justified N/A. Reviewed 102 previously unreviewed pinned definitions and reassessed 25 previously unverified rich progress rows; 39 new complete native-alternate definitions among 127 reviewed or updated cases. No N/A or eligibility change. **4,301/6,051 = 71.079160%**, strict 0.099157%; 966 partial, 556 missing, 130 reviewed unverified, 98 not reviewed. Whole inventory 4,301/6,395 = 67.255668%, 6,106/6,422 reviewed. Optimistic non-missing ceiling 90.811436%, not estimated functionality. All 3,793 generated definitions unchanged.

The v0.31 snapshot explicitly reviews all 6,078 SDK-facing definitions. Reviewed all 98 previously unreviewed SDK-facing definitions: 29 new whole native-alternate, 41 partial, 9 missing and 19 reviewed unverified. No eligibility or N/A change. All 6,078 SDK-facing definitions now individually reviewed; this is review completion, not behavior completion. **4,330/6,051 = 71.558420%**, strict 0.099157%; 1,007 partial, 565 missing, 149 reviewed unverified, zero not reviewed. Overall 4,330/6,395 = 67.709148%, 6,204/6,422 reviewed, remaining218 separately scoped. The optimistic non-missing ceiling 90.662700% is not estimated SDK functionality.

The v0.32 snapshot retains all 6,078 SDK-facing definitions individually reviewed. Reassessed 26 already reviewed exact SDK-facing source definitions: 20 newly wholly verified native alternatives and six still partial. No new definition, eligibility or N/A change. Every 6,078 SDK-facing definition remains individually reviewed; this is not implementation completion. **4,350/6,051 = 71.888944%**, strict 0.099157%; 1,008 partial, 557 missing, 136 reviewed unverified, zero not reviewed. Whole inventory 4,350/6,395 = 68.021892%, 6,204/6,422 reviewed. Optimistic non-missing ceiling 90.794910%, not estimated SDK functionality. All 3,793 generated definitions and 27 N/A unchanged.

Run the checker on the current committed ledger for the latest counts.
