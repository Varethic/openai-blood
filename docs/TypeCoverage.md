# Pinned public type binding audit

Audit snapshot: `v0.17.0`. The same direct/alternate index was independently checked for
`v0.16.0` at commit `727772013499f33b15fc2df909af7a979874c511`. Upstream is the
[exact openai-python pin](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73).

This audit measures **identifiable source-qualified declared types and alternate
representations**, not complete Python SDK or field/behavioral parity.

## Exact denominator and declared bindings

The six pinned `api.md` indexes contain **1,252 distinct module-qualified public
type references across 40 modules**. Extract their Python import blocks via AST
without executing upstream code, resolve relative re-exports and aliases to
their canonical classes/aliases, and check the Blood names against actual
public declared types in the selected SDK source.

| Direct declaration mapping category | Indexed names |
| --- | ---: |
| Advanced canonical declarations | 696 |
| Advanced public typed shapes | 8 |
| Responses documented shape mappings | 113 |
| Other scoped Responses and Conversations named models | 144 |
| Responses typed environment | 29 |
| Responses typed content | 50 |
| Responses typed tools | 10 |
| Responses typed context | 28 |
| Responses typed events | 8 |
| Common shared model/reasoning types | 6 |
| Strict Common AI named wire types | 46 |
| Media exact typed wire types | 21 |
| Media closed literal enumerations | 8 |
| Data exact model bindings | 49 |
| **Total direct mappings** | **1,216 / 1,252** |

[DirectTypeBindings.json](DirectTypeBindings.json) assigns one distinct
public Blood declaration per directly mapped canonical Python source definition.
[AlternateTypeBindings.json](AlternateTypeBindings.json) maps other indexed
names to their actual canonical source, declared target(s), explicit
representation, evidence and limitations. These ledgers partition the exact
denominator without overlap and enforce canonical uniqueness of direct targets.

In this audit, the native Responses Context and Events catalogs add **19
formerly unreconciled** public names, promote **12** previously alternate
public names to distinct native declarations, and remap five already-direct
public names to deeper native codecs. Exact canonical import resolution, frozen
source hashes and declarations were checked. The broader generated catalogs
contain many other nested declarations; they are not counted in the 1,252-name
public index. The Responses collectors and socket/event adapters remain a
separate behavioral testing concern.

The media audit promotes **22** previously alternate public references: eleven
unique strict records, three strict tagged unions, and eight exact closed
literal enums. For those eleven records, the independently resolved pinned
source and the native records agree on sixty top-level wire-field occurrences;
for the three unions the source and declaration arm counts agree; for the
eight literal enums all 44 source literal occurrences match. Open model
identifiers stay alternate, and these comparisons are not claims about every
nested field, runtime coercion or live API response.

The previous v0.14 audit corrected five genuine Conversations content re-exports
(`InputFileContent`, `InputImageContent`, `InputTextContent`,
`OutputTextContent`, and `RefusalContent`) sharing the same canonical source
as stable Responses; they remain alternate rather than duplicate direct
counts. The Data exact catalog likewise maps all sixty indexed Data names:
49 distinct declaration-backed primary mappings and 11 names sharing an exact
record, genuine upstream alias or typed container. No structurally shared model
is duplicated merely to inflate the count.

## Complete index reconciliation, not a parity claim

| Non-overlapping alternate category | Indexed names |
| --- | ---: |
| Media named or tagged-variant/binary representations | 18 |
| Data shared exact native model or container aliases | 11 |
| Conversations genuine canonical re-exports | 5 |
| Common genuine shared wire aliases | 2 |
| **Total alternate representations** | **36** |

Thus **1,216 direct + 36 alternate = 1,252 reconciled indexed public names**;
**zero indexed names remain unreconciled by this audit**. A direct native
mapping is not necessarily a semantic replacement for a Python model, and
an alternate mapping can represent an intentional shared type, open domain,
binary response, alias or union variant instead of a one-to-one declaration.
Neither category proves every field or behavioral guarantee.

The separate route and helper ledgers identify named implementations for
429/429 pinned HTTP operation references and 30/30 documented helper references.
These are source inventories with tested bindings, not guaranteed complete
behavioral equivalence. Dynamic JSON, intentionally open literals, arbitrary
metadata/schema values, recursive or structurally shared unions, exact field
presence, Python runtime/Pydantic coercion/reflection, task/event-loop and
context semantics, live TLS/provider behavior and caller tool execution remain
distinct questions. The [Common wire-shape audit](CommonShapeAudit.md) and
scoped source catalogs provide more detailed evidence; offline fixtures do
not certify provider availability or supported live behavior.

## Reproducible check

From the SDK repository:

```
python tools/CheckTypeCrosswalk.py --archive UpstreamPython.tar.gz --ref v0.17.0 --require-alternates
```

Use the public archive at the exact pin; SHA-256 must be
`8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949`.
The Python checker does not import the upstream SDK or make network requests.
It extracts the exact API-index denominator, resolves every direct and alternate
canonical import, checks public native declarations in the selected Git commit,
disallows repeated canonical direct targets, verifies alternate evidence paths
and checks that direct, alternate and unresolved sets partition the index.
`--worktree` explicitly checks a candidate source tree rather than committed
release status. `tools/CheckTypeBindings.ps1` checks the committed named
declaration inventory separately.

## Supporting catalogs

- [REST operations](OperationCoverage.json) and [SDK helpers](HelperCoverage.json)
- [Advanced canonical types](AdvancedModels.json) and [public typed shapes](AdvancedPublicShapes.json)
- [Responses variant shapes](ResponseShapeCatalog.md) and typed [environment](ResponseTypedEnvironment.json),
  [content](ResponseTypedContent.json), [tools](ResponseTypedTools.json),
  [context](ResponseTypedContext.json) and [events](ResponseTypedEvents.json)
- [Media public type crosswalk](MediaTypeBindings.json)
- [Common shared types](CommonSharedTypeBindings.json) and [strict wire types](CommonTypedAI.json)
- [Data exact public bindings](DataExactBindings.json), [source-name inventory](DataExactSourceNames.json)
  and [typed operations](DataExactOperationBindings.json)
- [Full parity matrix](Parity.md)

A complete SDK parity claim requires field-by-field validation, behavior and
supported-provider evidence, not a sum of declarations and alternate mappings.
