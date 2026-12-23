# Additional nested Responses and Conversations shape codecs

Static top-level shapes directly read from pinned OpenAI Python public definitions at commit `3e432ed070623e8b2ea7e131d06b297ca0d36b73`. These are additive to existing item, tool, content and event catalogs. Video audio/frame/crop/size, inline audio, prompt-cache breakpoints and returned audio format have additionally typed nested records. Evolving nested class/union values remain raw JSON, so these models do not recursively validate every subtype. Required wire keys and literal type discriminators are checked. Use EncodeResponseShape to encode a typed object into dynamic request parameters.

| Pinned type | Source module | Blood model and decoder |
| --- | --- | --- |
| `ResponseContainerReference` | `responses/response_container_reference.py` | `ResponseNestedShapeResponseContainerReference`, `DecodeResponseNestedShapeResponseContainerReference` |
| `ResponseContentPartBufferAudio` | `responses/response_content_part_buffer_audio.py` | `ResponseNestedShapeResponseContentPartBufferAudio`, `DecodeResponseNestedShapeResponseContentPartBufferAudio` |
| `ResponseContentPartBufferReference` | `responses/response_content_part_buffer_reference.py` | `ResponseNestedShapeResponseContentPartBufferReference`, `DecodeResponseNestedShapeResponseContentPartBufferReference` |
| `ResponseConversationParam` | `responses/response_conversation_param.py` | `ResponseNestedShapeResponseConversationParam`, `DecodeResponseNestedShapeResponseConversationParam` |
| `ResponseLocalEnvironment` | `responses/response_local_environment.py` | `ResponseNestedShapeResponseLocalEnvironment`, `DecodeResponseNestedShapeResponseLocalEnvironment` |
| `ResponseVideoMedia` | `responses/response_video_media.py` | `ResponseNestedShapeResponseVideoMedia`, `DecodeResponseNestedShapeResponseVideoMedia` |
| `ResponseVideoMetadata` | `responses/response_video_metadata.py` | `ResponseNestedShapeResponseVideoMetadata`, `DecodeResponseNestedShapeResponseVideoMetadata` |
| `ResponseInputAudio` | `responses/response_input_audio.py` | `ResponseNestedShapeResponseInputAudio`, `DecodeResponseNestedShapeResponseInputAudio` |
| `EncodedAudioFormatParam` | `responses/response_input_audio_format.py` | `ResponseNestedShapeEncodedAudioFormatParam`, `DecodeResponseNestedShapeEncodedAudioFormatParam` |
| `RawAudioFormatParam` | `responses/response_input_audio_format.py` | `ResponseNestedShapeRawAudioFormatParam`, `DecodeResponseNestedShapeRawAudioFormatParam` |
| `BetaResponseVideoMediaInput` | `beta/beta_response_video_media_input.py` | `ResponseNestedShapeBetaResponseVideoMediaInput`, `DecodeResponseNestedShapeBetaResponseVideoMediaInput` |
| `BetaResponseVideoMetadataInput` | `beta/beta_response_video_metadata_input.py` | `ResponseNestedShapeBetaResponseVideoMetadataInput`, `DecodeResponseNestedShapeBetaResponseVideoMetadataInput` |
| `BetaResponseVideoFrameOptions` | `beta/beta_response_video_frame_options.py` | `ResponseNestedShapeBetaResponseVideoFrameOptions`, `DecodeResponseNestedShapeBetaResponseVideoFrameOptions` |
| `BetaResponseToolAudio` | `beta/beta_response_tool_audio.py` | `ResponseNestedShapeBetaResponseToolAudio`, `DecodeResponseNestedShapeBetaResponseToolAudio` |
| `BetaResponsePrompt` | `beta/beta_response_prompt.py` | `ResponseNestedShapeBetaResponsePrompt`, `DecodeResponseNestedShapeBetaResponsePrompt` |
| `BetaResponseFunctionShellCallOutputContent` | `beta/beta_response_function_shell_call_output_content.py` | `ResponseNestedShapeBetaResponseFunctionShellCallOutputContent`, `DecodeResponseNestedShapeBetaResponseFunctionShellCallOutputContent` |
| `BetaResponseComputerToolCallOutputScreenshot` | `beta/beta_response_computer_tool_call_output_screenshot.py` | `ResponseNestedShapeBetaResponseComputerToolCallOutputScreenshot`, `DecodeResponseNestedShapeBetaResponseComputerToolCallOutputScreenshot` |
| `BetaToolDefinitionEntry` | `beta/beta_tool_definition_entry.py` | `ResponseNestedShapeBetaToolDefinitionEntry`, `DecodeResponseNestedShapeBetaToolDefinitionEntry` |
| `BetaToolReferenceEntry` | `beta/beta_tool_reference_entry.py` | `ResponseNestedShapeBetaToolReferenceEntry`, `DecodeResponseNestedShapeBetaToolReferenceEntry` |
| `BetaIncrementalToolUpdate` | `beta/beta_incremental_tool_update.py` | `ResponseNestedShapeBetaIncrementalToolUpdate`, `DecodeResponseNestedShapeBetaIncrementalToolUpdate` |
| `BetaReplaceToolUpdate` | `beta/beta_replace_tool_update.py` | `ResponseNestedShapeBetaReplaceToolUpdate`, `DecodeResponseNestedShapeBetaReplaceToolUpdate` |
| `ComputerScreenshotContent` | `conversations/computer_screenshot_content.py` | `ResponseNestedShapeConversationComputerScreenshotContent`, `DecodeResponseNestedShapeConversationComputerScreenshotContent` |
| `SummaryTextContent` | `conversations/summary_text_content.py` | `ResponseNestedShapeConversationSummaryTextContent`, `DecodeResponseNestedShapeConversationSummaryTextContent` |
| `TextContent` | `conversations/text_content.py` | `ResponseNestedShapeConversationTextContent`, `DecodeResponseNestedShapeConversationTextContent` |
| `ResponseFormatTextGrammar` | `shared/response_format_text_grammar.py` | `ResponseNestedShapeResponseFormatTextGrammar`, `DecodeResponseNestedShapeResponseFormatTextGrammar` |
| `ResponseFormatTextPython` | `shared/response_format_text_python.py` | `ResponseNestedShapeResponseFormatTextPython`, `DecodeResponseNestedShapeResponseFormatTextPython` |

