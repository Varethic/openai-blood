# Common AI public type coverage

This is a name-to-Blood-model crosswalk for the pinned [OpenAI Python API-index Chat exports](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/chat) and common [root exported types](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types) associated with the Chat Completions, Embeddings and Moderations endpoints. All 37 indexed Chat type names map to an explicit Blood record, tagged choice, or accessor. This mapping does **not** establish exact Pydantic model semantics, all null/omission distinctions, every nested JSON schema or live service behavior.

For the newer strict pinned schemas, including source-qualified direct bindings, exact request field presence, typed nested unions and strict prepared operations, see [CommonTypedAI.md](CommonTypedAI.md) and [CommonTypedAI.json](CommonTypedAI.json). The tables below retain the original convenience representations.

## Chat exports (37)

| Pinned Python type | Blood representation | Coverage notes |
| --- | --- | --- |
| `ChatCompletion` | `ChatCompletion` | Typed top-level and nested result. |
| `ChatCompletionAllowedToolChoiceParam` | `ChatToolChoice.Allowed` | Tagged allowed-tool selector. |
| `ChatCompletionAllowedToolsParam` | `ChatAllowedTools` | Mode typed; arbitrary tool-reference dictionaries are JSON. |
| `ChatCompletionAssistantMessageParam` | `ChatInputMessage (.Assistant)` | Optional content, audio reference, refusal, tool/legacy calls and name; role validation. |
| `ChatCompletionAudio` | `ChatCompletionAudio` | Typed audio result. |
| `ChatCompletionAudioParam` | `ChatAudioOutput, ChatVoice, ChatAudioFormat` | Named voice or voice ID and format. |
| `ChatCompletionChunk` | `ChatCompletionChunk` | Typed choices, delta/audio/logprobs, usage, moderation, metadata; dynamic deltas available through typed accessors. |
| `ChatCompletionContentPartImage` | `ChatStoredContentPart, ChatStoredImageData` | Typed stored-image decode; request uses ChatImagePart; prompt-cache breakpoint. |
| `ChatCompletionContentPartInputAudioParam` | `ChatContentPart.InputAudio / ChatInputAudioPart` | Typed format and base64 string. |
| `ChatCompletionContentPartParam` | `ChatContentPart` | Text, image, audio and file variants; refusal available for assistant roles. |
| `ChatCompletionContentPartRefusalParam` | `ChatContentPart.Refusal` | Assistant refusal content part. |
| `ChatCompletionContentPartText` | `ChatStoredContentPart / ChatTextPart` | Stored text and request text, prompt-cache breakpoint. |
| `ChatCompletionCustomToolParam` | `ChatToolDefinition.Custom / ChatCustomToolDefinition` | Text/grammar format with typed grammar syntax. |
| `ChatCompletionDeleted` | `ChatCompletionDeleted` | Typed deletion response. |
| `ChatCompletionDeveloperMessageParam` | `ChatInputMessage (.Developer)` | Text or text parts, optional name. |
| `ChatCompletionFunctionCallOptionParam` | `ChatFunctionChoice.Named` | Legacy named call choice. |
| `ChatCompletionFunctionMessageParam` | `ChatInputMessage (.Function)` | Name and nullable string content. |
| `ChatCompletionFunctionTool` | `ChatToolDefinition.Function / ChatFunctionDefinition` | Function name, description, schema and strict option. |
| `ChatCompletionMessage` | `ChatCompletionMessage` | Typed role, text/refusal, audio, citations, function/custom calls. |
| `ChatCompletionMessageCustomToolCall` | `ChatToolCall (.Custom), ChatCustomCall` | Custom call ID, name and input. |
| `ChatCompletionMessageFunctionToolCall` | `ChatToolCall (.Function), ChatFunctionCall` | Function call ID/name and JSON argument text. |
| `ChatCompletionMessageParam` | `ChatInputMessage` | All six roles, role-specific validation. |
| `ChatCompletionMessageToolCallUnion` | `ChatToolCall` | Discriminator plus typed function or custom fields. |
| `ChatCompletionModality` | `ChatModality` | Text/audio literals. |
| `ChatCompletionNamedToolChoiceCustomParam` | `ChatToolChoice.Custom` | Custom name selector. |
| `ChatCompletionNamedToolChoiceParam` | `ChatToolChoice.Function` | Function name selector. |
| `ChatCompletionPredictionContentParam` | `ChatCompletionParams.prediction / ChatContent` | Predicted string or text parts. |
| `ChatCompletionReasoningEffort` | `ChatReasoningEffort` | All pinned known effort literals. |
| `ChatCompletionRole` | `ChatRole` | All pinned role literals. |
| `ChatCompletionStoreMessage` | `ChatStoredMessage / GetContentParts` | Stored ID, message fields and typed text/image content accessor; raw content parts preserved. |
| `ChatCompletionStreamOptionsParam` | `ChatStreamOptions` | Usage and obfuscation options. |
| `ChatCompletionSystemMessageParam` | `ChatInputMessage (.System)` | Text or text parts, optional name. |
| `ChatCompletionTokenLogprob` | `ChatTokenLogprob / ChatTopLogprob` | Token, optional byte array, score and top alternatives. |
| `ChatCompletionToolChoiceOptionParam` | `ChatToolChoice` | None/auto/required/named function/custom/allowed selector. |
| `ChatCompletionToolMessageParam` | `ChatInputMessage (.Tool)` | Tool call ID and text or text parts. |
| `ChatCompletionToolUnionParam` | `ChatToolDefinition` | Function/custom union. |
| `ChatCompletionUserMessageParam` | `ChatInputMessage (.User)` | All allowed user content part variants or text, optional name. |

