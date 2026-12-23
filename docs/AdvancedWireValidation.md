# Strict, lossless advanced JSON validation

The ordinary generated SDK records remain useful lightweight projections and
the normal resource calls remain unchanged. This opt-in layer checks the
actual source annotation graph before projecting a typed value, while keeping
the original wire text and every raw JSON field, including future extras.

The [wire catalog](AdvancedWireSchemas.json) is generated from the pinned
OpenAI Python commit by AST inspection, not by importing or executing Python
SDK code. It covers 3,649 named advanced shapes in 6,229 deduplicated nodes,
including class and functional TypedDict inherited fields, explicit aliases, required-vs-omissible keys,
nullable types, scalar domains, literal values, maps, arrays, unions and
annotated discriminators. The graph records explicit literal defaults and
declared factory names; it does not execute a factory or silently insert
server defaults.

## Use it

Supply the catalog text from your own trusted local checkout or embedded
asset; the SDK deliberately does not fetch it or discover files itself.
The registry checks catalog format, pin and graph bounds. Use the generator's
`--check` to verify the catalog bytes against the pinned source.

```blood
let registry = AdvancedWireRegistry.New(catalogText)?
let checked = registry.Decode("AdvSharedDecisionQuestionInputPart", payload)?
let model = checked.Project<AdvSharedDecisionQuestionInputPart>()?
let part = model.Kind()?
let presence = checked.Presence([.Field { name: "type" }])
```

The registry key is the SDK's canonical Blood type name; see the
[generated shape map](AdvancedModels.json) and [additional public map](AdvancedPublicShapes.json).
`.FieldPolicy(typeName, wireField)` exposes the source-required flag,
known nullable flag and explicit default metadata for a named record.
Null and missing are distinct in `.Presence()`; `.Value()` returns a
lossless JSON DOM, and `.Original()` returns the exact supplied wire string.
Typed projection still uses Blood's codec and a caller-selected type; use the
matching type. A typed record can discard unknown keys whereas the checked
value deliberately keeps them. Do not log raw payloads or checked responses:
they can contain sensitive fields.

`AdvancedCall.CheckJsonBody(registry, typeName)` validates an already encoded
body without sending it. It is for JSON bodies, not multipart, binary, query,
or path parameters. Some canonical parameter records mix body and query
fields: choose a schema that represents the intended JSON value.
`AdvancedCall.DecodeChecked(registry, typeName)` runs the actual prepared call,
reads the response through an owned body handle up to the chosen byte budget,
always closes that handle, and checks the response before typed projection.
Transport/status errors and wire errors remain distinct.

`AdvancedWireOptions` bounds raw bytes, JSON nesting and total validation
visits, including attempted union branches. Default validation preserves extra
fields on known records; set `rejectUnknownFields: true` to reject them.
Duplicate object keys are rejected even inside unknown extras. Discriminated
unions require their source wire tag (except explicitly nullable variants).
Open string unions, such as cost quantity units, still permit future strings.
Unknown tags in closed source unions cause strict validation failure; callers
needing forward-compatible unknown event containers can instead use the
regular typed/transparent APIs.

## Scope and verification

This validates the declared **JSON annotation** contracts; it is not an
implementation of Python's Pydantic coercions, reflection, runtime validators,
all prose-only constraints, or provider behavior. JSON integers are tested
as integer tokens rather than coercing strings or decimals; an actual typed
projection may also reject an out-of-range Blood integer. Five uses of the
external multipart-only Python `FileTypes` annotation in the skill/container
parameter graph are explicitly unsupported in strict JSON validation; those
fields belong to the SDK's existing multipart helpers. No file access or
network activity is triggered by validation.

Regenerate and compare the source-derived catalog and test fixtures using the
local immutable upstream archive:

```sh
python3 tools/Advanced/RenderWireSchemas.py --source /path/to/pinned-openai-python.tar.gz --check
python3 tools/Advanced/VerifyWireSchemas.py --blood /path/to/blood
```

The second command builds a temporary native fixture package with the actual
SDK validation source and the two generated local data files. It has no
external package dependencies, reads no credentials and performs no remote
calls. The exhaustive fixture verifies 3,649 positive roots, 2,259 declared
union-arm samples, 6,086 missing-required rejections, 4,184 nullable accepts,
7,622 nonnullable rejections, both extension policies for 3,146 records, and
missing/unknown tags on 990 tagged object arms: 32,072 validation checks in
one native fixture, not 32,072 distinct SDK test functions. Additional
normal native SDK tests cover real prepared Realtime HTTP stub flows,
nullable-vs-missing/default metadata, lossless projection, malformed input,
bounded reads, unsupported file annotations and hostile validation budgets.
Sixteen generated functional TypedDict regression tests additionally check
the inherited optional nonnullable `async` bool key, preserve both true and
false values in typed encoding, and reject null and omitted required keys.
Source audit confirms every inherited field and declared required marker.
Vault credential model projections initialize the declared empty metadata map
when it is absent; explicit null remains invalid.
