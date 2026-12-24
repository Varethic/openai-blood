# Native Responses structured schema and registered tool arguments

The shared `OpenAIJsonSchema` trait lets an application explicitly describe
a Blood type's JSON Schema. `BuildTypedResponseSchema<T>()` and
`BuildTypedResponseFunctionTool<T>()` pass that schema through the bounded
strict-schema normalizer. There is no runtime reflection, arbitrary code
execution, implicit model generation or tool execution.

~~~blood
@derive(std.Json, Copy)
struct Answer { pub answer: i64 }

impl openai.OpenAIJsonSchema for Answer {
    fn Schema() -> std.json.Value fails { openai.SdkError } {
        std.json.decode<std.json.Value>(
            r#"{"type":"object","properties":{"answer":{"type":"integer"}}}"#
        ) ?? fail openai.SdkError.InvalidRequest
    }
}

let result = openai.CreateStructuredResponseOf<Answer>(config,
    openai.ResponseCreateParams { model: .Some("example") }, "answer")?
~~~

`PrepareStructuredResponseOf<T>()` prepares a copy without sending a
request. `CreateStructuredResponseOf<T>()` and the beta equivalents
send the explicit native schema with the existing checked route,
then decode the response's final-answer output text into the caller's
`std.Json` type. The result retains the raw response and all parsed
text parts. Commentary, refusals and other explicit non-final phases
are not parsed as the requested answer.

`CollectStructuredResponseOf<T>()` and `CollectBetaStructuredResponseOf<T>()`
reuse the strict full-response snapshot lifecycle. They parse native
text only on successfully observed completion. Local callback cancellation,
failed or incomplete responses retain an inspectable snapshot without a
fabricated parsed answer. The strict snapshot models message and function
lifecycle; use the raw event APIs for future media, beta agent-specific and
other event behavior not reconstructed by it.

`ResponseSnapshotState.ParsePartialText()` and `.ParsePartialArguments()`
reuse the shared bounded partial JSON parser for a selected final-answer
part or matching function name/namespace. A result is a JSON prefix with
its own completeness flag, not a native final type and not an execution
instruction. An unknown item or nonmatching selection gives no parsed
prefix. Invalid or oversized JSON is reported via the parser's existing
error contract.

## Explicit registered-tool lookup

The pinned Python Responses parsing helper selects input functions by
name and namespace. A matching namespace tool owns its nested function
names; if that namespace is present but no matching nested function
exists, the lookup does not fall back. When a deferred top-level
function reports its own name as its namespace and there is no matching
namespace definition, the top-level function can match. First matching
registered input definition wins.

`ParseRegisteredResponseToolArguments()` returns each function call's
output index, call ID, name, namespace, exact raw argument text and
raw item, along with a parsed JSON value only when the matching input
function is registered as strict. Unknown and non-strict functions
retain their raw argument text; malformed strict JSON is an error.
`ParseRegisteredResponseFunctionCall<T>()` additionally requires an
explicit matching function identity and decodes into the selected Blood
type. `ParseStructuredResponseWithTools<T>()`,
`CreateStructuredResponseWithToolsOf<T>()` and
`ResponseSnapshotState.ParseFinalWithTools<T>()` expose final typed text
alongside these registered function argument results. These APIs never
invoke a function or perform a tool action.

## Verification

On Blood 0.0.21, four fresh schema-helper tests cover strict schema and
function tool construction, actual stable and beta stub requests,
phase-aware partial JSON, and terminal reconstruction from fragmented
SSE. Three fresh registered-tool tests cover namespace and deferred name
selection, strict-only argument decoding, malformed strict arguments and
actual stub HTTP. All seven passed native execution, reduced check and
lint with no warnings or errors. A separate Path-dependent consumer
passed three fresh native tests for the public schema, managed stream and
snapshot APIs. No live API, native TLS or automatic Pydantic reflection
is claimed.