## Related root exports (18)

| Pinned Python type | Blood representation | Coverage notes |
| --- | --- | --- |
| `ChatModel` | `str` | Open identifier accepts new model/provider names rather than a closed literal catalog. |
| `EmbeddingModel` | `str` | Open model identifier. |
| `CreateEmbeddingResponse` | `EmbeddingResponse` | Indexed typed data, object, model, usage. |
| `Embedding` | `Embedding / EmbeddingVector` | Float and base64 wire representations; GetFloats converts LE float32. |
| `ModerationModel` | `Option<str>` | Open model identifier; optional request field. |
| `ModerationCreateResponse` | `ModerationResponse` | Typed ID, model, result array. |
| `Moderation` | `ModerationResult` | All 13 pinned indicator/score/input-type categories; old provider omission accepted. |
| `ModerationImageURLInputParam` | `ModerationContent.ImageUrl` | Typed variant accepting URL/data URL string. |
| `ModerationMultiModalInputParam` | `ModerationContent` | Typed text/image union. |
| `ModerationTextInputParam` | `ModerationContent.Text` | Typed text variant. |
| `FunctionDefinition` | `ChatFunctionDefinition` | Typed name, description, schema and strict option. |
| `FunctionParameters` | `std.json.Value` | Arbitrary JSON Schema object. |
| `Metadata` | `Map<str, str>` | String-valued metadata; shared map, count validation. |
| `CompletionUsage` | `ChatCompletionUsage, ChatCompletionTokensDetails, ChatPromptTokensDetails` | Full pinned token usage and details for Chat; legacy Completions has its own binding. |
| `ReasoningEffort` | `ChatReasoningEffort` | All pinned known effort literals used in Chat. |
| `ResponseFormatJSONObject` | `ChatResponseFormat.JsonObject` | Typed variant. |
| `ResponseFormatJSONSchema` | `ChatResponseFormat.JsonSchema / ChatJsonSchema` | Caller-supplied schema, optional strict and description. |
| `ResponseFormatText` | `ChatResponseFormat.Text` | Typed variant. |

## Endpoint request schemas and limitations

- `ChatCompletionParams` covers all named top-level pinned create fields (the streaming selector is chosen by the call). Message and tool forms are typed; arbitrary schema, tool-reference and provider-extension JSON remains dynamic. The simple `ChatCompletionRequest` remains a text-only convenience form.
- `EmbeddingRequest` covers all four input union variants, model, dimensions, format, user identifier. Explicit base64 is preserved rather than silently converted; use `GetFloats()` for numeric values.
- `ModerationRequest` covers single/batch text and typed multimodal input; every pinned result category has its own field.
- List/update/message request forms are typed; lazy page helpers preserve filters and detect cycles.
- Explicit nullable values vs omitted fields are not represented uniformly by `Option<T>`; exact raw JSON paths remain available. Unknown future fields may be discarded by typed JSON decoding. Some Python aliases become Blood variants rather than distinct exported classes. Caller-supplied JSON schemas are not automatically generated from Blood type reflection.

See [ChatAdvanced.md](ChatAdvanced.md), [ChatStreamEvents.md](ChatStreamEvents.md), [Embeddings.md](Embeddings.md), [Moderations.md](Moderations.md), [CommonPrepared.md](CommonPrepared.md), and the separate [operation inventory](OperationCoverage.json). No claim is made that these type mappings establish full behavioral parity.