The fixture for each shape round trips all its top-level fields, including raw nested values, through the Blood JSON codec. These are not live API or exhaustive nested-schema tests.

## Wire-compatible aliases and variants

The following shared shapes are wire-compatible top-level representations, not separate Python class identities. Stable/beta differences in nested literals remain possible; use raw JSON for fields not validated by these records.

| Pinned reference | Blood representation |
| --- | --- |
| BetaResponseContainerReference, BetaContainerReference | ResponseNestedShapeResponseContainerReference |
| BetaResponseContentPartBufferAudio | ResponseNestedShapeResponseContentPartBufferAudio |
| BetaResponseContentPartBufferReference | ResponseNestedShapeResponseContentPartBufferReference |
| BetaResponseConversationParam | ResponseNestedShapeResponseConversationParam |
| BetaResponseLocalEnvironment | ResponseNestedShapeResponseLocalEnvironment |
| BetaResponseVideoMedia | ResponseNestedShapeResponseVideoMedia |
| BetaResponseVideoMetadata | ResponseNestedShapeResponseVideoMetadata |
| ResponseInputAudioFormat, BetaResponseInputAudioFormat | ResponseNestedShapeEncodedAudioFormatParam and ResponseNestedShapeRawAudioFormatParam (per-variant codecs) |
| BetaToolUpdate | ResponseNestedShapeBetaIncrementalToolUpdate and ResponseNestedShapeBetaReplaceToolUpdate (per-variant codecs) |
| BetaToolUpdateEntry | ResponseNestedShapeBetaToolDefinitionEntry and ResponseNestedShapeBetaToolReferenceEntry (per-variant codecs) |
