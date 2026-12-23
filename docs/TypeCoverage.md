# Pinned public type binding audit

Audit snapshot: `v0.13.0` release source. The `v0.12.0` base commit `afaccf3ae0577acd61b453f92949495b79555534` independently passed the previous 1,021-declaration inventory; this catalog adds 113 source-qualified, directly matched indexed names. Verify the current commit with `tools/CheckTypeBindings.ps1`. Upstream is [openai-python 3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73).

This is an inventory of **identifiable model declarations and representations**, not a percentage of full Python SDK parity.

## Audit method and direct declaration results

The six pinned API indexes contain **1,252 distinct module-qualified public type references across 40 modules**. The audit extracted their Python import blocks with the Python standard-library AST parser, without importing or executing the upstream package. Relative re-exports were resolved through the public module imports to canonical class or alias names. Canonical mappings from the generated catalogs and exact scoped model declarations were checked against public Blood declarations in the cited committed source.

| Verified direct declared mapping category | Distinct pinned reference names |
| --- | ---: |
| Advanced canonical type mappings | 702 |
| Responses documented canonical shape mappings | 113 |
| Other scoped Responses and Conversations exact named types, deduplicated | 148 |
| Data-resource exact named model declarations | 15 |
| Advanced public typed shapes | 8 |
| Common shared literal and reasoning types | 6 |
| Responses typed environment and tools | 29 |
| Strict Common AI named wire types | 46 |
| Responses typed content, input and status types | 50 |
| Responses typed tool and context types | 10 |
| Media exact named wire types | 7 |
| **Total direct mapped reference names** | **1,134 / 1,252** |

The updated direct inventory contains 1,134 target declarations; the offline checker verifies their presence in the selected release commit. The complete Advanced catalog contains 3,641 canonical model declarations, all present in this commit; only 702 match this particular API-index reference denominator. Those 702 include 593 record, 90 open-union and 19 open-string-enum reference mappings. All 394 prior Responses shape-catalog declaration names were present; 89 indexed names matched that crosswalk. The v0.11 additional 26 shape models include 24 distinct previously unreconciled indexed type names; two encoded/raw audio format variant class names are outside the public index denominator. The three v0.12 slice crosswalks name 43 additional distinct declarations: 8 Advanced public shapes, 6 Common shared literal/reasoning types, and 29 Responses environment/tool shapes. Three of the Common references already had alternate representations; the other 40 were previously unreconciled. The v0.13 strict Common AI catalog maps 46 previously alternate indexed references to 46 distinct declared wire codecs (including three already-existing exact types); 272 newly generated declarations include additional nested shapes. The Responses content catalog adds 50 formerly unreconciled indexed references. The tool/context catalog adds 10 formerly unreconciled indexed references; its two internal ToolChoice roots and equivalent nested aliases do not increase the indexed denominator. The seven additional media mappings promote previously alternate references to verified distinct declared codecs, selecting the stricter media representation where available. Canonical nested models must not be added to the public API-index denominator.

## Additional representations, not direct declaration identity

A conservative, non-overlapping second pass identified 99 additional reference names with documented or explicitly matched alternate representations:

| Representation category | Additional pinned reference names |
| --- | ---: |
| Media export crosswalk | 40 |
| Common AI genuine shared wire aliases | 2 |
| Data aliases, shared shapes and tagged variants (27 declaration targets verified) | 45 |
| Responses documented union-shape groups | 12 |
| **Additional represented names** | **99** |

The remaining two Common references are genuine shared aliases: `ResponsesModel` uses the same wire codec as `AllModels`, and `ChatCompletionReasoningEffort` shares the nullable reasoning effort definition represented by `CommonTypedReasoningEffort`. Neither is counted as a distinct direct declaration solely for an alternate Python import name.

Thus 1,134 direct declaration mappings plus 99 alternate representations identify 1,233 of the pinned reference names. The remaining 19 were not reliably reconciled by this conservative audit. An unreconciled name is **not necessarily an absent implementation**: a type may be represented by dynamic JSON, a common wrapper, a tagged variant or a differently named model. Speculative envelope aliases were deliberately not counted.

The largest areas for further mapping and validation are remaining beta/stable Responses response, input, context, steering and websocket union/alias mappings. The exact remaining references will be reconciled against their canonical types as their models are verified. Previously counted alternates have differing degrees of field-level and behavioral fidelity. Field presence, exact literal domains, nested unions, request-level schemas and Pydantic/JSON null-vs-omission semantics need separate verification. Python's async/event-loop, context-manager, automatic schema reflection and live-provider behavior are not established by declaration matching or offline fixtures.

## Existing inventories

- [REST operation binding inventory](OperationCoverage.json)
- [Generated helper binding inventory](HelperCoverage.json)
- [Advanced canonical models](AdvancedModels.json)
- [Responses shape catalog](ResponseShapeCatalog.md)
- [Media public type crosswalk](MediaParity.md)
- [Media strict wire type catalog](MediaTypeBindings.json)
- [Common AI type crosswalk](CommonAITypeCoverage.md)
- [Common shared type bindings](CommonSharedTypeBindings.json)
- [Advanced public shape bindings](AdvancedPublicShapes.json)
- [Responses typed environment catalog](ResponseTypedEnvironment.json)
- [Responses typed content catalog](ResponseTypedContent.json)
- [Common strict wire type catalog](CommonTypedAI.json)
- [Responses typed tool/context catalog](ResponseTypedTools.json)
- [Data job schemas](JobSchemas.md)
- [Full pinned parity matrix](Parity.md)

Route and helper checkers verify names independently of this public-type audit. A complete SDK parity claim requires field-by-field wire comparisons, semantics and tests, not a sum of binding or model declarations.
