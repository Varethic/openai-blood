# Chat structured parsing and parsed streams

The typed Chat helpers are additive to the original Chat convenience APIs and
[the strict wire models](CommonTypedAI.md). They are based on the pinned
[parse helper](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/lib/_parsing/_completions.py)
and [Chat streaming event definitions](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/lib/streaming/chat/_events.py).
The API still runs through the caller's injected HTTP client.

## Parsed completions

- `ChatStrictResponseSchema` accepts an explicit object JSON Schema, a name, and
  optional description. `BuildStrictChatResponseFormat` normalizes it with
  `NormalizeStrictJsonSchema` before sending the `json_schema` format and
  `strict: true`. No schema fetching or reflection occurs.
- `BuildStrictTypedChatTool` builds a strict function tool from the same
  caller-provided schema rules.
- `PrepareParsedTypedChatCompletion<T>` produces a credential-free
  `TypedChatParsePlan<T>`; send via `Send` or `SendDetailed` after optional
  `WithOptions`. `CreateParsedTypedChatCompletion<T>` is the direct convenience
  method. The exact pinned helper-method request header is set.
- `ParseTypedChatCompletion<T>` also accepts an existing strict completion and
  an explicit parse policy. Each indexed choice retains the original message,
  an optional native parsed content value, and parsed function calls. Nonempty
  refusal content suppresses content parsing. Empty/omitted content is not parsed.
  Length and content-filter finish reasons produce typed failures carrying the
  complete returned completion when available.
- For non-streaming parse, all supplied tools must be strict function tools.
  Arguments are decoded only for matching strict tool names. A successful JSON
  null argument is distinct from unparsed arguments; `DecodeArguments<T>`
  applies the caller-selected native codec. Unknown/non-strict tools are left
  unparsed, and custom calls remain in the original choice rather than being
  represented as callable parsed function arguments. No tools are executed.

The supplied schema must describe the caller's own `std.Json` decoding type
`T`. The SDK cannot infer arbitrary schemas or emulate Pydantic model creation.

## Parsed streaming

`PrepareParsedTypedChatStream<T>`, `StreamParsedTypedChatCompletion<T>`,
and their `WithLimits`/per-request-option methods supply the pinned stream
helper-method header and use incremental SSE consumption over a linear response
body. Returning false from the callback stops the stream and closes the body;
normal completion returns the final parsed completion. A caller who wants to
drain the stream can return true from every callback. The reusable
`TypedChatParsedStreamState<T>` supports `Accept`, `Snapshot` and `Finish` for
applications receiving typed chunks from another transport.

The eleven pinned event forms have explicit typed Blood counterparts:

| Python event | Blood variant |
| --- | --- |
| `chunk` | `Chunk` (typed chunk and accumulated snapshot) |
| `content.delta` | `ContentDelta` (delta, raw snapshot, partial JSON when applicable) |
| `content.done` | `ContentDone` (fully validated optional `T`) |
| `refusal.delta` | `RefusalDelta` |
| `refusal.done` | `RefusalDone` |
| `tool_calls.function.arguments.delta` | `FunctionArgumentsDelta` |
| `tool_calls.function.arguments.done` | `FunctionArgumentsDone` |
| `logprobs.content.delta` | `LogprobsContentDelta` |
| `logprobs.content.done` | `LogprobsContentDone` |
| `logprobs.refusal.delta` | `LogprobsRefusalDelta` |
| `logprobs.refusal.done` | `LogprobsRefusalDone` |

Choice and tool indices are carried explicitly. Sequential tool-index transitions
end prior content and argument sequences, and final finish reasons emit remaining
done events once. The final completion uses the strict codec rather than
returning an unvalidated partial object. Unlike non-streaming parse, streaming
accepts ordinary/custom tools but only parses arguments of matching strict
function tools. Early failures invalidate the collector. Bounded chunk count,
choice count, tool indices and accumulated typed chunk bytes are configurable.

`ParseChatPartialJson` is a bounded, independent JSON prefix reader. Completed
nested children are retained while unfinished scalar strings, numbers and
literals are omitted. It checks number grammar, escapes, duplicate object key
semantics, depth/node/byte limits and malformed separators. It returns a JSON
prefix, not a fully validated caller model. A currently complete scalar can
still receive characters in a subsequent delta; only a finished stream and the
full decoder establish the final typed result. Unlike permissive partial readers,
it rejects non-whitespace trailing garbage rather than ignoring it. It retains
native JSON numeric lexical forms instead of forcing Python numeric coercion.

## Verification and remaining distinctions

The twelve focused native fixture groups exercise incomplete and malformed JSON
prefixes, exact missing/null semantics, schema normalization, multiple choices,
refusal, finish errors, strict-vs-ordinary tools, argument decoding, tool index
switching, logprob/refusal/content done events, fragmented SSE, bounded failure,
exact helper headers and body closure/cancellation. The caller owns execution
of any tool and any later validation against application business rules.
No Python event-loop/context-manager/Pydantic reflection equivalence, automatic
callable dispatch, or live provider behavior is asserted.
