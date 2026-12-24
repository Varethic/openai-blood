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

Run the checker on the current committed ledger for the latest counts.
