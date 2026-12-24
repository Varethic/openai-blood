# Explicit native schema composition

Blood 0.0.21 does not provide Python/Pydantic-style automatic reflection from an
arbitrary model type to JSON Schema. This package instead exposes a verified
user-implementable native trait:

```blood
namespace example

@derive(std.Json)
pub struct Answer {
    pub answer: str
    pub details: Option<str>
}

impl openai.OpenAIJsonSchema for Answer {
    fn Schema() -> std.json.Value fails { openai.SdkError } {
        openai.OpenAIJsonObject([
            openai.OpenAIJsonFieldOf<str>("answer")?,
            openai.OpenAIJsonFieldOf<Option<str>>("details")?,
        ])?
    }
}
```

`OpenAIJsonSchemaOf<T>()` obtains the caller's explicitly implemented schema;
`OpenAIStrictJsonSchemaOf<T>()` applies the [shared bounded strict schema
normalizer](ResponseStrictSchema.md). The package implements the trait for native
string, boolean, signed/unsigned integer, floating-point and JSON value types,
vectors, string-keyed maps, `Option<T>`, and the shared required-nullable wrapper.
Numeric JSON Schema types do not encode every native integer range; the
caller's native decoder still enforces its own type.

The compositional builders cover object fields/descriptions, scalar types,
arrays, dictionaries, nullable schemas, literal string enums, constants,
`anyOf`, `allOf`, explicitly local references and definitions. They reject
duplicate field/enum names, malformed non-object schemas and nonlocal
references. No network reference resolution or application tool execution is
performed. Some providers reject free-key map or other JSON Schema shapes;
native composition does not promise server acceptance.

## Typed Chat helpers

The caller-provided schema can be used directly with:

- `BuildTypedChatResponseFormat<T>`, or `BuildTypedChatFunctionTool<T>`.
- `PrepareSchemaTypedChatCompletion<T>` / `CreateSchemaTypedChatCompletion<T>`.
- `PrepareSchemaTypedChatStream<T>`, then the stream plan's public `Stream`
  or `StreamWithLimits`.

These reuse [the structured Chat parser](ChatStructuredParsing.md). The
request carries normalized strict schema data and the same native type's
`std.Json` implementation handles the returned content. A tool argument type
can use the same trait and decode from the parsed argument value; explicit
caller logic must execute the tool.

`OpenAIOptionalJsonFieldOf<T>` describes an optional field before
normalization. The pinned strict normalization makes object properties
required; use `Option<T>` in that strict object if a JSON null is permitted.
The distinction between caller-authored schema and automatic Pydantic
reflection is intentional.

The native fixture suite verifies composition and caller-defined traits in
a separate consumer package as well as mocked typed Chat requests. It uses
local fixtures and no live API credentials.
