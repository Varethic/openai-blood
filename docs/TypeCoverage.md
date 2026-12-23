# Pinned public type binding audit

Audit snapshot: `v0.14.0`. The previous release `v0.13.0` was independently
verified at commit `66259c93a27be8d3127343cafd0fc20de9897a67`. Upstream is the
[exact openai-python pin](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73)
`3e432ed070623e8b2ea7e131d06b297ca0d36b73`.

This audit measures **identifiable source-qualified declared types and alternate
representations**, not complete Python SDK or field/behavioral parity.

## Exact denominator and declared bindings

The six pinned `api.md` indexes contain **1,252 distinct module-qualified public
type references across 40 modules**. Extract their Python import blocks via AST
without executing upstream code, resolve relative re-exports and aliases to
their canonical classes/aliases, and check the Blood names against actual
declared types in the selected SDK source.

| Direct declaration mapping category | Distinct indexed names |
| --- | ---: |
| Advanced canonical declarations | 697 |
| Responses documented shape mappings | 113 |
| Other scoped Responses and Conversations exact named models | 148 |
| Advanced public typed shapes | 8 |
| Common shared model/reasoning types | 6 |
| Responses typed environment/tool catalog | 29 |
| Strict Common AI named wire types | 46 |
| Responses typed content/input/status | 50 |
| Responses typed tools/context | 10 |
| Media exact named wire types | 7 |
| Data exact model bindings | 49 |
| **Total direct mappings** | **1,163 / 1,252** |

[DirectTypeBindings.json](DirectTypeBindings.json) has one distinct declared
Blood target per distinct canonical source definition. The accompanying
[AlternateTypeBindings.json](AlternateTypeBindings.json) maps other indexed
names to their actual canonical source, declared target(s), explicit
representation, evidence and limitations. These ledgers partition the
exact denominator without overlap.

The v0.14 audit corrects five genuine Conversations content re-exports
(`InputFileContent`, `InputImageContent`, `InputTextContent`,
`OutputTextContent`, and `RefusalContent`). Although the earlier audit found
separate declared Blood codecs for these and the corresponding stable Responses
types, their ultimate Python definition is identical. The stable canonical
references now point to the stricter Responses codecs and the five synonymous
index names are alternate mappings rather than extra direct declarations.
No previously mapped reference is removed from the reconciled total.

The Data exact catalog gives all 60 indexed Data names native wire
representations: 49 distinct declaration-backed primary mappings, 11 other
names sharing an exact record, genuine upstream alias, or typed container.
Fifteen of those 49 were previously direct; 34 previously alternate references
are now distinct direct declarations. Identical structural models are not
duplicated merely to inflate the name count.

## Alternate and unresolved names

| Non-overlapping alternate category | Indexed names |
| --- | ---: |
| Media documented named or tagged-variant/binary representations | 40 |
| Data shared exact native model or container aliases | 11 |
| Responses documented variant groups | 12 |
| Conversations genuine canonical re-exports | 5 |
| Common genuine shared wire aliases | 2 |
| **Total alternate representations** | **70** |

Thus 1,163 direct and 70 alternate mappings identify **1,233** indexed public
names. **19 remain unreconciled by this audit**, not necessarily unimplemented;
the exact names are recorded in the alternate ledger. Those remaining names are
in stable/beta Responses and Conversations response, input/context/steering and
stream/socket unions or related aliases. No endpoint count is derived from this
type inventory.

The separate route and helper ledgers verify named implementations for
429/429 pinned HTTP operation references and 30/30 documented helper
references. These numbers describe source inventories and tested bindings,
not complete behavioral equivalence. Dynamic JSON, intentionally open literal
sets, arbitrary metadata/schema values, structurally shared unions, exact field
presence, Python runtime model coercion/reflection, task/event-loop semantics,
live TLS/provider behavior and caller tool execution remain distinct questions.

## Reproducible check

From the SDK repository:

```
python tools/CheckTypeCrosswalk.py --archive UpstreamPython.tar.gz --ref v0.14.0 --require-alternates
```

Use the public archive at the exact pin; SHA-256 must be
`8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949`.
The Python checker does not import the upstream SDK or make network requests.
It extracts the exact index denominator, resolves every direct and alternate
canonical import, checks public native declarations in the selected Git commit,
disallows repeated canonical direct targets in newer audits, verifies alternate
evidence paths and ensures the direct, alternate and unresolved sets partition
the index. It verifies evidence of representations, not every field's semantics.
`--worktree` explicitly checks a candidate source tree instead of asserting
committed release status. Existing `tools/CheckTypeBindings.ps1` checks the
committed named declaration inventory separately.

## Supporting catalogs

- [REST operations](OperationCoverage.json) and [SDK helpers](HelperCoverage.json)
- [Advanced canonical types](AdvancedModels.json) and [public typed shapes](AdvancedPublicShapes.json)
- [Responses variant shapes](ResponseShapeCatalog.md) and typed [environment](ResponseTypedEnvironment.json),
  [content](ResponseTypedContent.json), [tools](ResponseTypedTools.json)
- [Media public type crosswalk](MediaTypeBindings.json)
- [Common shared types](CommonSharedTypeBindings.json) and [strict wire types](CommonTypedAI.json)
- [Data exact public bindings](DataExactBindings.json), [source-name inventory](DataExactSourceNames.json)
  and [typed operations](DataExactOperationBindings.json)
- [Full parity matrix](Parity.md)

A complete SDK parity claim requires field-by-field validation, behavior
and real supported-provider evidence, not a sum of the declarations and
alternate mappings.
