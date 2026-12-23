# Explicit strict JSON Schema normalization

NormalizeStrictJsonSchema accepts a caller-provided JSON object schema and
returns a normalized value. NormalizeResponseJsonSchema is the
Responses-oriented alias; PrepareStrictResponseSchema normalizes and
validates a ResponseJsonSchemaFormat and deliberately selects strict mode.

This native implementation follows the pinned Python strict-schema
normalization algorithm for explicit JSON Schema values. It makes every
declared property required in its original order; sets
additionalProperties to false for object schemas where the field was
absent; recursively processes definitions, properties, object-valued
items, anyOf and allOf; flattens a single allOf member; strips null
defaults; and expands local object-valued references when a
reference has sibling fields. Sibling fields take precedence and the
expanded schema is normalized again. The caller's original value is
unchanged.

The optional discriminated-union normalization (enabled by default)
rewrites a nested oneOf to anyOf only when its branches reference
distinct local definitions with required, unique string const tags and
an exactly matching discriminator mapping. It first checks for custom
references, identifiers and unfamiliar schema containers; if those are
present the rewrite is skipped. Root oneOf remains unchanged.

~~~blood
let explicit = std.json.decode<std.json.Value>(
    r#"{"type":"object","properties":{"count":{"type":"integer"}}}"#
)?
let format = openai.PrepareStrictResponseSchema(
    openai.ResponseJsonSchemaFormat { name:"count_result", schema:explicit }
)?
let normalized = format.schema
~~~

Use the returned format with CreateStructuredResponse<T> or the
corresponding beta wrapper. Other API resources can consume the
normalized JSON schema through the same shared helper.

## Boundaries and safety

The function never fetches a reference, derives a schema from a Blood
type, executes a tool, or performs I/O. A pure reference is preserved
without resolution. A reference that must be expanded must resolve to
a local object path of the input schema; non-local/missing/malformed
expansion fails with SdkError.InvalidRequest. Local paths use the pinned
object-key traversal behavior. Duplicate object keys are rejected in
schema records; arbitrary instance examples/default data are not
interpreted as schemas. Existing explicit additionalProperties values
are retained, including true, as in the pinned algorithm.

ResponseSchemaLimits caps traversal depth, visited schema records,
reference expansions, cumulative expanded reference bytes, and input/
output encoded bytes; traversals may reject very large or deep schemas.
The helper is not a full JSON Schema validator, OpenAI schema-subset
validator, or automatic Pydantic/typing reflection implementation.
Caller-supplied schemas still need to match their target native type.

Native fixtures verify nested requirements, explicit additionalProperties,
reference precedence and pure references, allOf, disjoint-tag rewrite
and safety guard, input immutability, traversal bounds, and the actual
stubbed structured Responses request. No credentials or live endpoint
access is needed.
