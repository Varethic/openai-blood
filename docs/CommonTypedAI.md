# Strict Common AI wire types

The existing convenient Chat, Embeddings, Moderations and Models APIs remain
compatible. The additive `CommonTyped...` types offer a stricter representation
of the [pinned Python SDK schemas](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types).
They are not a claim of Python runtime or live-provider parity.

[CommonTypedAI.json](CommonTypedAI.json) records 46 previously alternate
module-qualified public types with direct named Blood bindings, seven additional
route-specific request models and 272 newly generated wire declarations. It
records each typed field's original wire key, requiredness, nullable status,
request/response distinction, literal choices, and union arms, alongside the
six reused declarations. Exactly identical response/parameter metadata and
function parameter map aliases share codecs. Known model enums are reused rather
than copied into new catalogs; known model and voice string arms decode before
open provider-specific string arms. None of the selected schema annotations
required the generator's unsupported-annotation fallback; deliberately
arbitrary upstream `object`, user schemas and metadata values retain their
intended JSON/map representation.

## Typed operations

| Pinned resource | Strict prepared / convenience methods |
| --- | --- |
| Chat create | `PrepareTypedChatCompletion` / `CreateTypedChatCompletion` |
| Chat SSE | `PrepareTypedChatStream` / `StreamTypedChatCompletion`, or `StreamPreparedTypedChatCompletion` with prepared options |
| Chat retrieve | `PrepareRetrieveTypedChatCompletion` / `RetrieveTypedChatCompletion` |
| Chat update | `PrepareUpdateTypedChatCompletion` / `UpdateTypedChatCompletion` |
| Chat delete | `PrepareDeleteTypedChatCompletion` / `DeleteTypedChatCompletion` |
| Chat list | `PrepareListTypedChatCompletions` / `ListTypedChatCompletions` / `PaginateTypedChatCompletions` |
| Chat messages | `PrepareListTypedChatCompletionMessages` / `ListTypedChatCompletionMessages` / `PaginateTypedChatCompletionMessages` |
| Embeddings create | `PrepareTypedEmbedding` / `CreateTypedEmbedding` / `CreateTypedEmbeddingFloats` |
| Moderations create | `PrepareTypedModeration` / `CreateTypedModeration` |
| Models | `PrepareListTypedModels` / `ListTypedModels`, `PrepareRetrieveTypedModel` / `RetrieveTypedModel` |

Use `PreparedRequest` for raw/open/detailed responses and per-request options.
The strict embedding plan also has `Send`, `SendRaw`, `SendDetailed`, `Open`,
and `WithOptions` methods. Following the pinned embedding request parser,
omitting `encoding_format` sends base64 and normalizes each returned vector to
floats; explicitly choosing base64 preserves the string vector. The explicit
`ToTypedEmbeddingFloats` conversion returns the numeric
`CommonTypedCreateEmbeddingResponse` shape. A raw/open response is never
automatically converted.

Chat requests distinguish omitted optional fields, explicit null where allowed,
and typed values; required-nullable fields cannot be omitted. The six message
roles have separate schemas, so a developer message cannot accidentally use
user-only image content. The stream decoder provides typed nested deltas,
including tool calls, function arguments, token scores, audio, moderation and
usage; it consumes fragmented SSE incrementally and closes the body on
completion, early termination or failure. It does not execute tool calls.
The typed cursor pager follows the pinned cursor page policy: explicit
`has_more=false` stops; when it is absent, the last item's ID determines the next
cursor. Empty pages stop. Repeated cursors fail instead of looping.

The stricter moderation response requires `category_applied_input_types` and
validates the distinct text-only/mixed text-image literal domains.
Compatibility methods continue to allow certain older provider response shapes.

A simple strict request can be built with native constructors or decoded
from JSON:

```blood
let params = std.json.decode<openai.CommonTypedCompletionCreateParamsNonStreaming>(
    r#"{"model":"provider-model","messages":[{"role":"user","content":"Hello"}],"temperature":null}"#
)?
let request = openai.PrepareTypedChatCompletion(params)
// Inject the http.Client effect and provide an SdkConfig when sending.
```

## Reproducibility and limitations

The generator imports the shared AST-only `tools/GenerateTypedResponses.py`
schema reader; it does not import or execute the upstream SDK. Verify the
archive pinned in [TypeCoverage.md](TypeCoverage.md), then regenerate into an
empty directory:

```
python tools/GenerateTypedCommonAI.py --archive UpstreamPython.tar.gz --roots tools/CommonTypedRoots.json --output CommonGenerated
blood test -k CommonTyped
blood check
blood lint
```

The checked-in fixtures exercise every new generated model including its
literal choices, union arms, required keys, omission/null cases, and manual
mock interactions for the Chat operations, streaming, embedding default,
moderation restrictions and Models. Generic Python iterable consumption,
Pydantic coercion/reflection/refusal and arbitrary provider extension fields are
not identical; strict typed responses reject unknown literals that the older
open representations or raw API paths can accommodate. Untagged overlapping
wire unions choose their ordered matching arm; there is no automatic Python
callable/tool execution. No live API or provider model availability is claimed.
