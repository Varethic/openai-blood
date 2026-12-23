# Responses structured output and function arguments

These helpers model the pinned stable/beta Responses text-format and parsing
behavior without requiring Python reflection.

## Supply a schema and parse a native Blood type

Define a native type that derives the standard JSON trait and explicitly supply
a JSON Schema for that type.

~~~blood
@derive(std.Json)
struct CountResult {
    pub count: u64
}

let schema = std.json.decode<std.json.Value>(r#"{"type":"object","properties":{"count":{"type":"integer"}},"required":["count"],"additionalProperties":false}"#)?
let format = openai.ResponseJsonSchemaFormat { name: "count_result", schema }
let params = openai.ResponseCreateParams {
    model: .Some("your-model"),
    input: .Some(std.json.Value.Str { value: "Return a count." }),
}
let result = openai.CreateStructuredResponse<CountResult>(config, params, format)?
for part in result.parsedText {
    let count = part.value.count
    // Use the parsed count.
}
~~~

The helper sets the request's text configuration; it does not mutate the
original parameters. For Beta Responses use
CreateBetaStructuredResponse, supplying BetaResponseCreateParams and any
explicitly selected beta features.

ResponseJsonSchemaFormat defaults strict to true, with optional description.
EncodeResponseJsonSchemaFormat validates the format discriminator, name
(1–64 ASCII letters, digits, underscores or dashes), and object-valued schema.
It does not validate the entire JSON Schema vocabulary or match a schema to a
Blood type. The caller supplies the schema; the server enforces its supported
strict subset.

ResponseTextOptions also supports Plain, JsonObject and JsonSchema formats and
optional low/medium/high verbosity. EncodeResponseTextOptions produces the
request's wire text object. Use it with ResponseCreateParams.text, raw or
prepared request methods if different request options are needed.

## Parse an existing or streamed response

ParseStructuredResponse<T> and ParseRawResponseTextParts<T> inspect existing
raw JSON responses. Each output_text content part of a final-answer message is
decoded independently; message phases other than final_answer are not parsed
(including future phases). A missing or null phase uses legacy parsing.
The parsed entries carry output/content indices and original text. The full raw response,
including refusals and unknown output variants, remains intact in
StructuredResponseResult.raw. No parsed parts is a valid result when no
eligible text exists; incompatible JSON fails with SdkError.InvalidResponse.
GetRawResponseOutputText separately concatenates all output_text parts,
including commentary, without JSON decoding.

For streaming, collect with CollectResponseStream or CollectResponseEvents,
then call the accumulator's ParseStructuredFinal<T>() after a terminal
response. It parses the server's final response snapshot, not partial deltas.

## Function tools and arguments

EncodeResponseFunctionTool validates and encodes the typed
ResponseToolParamShapeFunctionToolParam. Supply the schema explicitly as
parameters; strict and parameters retain their required nullable wire fields.
Use the returned JSON value in ResponseCreateParams.tools.

ParseResponseFunctionCall<T> decodes the arguments of an individual
function_call output item for an explicitly named function. Pass the exact
namespace if one is present, including a deferred tool's self-namespace.
FindParsedResponseFunctionCalls<T> visits matches in response output order,
skipping unrelated calls. A result contains both the typed call metadata and
the decoded native arguments, including callId for later function-call output.
These functions parse only: they do not invoke a tool or decide whether its
arguments are authorized. Malformed arguments, wrong discriminators, or
mismatched single-call names/namespaces fail with SdkError.InvalidResponse.

## Scope

The schema, text, typed argument and phase handling is fixture-tested offline
through the real stable/beta HTTP entry points and streaming accumulator.
Python/Pydantic automatic schema generation, recursive schema normalization,
automatic matching to registered input tool classes, per-delta structured
parsing, context managers and asynchronous iteration are not reproduced.
The explicit helpers provide native JSON decoding, not exhaustive schema or
application-level validation. Use the raw response operations for full payload
control, and inspect terminal state before treating partial responses as final
business results.
