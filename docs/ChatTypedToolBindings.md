# Typed Chat function tools and continuation

`NewTypedChatFunctionBinding<T:std.Json + OpenAIJsonSchema>` binds one caller-defined
function name to a strict explicit JSON schema. `Definition()` returns a typed
`CommonTypedChatCompletionToolUnionParam` for the request. `FindCalls` and `Decode`
match only that name in a typed parsed completion and decode the arguments into
`T`. Matching calls require parsed arguments and a valid call ID; a nonmatching
function returns `None` instead of invoking arbitrary code.

`DecodeEvent` similarly accepts only a completed function-argument event and
finds the matching choice/tool index in the current stream snapshot. It verifies
that the snapshot's name, full arguments, tool kind, and ID agree before decoding.
The application must decide whether to call a tool and how to authorize, execute,
and handle side effects; nothing here executes functions automatically.

After the application obtains results, `BoundChatFunctionCall.ResultText` or
`ResultJson` creates a `ChatToolResult`. `BuildChatToolContinuation` converts the
selected assistant response to a typed request message followed by exactly one
result for each modern function or custom tool call, in the original call order.
It rejects duplicate or unknown call IDs, duplicate results, and missing results.
Use the existing request message list to send the next completion explicitly.
`ChatAssistantMessageAsInput` retains request-side assistant content, refusal,
audio ID and tool call fields, rather than passing read-only audio output back.

Deprecated `function_call` has a distinct `BuildLegacyChatFunctionContinuation`
helper using the function name and nullable content; it cannot be mixed with
modern ID-based tools. There is no automatic schema reflection, function registry,
tool dispatch, or Python context manager emulation.

See `tests/ChatTypedToolBindingTests.blood` for offline schema, typed parse,
stream completion/snapshot, continuation, validation, and actual mocked next-turn
request fixtures.
