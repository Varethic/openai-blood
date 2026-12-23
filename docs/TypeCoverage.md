# Pinned public type binding audit

Audit snapshot: `v0.11.0` release source. The `v0.10.0` base commit `49617685ab817ff5881ddd73b4c0d57391bf5865` independently passed the previous 954-declaration inventory; the v0.11 additional shape catalog adds 24 directly matched indexed names. Verify the current commit with `tools/CheckTypeBindings.ps1`. Upstream is [openai-python 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73).

This is an inventory of **identifiable model declarations and representations**, not a percentage of full Python SDK parity.

## Audit method and direct declaration results

The six pinned API indexes contain **1,252 distinct module-qualified public type references across 40 modules**. The audit extracted their Python import blocks with the Python standard-library AST parser, without importing or executing the upstream package. Relative re-exports were resolved through the public module imports to canonical class or alias names. Canonical mappings from the generated catalogs and exact scoped model declarations were checked against public Blood declarations in the cited committed source.

| Verified direct declared mapping category | Distinct pinned reference names |
| --- | ---: |
| Advanced canonical type mappings | 702 |
| Responses documented canonical shape mappings | 113 |
| Other scoped Responses and Conversations exact named types, deduplicated | 148 |
| Data-resource exact named model declarations | 15 |
| **Total direct mapped reference names** | **978 / 1,252** |

The updated direct inventory contains 978 target declarations; the offline checker verifies their presence in the selected release commit. The complete Advanced catalog contains 3,641 canonical model declarations, all present in this commit; only 702 match this particular API-index reference denominator. Those 702 include 593 record, 90 open-union and 19 open-string-enum reference mappings. All 394 prior Responses shape-catalog declaration names were present; 89 indexed names matched that crosswalk. The new 26 additional shape models include 24 distinct previously unreconciled indexed type names; two encoded/raw audio format variant class names are outside the public index denominator. Canonical nested models must not be added to the public API-index denominator.

## Additional representations, not direct declaration identity

A conservative, non-overlapping second pass identified 154 additional reference names with documented or explicitly matched alternate representations:

| Representation category | Additional pinned reference names |
| --- | ---: |
| Media export crosswalk | 47 |
| Common AI and Models crosswalk | 50 |
| Data aliases, shared shapes and tagged variants (27 declaration targets verified) | 45 |
| Responses documented union-shape groups | 12 |
| **Additional represented names** | **154** |

Thus 978 direct declaration mappings plus 154 alternate representations identify 1,132 of the pinned reference names. The remaining 120 were not reliably reconciled by this conservative audit. An unreconciled name is **not necessarily an absent implementation**: a type may be represented by dynamic JSON, a common wrapper, a tagged variant or a differently named model. Speculative envelope aliases were deliberately not counted.

The largest areas for further mapping and validation are nested beta Responses container/tool/context/audio/video records, stable Responses content/input/tool/configuration aliases, Conversations content shapes, and shared model identifiers, format, usage/reasoning and provider configuration types. Field presence, exact literal domains, nested unions, request-level schemas and Pydantic/JSON null-vs-omission semantics need separate verification. Python's async/event-loop, context-manager, automatic schema reflection and live-provider behavior are not established by declaration matching or offline fixtures.

## Existing inventories

- [REST operation binding inventory](OperationCoverage.json)
- [Generated helper binding inventory](HelperCoverage.json)
- [Advanced canonical models](AdvancedModels.json)
- [Responses shape catalog](ResponseShapeCatalog.md)
- [Media public type crosswalk](MediaParity.md)
- [Common AI type crosswalk](CommonAITypeCoverage.md)
- [Data job schemas](JobSchemas.md)
- [Full pinned parity matrix](Parity.md)

Route and helper checkers verify names independently of this public-type audit. A complete SDK parity claim requires field-by-field wire comparisons, semantics and tests, not a sum of binding or model declarations.