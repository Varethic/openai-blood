# Responses and Conversations item/tool shape catalog

These static views cover top-level schema fields for the public pinned item, content,
and tool unions. They use the original upstream class names in the mapping below
and Blood-specific globally unique shape names. Repeated class definitions are shared
rather than emitted twice. Nested unions remain JSON values; this is not deep schema
validation or automatic tool execution. One synthetic native fixture per unique shape
checks its complete top-level codec round trip. Literal wire discriminators are checked
where the pinned variant declares one and required keys are present (including required
nullable parameters). Reserved Python field aliases are mapped to their wire names.
Other literal options remain strings; callers
can inspect the original raw JSON for additional fields. Parameter variants preserve
omission via optional fields. The SDK does not emulate Python Pydantic inheritance.

Regenerate into a new directory with the optional stdlib-only developer script:

~~~sh
python tools/GenerateResponseShapes.py /path/to/openai-python-pinned.tar.gz /path/to/new-output
~~~

The generator does not run at build time and never installs Python dependencies or
executes upstream package code. Compare its output before incorporating a new pin.

Source: [pinned public SDK types](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types).


## ResponseOutputItem

Source: `responses/response_output_item.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `ResponseOutputMessage` | `ResponseOutputShapeOutputMessage`, `DecodeResponseOutputShapeOutputMessage` |
| `ResponseFileSearchToolCall` | `ResponseOutputShapeFileSearchToolCall`, `DecodeResponseOutputShapeFileSearchToolCall` |
| `ResponseFunctionToolCall` | `ResponseOutputShapeFunctionToolCall`, `DecodeResponseOutputShapeFunctionToolCall` |
| `ResponseFunctionToolCallOutputItem` | `ResponseOutputShapeFunctionToolCallOutputItem`, `DecodeResponseOutputShapeFunctionToolCallOutputItem` |
| `ResponseFunctionWebSearch` | `ResponseOutputShapeFunctionWebSearch`, `DecodeResponseOutputShapeFunctionWebSearch` |
| `ResponseComputerToolCall` | `ResponseOutputShapeComputerToolCall`, `DecodeResponseOutputShapeComputerToolCall` |
| `ResponseComputerToolCallOutputItem` | `ResponseOutputShapeComputerToolCallOutputItem`, `DecodeResponseOutputShapeComputerToolCallOutputItem` |
| `ResponseReasoningItem` | `ResponseOutputShapeReasoningItem`, `DecodeResponseOutputShapeReasoningItem` |
| `ResponseReasoningDeadline` | `ResponseOutputShapeReasoningDeadline`, `DecodeResponseOutputShapeReasoningDeadline` |
| `ResponseCurrentTimeReminder` | `ResponseOutputShapeCurrentTimeReminder`, `DecodeResponseOutputShapeCurrentTimeReminder` |
| `ResponseClockCall` | `ResponseOutputShapeClockCall`, `DecodeResponseOutputShapeClockCall` |
| `ResponseClockCallOutput` | `ResponseOutputShapeClockCallOutput`, `DecodeResponseOutputShapeClockCallOutput` |
| `Program` | `ResponseOutputShapeProgram`, `DecodeResponseOutputShapeProgram` |
| `ProgramOutput` | `ResponseOutputShapeProgramOutput`, `DecodeResponseOutputShapeProgramOutput` |
| `ResponseToolSearchCall` | `ResponseOutputShapeToolSearchCall`, `DecodeResponseOutputShapeToolSearchCall` |
| `ResponseToolSearchOutputItem` | `ResponseOutputShapeToolSearchOutputItem`, `DecodeResponseOutputShapeToolSearchOutputItem` |
| `AdditionalTools` | `ResponseOutputShapeAdditionalTools`, `DecodeResponseOutputShapeAdditionalTools` |
| `ResponseCompactionItem` | `ResponseOutputShapeCompactionItem`, `DecodeResponseOutputShapeCompactionItem` |
| `ImageGenerationCall` | `ResponseOutputShapeImageGenerationCall`, `DecodeResponseOutputShapeImageGenerationCall` |
| `ResponseCodeInterpreterToolCall` | `ResponseOutputShapeCodeInterpreterToolCall`, `DecodeResponseOutputShapeCodeInterpreterToolCall` |
| `LocalShellCall` | `ResponseOutputShapeLocalShellCall`, `DecodeResponseOutputShapeLocalShellCall` |
| `LocalShellCallOutput` | `ResponseOutputShapeLocalShellCallOutput`, `DecodeResponseOutputShapeLocalShellCallOutput` |
| `ResponseFunctionShellToolCall` | `ResponseOutputShapeFunctionShellToolCall`, `DecodeResponseOutputShapeFunctionShellToolCall` |
| `ResponseFunctionShellToolCallOutput` | `ResponseOutputShapeFunctionShellToolCallOutput`, `DecodeResponseOutputShapeFunctionShellToolCallOutput` |
| `ResponseApplyPatchToolCall` | `ResponseOutputShapeApplyPatchToolCall`, `DecodeResponseOutputShapeApplyPatchToolCall` |
| `ResponseApplyPatchToolCallOutput` | `ResponseOutputShapeApplyPatchToolCallOutput`, `DecodeResponseOutputShapeApplyPatchToolCallOutput` |
| `McpCall` | `ResponseOutputShapeMcpCall`, `DecodeResponseOutputShapeMcpCall` |
| `McpListTools` | `ResponseOutputShapeMcpListTools`, `DecodeResponseOutputShapeMcpListTools` |
| `McpApprovalRequest` | `ResponseOutputShapeMcpApprovalRequest`, `DecodeResponseOutputShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `ResponseOutputShapeMcpApprovalResponse`, `DecodeResponseOutputShapeMcpApprovalResponse` |
| `ResponseCustomToolCall` | `ResponseOutputShapeCustomToolCall`, `DecodeResponseOutputShapeCustomToolCall` |
| `ResponseCustomToolCallOutputItem` | `ResponseOutputShapeCustomToolCallOutputItem`, `DecodeResponseOutputShapeCustomToolCallOutputItem` |
| `ResponseVideoMetadataCall` | `ResponseOutputShapeVideoMetadataCall`, `DecodeResponseOutputShapeVideoMetadataCall` |
| `ResponseVideoMetadataCallOutput` | `ResponseOutputShapeVideoMetadataCallOutput`, `DecodeResponseOutputShapeVideoMetadataCallOutput` |
| `ResponseVideoReadCall` | `ResponseOutputShapeVideoReadCall`, `DecodeResponseOutputShapeVideoReadCall` |
| `ResponseVideoReadCallOutput` | `ResponseOutputShapeVideoReadCallOutput`, `DecodeResponseOutputShapeVideoReadCallOutput` |
| `ResponseConfigurationUpdateItem` | `ResponseOutputShapeConfigurationUpdateItem`, `DecodeResponseOutputShapeConfigurationUpdateItem` |

## ResponseInputItem

Source: `responses/response_input_item.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `EasyInputMessage` | `ResponseInputShapeEasyInputMessage`, `DecodeResponseInputShapeEasyInputMessage` |
| `Message` | `ResponseInputShapeMessage`, `DecodeResponseInputShapeMessage` |
| `ResponseOutputMessage` | `ResponseOutputShapeOutputMessage`, `DecodeResponseOutputShapeOutputMessage` |
| `ResponseFileSearchToolCall` | `ResponseOutputShapeFileSearchToolCall`, `DecodeResponseOutputShapeFileSearchToolCall` |
| `ResponseComputerToolCall` | `ResponseOutputShapeComputerToolCall`, `DecodeResponseOutputShapeComputerToolCall` |
| `ComputerCallOutput` | `ResponseInputShapeComputerCallOutput`, `DecodeResponseInputShapeComputerCallOutput` |
| `ResponseFunctionWebSearch` | `ResponseOutputShapeFunctionWebSearch`, `DecodeResponseOutputShapeFunctionWebSearch` |
| `ResponseFunctionToolCall` | `ResponseOutputShapeFunctionToolCall`, `DecodeResponseOutputShapeFunctionToolCall` |
| `FunctionCallOutput` | `ResponseInputShapeFunctionCallOutput`, `DecodeResponseInputShapeFunctionCallOutput` |
| `ToolSearchCall` | `ResponseInputShapeToolSearchCall`, `DecodeResponseInputShapeToolSearchCall` |
| `ResponseToolSearchOutputItemParam` | `ResponseInputShapeToolSearchOutputItemParam`, `DecodeResponseInputShapeToolSearchOutputItemParam` |
| `AdditionalTools` | `ResponseInputShapeAdditionalTools`, `DecodeResponseInputShapeAdditionalTools` |
| `ResponseConfigurationUpdateItemParam` | `ResponseInputShapeConfigurationUpdateItemParam`, `DecodeResponseInputShapeConfigurationUpdateItemParam` |
| `ResponseReasoningItem` | `ResponseOutputShapeReasoningItem`, `DecodeResponseOutputShapeReasoningItem` |
| `ResponseReasoningDeadlineParam` | `ResponseInputShapeReasoningDeadlineParam`, `DecodeResponseInputShapeReasoningDeadlineParam` |
| `ResponseCurrentTimeReminderParam` | `ResponseInputShapeCurrentTimeReminderParam`, `DecodeResponseInputShapeCurrentTimeReminderParam` |
| `ResponseClockCallParam` | `ResponseInputShapeClockCallParam`, `DecodeResponseInputShapeClockCallParam` |
| `ResponseClockCallOutputParam` | `ResponseInputShapeClockCallOutputParam`, `DecodeResponseInputShapeClockCallOutputParam` |
| `ResponseCompactionItemParam` | `ResponseInputShapeCompactionItemParam`, `DecodeResponseInputShapeCompactionItemParam` |
| `ImageGenerationCall` | `ResponseInputShapeImageGenerationCall`, `DecodeResponseInputShapeImageGenerationCall` |
| `ResponseCodeInterpreterToolCall` | `ResponseOutputShapeCodeInterpreterToolCall`, `DecodeResponseOutputShapeCodeInterpreterToolCall` |
| `LocalShellCall` | `ResponseInputShapeLocalShellCall`, `DecodeResponseInputShapeLocalShellCall` |
| `LocalShellCallOutput` | `ResponseInputShapeLocalShellCallOutput`, `DecodeResponseInputShapeLocalShellCallOutput` |
| `ShellCall` | `ResponseInputShapeShellCall`, `DecodeResponseInputShapeShellCall` |
| `ShellCallOutput` | `ResponseInputShapeShellCallOutput`, `DecodeResponseInputShapeShellCallOutput` |
| `ApplyPatchCall` | `ResponseInputShapeApplyPatchCall`, `DecodeResponseInputShapeApplyPatchCall` |
| `ApplyPatchCallOutput` | `ResponseInputShapeApplyPatchCallOutput`, `DecodeResponseInputShapeApplyPatchCallOutput` |
| `McpListTools` | `ResponseInputShapeMcpListTools`, `DecodeResponseInputShapeMcpListTools` |
| `McpApprovalRequest` | `ResponseInputShapeMcpApprovalRequest`, `DecodeResponseInputShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `ResponseInputShapeMcpApprovalResponse`, `DecodeResponseInputShapeMcpApprovalResponse` |
| `McpCall` | `ResponseInputShapeMcpCall`, `DecodeResponseInputShapeMcpCall` |
| `ResponseCustomToolCallOutput` | `ResponseInputShapeCustomToolCallOutput`, `DecodeResponseInputShapeCustomToolCallOutput` |
| `ResponseCustomToolCall` | `ResponseOutputShapeCustomToolCall`, `DecodeResponseOutputShapeCustomToolCall` |
| `CompactionTrigger` | `ResponseInputShapeCompactionTrigger`, `DecodeResponseInputShapeCompactionTrigger` |
| `ItemReference` | `ResponseInputShapeItemReference`, `DecodeResponseInputShapeItemReference` |
| `Program` | `ResponseInputShapeProgram`, `DecodeResponseInputShapeProgram` |
| `ProgramOutput` | `ResponseInputShapeProgramOutput`, `DecodeResponseInputShapeProgramOutput` |
| `ResponseMediaUserMessage` | `ResponseInputShapeMediaUserMessage`, `DecodeResponseInputShapeMediaUserMessage` |
| `ResponsesCustomToolCallOutputItemParam` | `ResponseInputShapesCustomToolCallOutputItemParam`, `DecodeResponseInputShapesCustomToolCallOutputItemParam` |
| `ResponseVideoMetadataCallInput` | `ResponseInputShapeVideoMetadataCallInput`, `DecodeResponseInputShapeVideoMetadataCallInput` |
| `ResponseVideoReadCallInput` | `ResponseInputShapeVideoReadCallInput`, `DecodeResponseInputShapeVideoReadCallInput` |
| `ResponseVideoMetadataCallOutputInput` | `ResponseInputShapeVideoMetadataCallOutputInput`, `DecodeResponseInputShapeVideoMetadataCallOutputInput` |
| `ResponseVideoReadCallOutputInput` | `ResponseInputShapeVideoReadCallOutputInput`, `DecodeResponseInputShapeVideoReadCallOutputInput` |

## ResponseItem

Source: `responses/response_item.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `ResponseInputMessageItem` | `ResponseItemShapeInputMessageItem`, `DecodeResponseItemShapeInputMessageItem` |
| `ResponseOutputMessage` | `ResponseOutputShapeOutputMessage`, `DecodeResponseOutputShapeOutputMessage` |
| `ResponseFileSearchToolCall` | `ResponseOutputShapeFileSearchToolCall`, `DecodeResponseOutputShapeFileSearchToolCall` |
| `ResponseComputerToolCall` | `ResponseOutputShapeComputerToolCall`, `DecodeResponseOutputShapeComputerToolCall` |
| `ResponseComputerToolCallOutputItem` | `ResponseOutputShapeComputerToolCallOutputItem`, `DecodeResponseOutputShapeComputerToolCallOutputItem` |
| `ResponseFunctionWebSearch` | `ResponseOutputShapeFunctionWebSearch`, `DecodeResponseOutputShapeFunctionWebSearch` |
| `ResponseFunctionToolCallItem` | `ResponseItemShapeFunctionToolCallItem`, `DecodeResponseItemShapeFunctionToolCallItem` |
| `ResponseFunctionToolCallOutputItem` | `ResponseOutputShapeFunctionToolCallOutputItem`, `DecodeResponseOutputShapeFunctionToolCallOutputItem` |
| `ResponseToolSearchCall` | `ResponseOutputShapeToolSearchCall`, `DecodeResponseOutputShapeToolSearchCall` |
| `ResponseToolSearchOutputItem` | `ResponseOutputShapeToolSearchOutputItem`, `DecodeResponseOutputShapeToolSearchOutputItem` |
| `AdditionalTools` | `ResponseItemShapeAdditionalTools`, `DecodeResponseItemShapeAdditionalTools` |
| `ResponseConfigurationUpdateItem` | `ResponseOutputShapeConfigurationUpdateItem`, `DecodeResponseOutputShapeConfigurationUpdateItem` |
| `ResponseReasoningItem` | `ResponseOutputShapeReasoningItem`, `DecodeResponseOutputShapeReasoningItem` |
| `ResponseReasoningDeadline` | `ResponseOutputShapeReasoningDeadline`, `DecodeResponseOutputShapeReasoningDeadline` |
| `ResponseCurrentTimeReminder` | `ResponseOutputShapeCurrentTimeReminder`, `DecodeResponseOutputShapeCurrentTimeReminder` |
| `ResponseClockCall` | `ResponseOutputShapeClockCall`, `DecodeResponseOutputShapeClockCall` |
| `ResponseClockCallOutput` | `ResponseOutputShapeClockCallOutput`, `DecodeResponseOutputShapeClockCallOutput` |
| `Program` | `ResponseItemShapeProgram`, `DecodeResponseItemShapeProgram` |
| `ProgramOutput` | `ResponseItemShapeProgramOutput`, `DecodeResponseItemShapeProgramOutput` |
| `ResponseCompactionItem` | `ResponseOutputShapeCompactionItem`, `DecodeResponseOutputShapeCompactionItem` |
| `ImageGenerationCall` | `ResponseItemShapeImageGenerationCall`, `DecodeResponseItemShapeImageGenerationCall` |
| `ResponseCodeInterpreterToolCall` | `ResponseOutputShapeCodeInterpreterToolCall`, `DecodeResponseOutputShapeCodeInterpreterToolCall` |
| `LocalShellCall` | `ResponseItemShapeLocalShellCall`, `DecodeResponseItemShapeLocalShellCall` |
| `LocalShellCallOutput` | `ResponseItemShapeLocalShellCallOutput`, `DecodeResponseItemShapeLocalShellCallOutput` |
| `ResponseFunctionShellToolCall` | `ResponseOutputShapeFunctionShellToolCall`, `DecodeResponseOutputShapeFunctionShellToolCall` |
| `ResponseFunctionShellToolCallOutput` | `ResponseOutputShapeFunctionShellToolCallOutput`, `DecodeResponseOutputShapeFunctionShellToolCallOutput` |
| `ResponseApplyPatchToolCall` | `ResponseOutputShapeApplyPatchToolCall`, `DecodeResponseOutputShapeApplyPatchToolCall` |
| `ResponseApplyPatchToolCallOutput` | `ResponseOutputShapeApplyPatchToolCallOutput`, `DecodeResponseOutputShapeApplyPatchToolCallOutput` |
| `McpListTools` | `ResponseItemShapeMcpListTools`, `DecodeResponseItemShapeMcpListTools` |
| `McpApprovalRequest` | `ResponseItemShapeMcpApprovalRequest`, `DecodeResponseItemShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `ResponseItemShapeMcpApprovalResponse`, `DecodeResponseItemShapeMcpApprovalResponse` |
| `McpCall` | `ResponseItemShapeMcpCall`, `DecodeResponseItemShapeMcpCall` |
| `ResponseCustomToolCallItem` | `ResponseItemShapeCustomToolCallItem`, `DecodeResponseItemShapeCustomToolCallItem` |
| `ResponseCustomToolCallOutputItem` | `ResponseOutputShapeCustomToolCallOutputItem`, `DecodeResponseOutputShapeCustomToolCallOutputItem` |
| `ResponseVideoMetadataCall` | `ResponseOutputShapeVideoMetadataCall`, `DecodeResponseOutputShapeVideoMetadataCall` |
| `ResponseVideoReadCall` | `ResponseOutputShapeVideoReadCall`, `DecodeResponseOutputShapeVideoReadCall` |
| `ResponseVideoMetadataCallOutput` | `ResponseOutputShapeVideoMetadataCallOutput`, `DecodeResponseOutputShapeVideoMetadataCallOutput` |
| `ResponseVideoReadCallOutput` | `ResponseOutputShapeVideoReadCallOutput`, `DecodeResponseOutputShapeVideoReadCallOutput` |

## ResponseInputItemParam

Source: `responses/response_input_item_param.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `EasyInputMessageParam` | `ResponseInputParamShapeEasyInputMessageParam`, `DecodeResponseInputParamShapeEasyInputMessageParam` |
| `Message` | `ResponseInputParamShapeMessage`, `DecodeResponseInputParamShapeMessage` |
| `ResponseOutputMessageParam` | `ResponseInputParamShapeOutputMessageParam`, `DecodeResponseInputParamShapeOutputMessageParam` |
| `ResponseFileSearchToolCallParam` | `ResponseInputParamShapeFileSearchToolCallParam`, `DecodeResponseInputParamShapeFileSearchToolCallParam` |
| `ResponseComputerToolCallParam` | `ResponseInputParamShapeComputerToolCallParam`, `DecodeResponseInputParamShapeComputerToolCallParam` |
| `ComputerCallOutput` | `ResponseInputParamShapeComputerCallOutput`, `DecodeResponseInputParamShapeComputerCallOutput` |
| `ResponseFunctionWebSearchParam` | `ResponseInputParamShapeFunctionWebSearchParam`, `DecodeResponseInputParamShapeFunctionWebSearchParam` |
| `ResponseFunctionToolCallParam` | `ResponseInputParamShapeFunctionToolCallParam`, `DecodeResponseInputParamShapeFunctionToolCallParam` |
| `FunctionCallOutput` | `ResponseInputParamShapeFunctionCallOutput`, `DecodeResponseInputParamShapeFunctionCallOutput` |
| `ToolSearchCall` | `ResponseInputParamShapeToolSearchCall`, `DecodeResponseInputParamShapeToolSearchCall` |
| `ResponseToolSearchOutputItemParamParam` | `ResponseInputParamShapeToolSearchOutputItemParamParam`, `DecodeResponseInputParamShapeToolSearchOutputItemParamParam` |
| `AdditionalTools` | `ResponseInputParamShapeAdditionalTools`, `DecodeResponseInputParamShapeAdditionalTools` |
| `ResponseConfigurationUpdateItemParamParam` | `ResponseInputParamShapeConfigurationUpdateItemParamParam`, `DecodeResponseInputParamShapeConfigurationUpdateItemParamParam` |
| `ResponseReasoningItemParam` | `ResponseInputParamShapeReasoningItemParam`, `DecodeResponseInputParamShapeReasoningItemParam` |
| `ResponseReasoningDeadlineParamParam` | `ResponseInputParamShapeReasoningDeadlineParamParam`, `DecodeResponseInputParamShapeReasoningDeadlineParamParam` |
| `ResponseCurrentTimeReminderParamParam` | `ResponseInputParamShapeCurrentTimeReminderParamParam`, `DecodeResponseInputParamShapeCurrentTimeReminderParamParam` |
| `ResponseClockCallParamParam` | `ResponseInputParamShapeClockCallParamParam`, `DecodeResponseInputParamShapeClockCallParamParam` |
| `ResponseClockCallOutputParamParam` | `ResponseInputParamShapeClockCallOutputParamParam`, `DecodeResponseInputParamShapeClockCallOutputParamParam` |
| `ResponseCompactionItemParamParam` | `ResponseInputParamShapeCompactionItemParamParam`, `DecodeResponseInputParamShapeCompactionItemParamParam` |
| `ImageGenerationCall` | `ResponseInputParamShapeImageGenerationCall`, `DecodeResponseInputParamShapeImageGenerationCall` |
| `ResponseCodeInterpreterToolCallParam` | `ResponseInputParamShapeCodeInterpreterToolCallParam`, `DecodeResponseInputParamShapeCodeInterpreterToolCallParam` |
| `LocalShellCall` | `ResponseInputParamShapeLocalShellCall`, `DecodeResponseInputParamShapeLocalShellCall` |
| `LocalShellCallOutput` | `ResponseInputParamShapeLocalShellCallOutput`, `DecodeResponseInputParamShapeLocalShellCallOutput` |
| `ShellCall` | `ResponseInputParamShapeShellCall`, `DecodeResponseInputParamShapeShellCall` |
| `ShellCallOutput` | `ResponseInputParamShapeShellCallOutput`, `DecodeResponseInputParamShapeShellCallOutput` |
| `ApplyPatchCall` | `ResponseInputParamShapeApplyPatchCall`, `DecodeResponseInputParamShapeApplyPatchCall` |
| `ApplyPatchCallOutput` | `ResponseInputParamShapeApplyPatchCallOutput`, `DecodeResponseInputParamShapeApplyPatchCallOutput` |
| `McpListTools` | `ResponseInputParamShapeMcpListTools`, `DecodeResponseInputParamShapeMcpListTools` |
| `McpApprovalRequest` | `ResponseInputParamShapeMcpApprovalRequest`, `DecodeResponseInputParamShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `ResponseInputParamShapeMcpApprovalResponse`, `DecodeResponseInputParamShapeMcpApprovalResponse` |
| `McpCall` | `ResponseInputParamShapeMcpCall`, `DecodeResponseInputParamShapeMcpCall` |
| `ResponseCustomToolCallOutputParam` | `ResponseInputParamShapeCustomToolCallOutputParam`, `DecodeResponseInputParamShapeCustomToolCallOutputParam` |
| `ResponseCustomToolCallParam` | `ResponseInputParamShapeCustomToolCallParam`, `DecodeResponseInputParamShapeCustomToolCallParam` |
| `CompactionTrigger` | `ResponseInputParamShapeCompactionTrigger`, `DecodeResponseInputParamShapeCompactionTrigger` |
| `ItemReference` | `ResponseInputParamShapeItemReference`, `DecodeResponseInputParamShapeItemReference` |
| `Program` | `ResponseInputParamShapeProgram`, `DecodeResponseInputParamShapeProgram` |
| `ProgramOutput` | `ResponseInputParamShapeProgramOutput`, `DecodeResponseInputParamShapeProgramOutput` |
| `ResponseMediaUserMessageParam` | `ResponseInputParamShapeMediaUserMessageParam`, `DecodeResponseInputParamShapeMediaUserMessageParam` |
| `ResponsesCustomToolCallOutputItemParam` | `ResponseInputParamShapesCustomToolCallOutputItemParam`, `DecodeResponseInputParamShapesCustomToolCallOutputItemParam` |
| `ResponseVideoMetadataCallInputParam` | `ResponseInputParamShapeVideoMetadataCallInputParam`, `DecodeResponseInputParamShapeVideoMetadataCallInputParam` |
| `ResponseVideoReadCallInputParam` | `ResponseInputParamShapeVideoReadCallInputParam`, `DecodeResponseInputParamShapeVideoReadCallInputParam` |
| `ResponseVideoMetadataCallOutputInputParam` | `ResponseInputParamShapeVideoMetadataCallOutputInputParam`, `DecodeResponseInputParamShapeVideoMetadataCallOutputInputParam` |
| `ResponseVideoReadCallOutputInputParam` | `ResponseInputParamShapeVideoReadCallOutputInputParam`, `DecodeResponseInputParamShapeVideoReadCallOutputInputParam` |

## Tool

Source: `responses/tool.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `FunctionTool` | `ResponseToolShapeFunctionTool`, `DecodeResponseToolShapeFunctionTool` |
| `FileSearchTool` | `ResponseToolShapeFileSearchTool`, `DecodeResponseToolShapeFileSearchTool` |
| `ComputerTool` | `ResponseToolShapeComputerTool`, `DecodeResponseToolShapeComputerTool` |
| `ComputerUsePreviewTool` | `ResponseToolShapeComputerUsePreviewTool`, `DecodeResponseToolShapeComputerUsePreviewTool` |
| `WebSearchTool` | `ResponseToolShapeWebSearchTool`, `DecodeResponseToolShapeWebSearchTool` |
| `Mcp` | `ResponseToolShapeMcp`, `DecodeResponseToolShapeMcp` |
| `CodeInterpreter` | `ResponseToolShapeCodeInterpreter`, `DecodeResponseToolShapeCodeInterpreter` |
| `ClockTool` | `ResponseToolShapeClockTool`, `DecodeResponseToolShapeClockTool` |
| `ProgrammaticToolCalling` | `ResponseToolShapeProgrammaticToolCalling`, `DecodeResponseToolShapeProgrammaticToolCalling` |
| `ImageGeneration` | `ResponseToolShapeImageGeneration`, `DecodeResponseToolShapeImageGeneration` |
| `LocalShell` | `ResponseToolShapeLocalShell`, `DecodeResponseToolShapeLocalShell` |
| `FunctionShellTool` | `ResponseToolShapeFunctionShellTool`, `DecodeResponseToolShapeFunctionShellTool` |
| `CustomTool` | `ResponseToolShapeCustomTool`, `DecodeResponseToolShapeCustomTool` |
| `NamespaceTool` | `ResponseToolShapeNamespaceTool`, `DecodeResponseToolShapeNamespaceTool` |
| `ToolSearchTool` | `ResponseToolShapeToolSearchTool`, `DecodeResponseToolShapeToolSearchTool` |
| `WebSearchPreviewTool` | `ResponseToolShapeWebSearchPreviewTool`, `DecodeResponseToolShapeWebSearchPreviewTool` |
| `ApplyPatchTool` | `ResponseToolShapeApplyPatchTool`, `DecodeResponseToolShapeApplyPatchTool` |
| `ResponseVideoReadTool` | `ResponseToolShapeVideoReadTool`, `DecodeResponseToolShapeVideoReadTool` |

## ToolParam

Source: `responses/tool_param.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `FunctionToolParam` | `ResponseToolParamShapeFunctionToolParam`, `DecodeResponseToolParamShapeFunctionToolParam` |
| `FileSearchToolParam` | `ResponseToolParamShapeFileSearchToolParam`, `DecodeResponseToolParamShapeFileSearchToolParam` |
| `ComputerToolParam` | `ResponseToolParamShapeComputerToolParam`, `DecodeResponseToolParamShapeComputerToolParam` |
| `ComputerUsePreviewToolParam` | `ResponseToolParamShapeComputerUsePreviewToolParam`, `DecodeResponseToolParamShapeComputerUsePreviewToolParam` |
| `WebSearchToolParam` | `ResponseToolParamShapeWebSearchToolParam`, `DecodeResponseToolParamShapeWebSearchToolParam` |
| `Mcp` | `ResponseToolParamShapeMcp`, `DecodeResponseToolParamShapeMcp` |
| `CodeInterpreter` | `ResponseToolParamShapeCodeInterpreter`, `DecodeResponseToolParamShapeCodeInterpreter` |
| `ClockToolParam` | `ResponseToolParamShapeClockToolParam`, `DecodeResponseToolParamShapeClockToolParam` |
| `ProgrammaticToolCalling` | `ResponseToolParamShapeProgrammaticToolCalling`, `DecodeResponseToolParamShapeProgrammaticToolCalling` |
| `ImageGeneration` | `ResponseToolParamShapeImageGeneration`, `DecodeResponseToolParamShapeImageGeneration` |
| `LocalShell` | `ResponseToolParamShapeLocalShell`, `DecodeResponseToolParamShapeLocalShell` |
| `FunctionShellToolParam` | `ResponseToolParamShapeFunctionShellToolParam`, `DecodeResponseToolParamShapeFunctionShellToolParam` |
| `CustomToolParam` | `ResponseToolParamShapeCustomToolParam`, `DecodeResponseToolParamShapeCustomToolParam` |
| `NamespaceToolParam` | `ResponseToolParamShapeNamespaceToolParam`, `DecodeResponseToolParamShapeNamespaceToolParam` |
| `ToolSearchToolParam` | `ResponseToolParamShapeToolSearchToolParam`, `DecodeResponseToolParamShapeToolSearchToolParam` |
| `WebSearchPreviewToolParam` | `ResponseToolParamShapeWebSearchPreviewToolParam`, `DecodeResponseToolParamShapeWebSearchPreviewToolParam` |
| `ApplyPatchToolParam` | `ResponseToolParamShapeApplyPatchToolParam`, `DecodeResponseToolParamShapeApplyPatchToolParam` |
| `ResponseVideoReadToolParam` | `ResponseToolParamShapeVideoReadToolParam`, `DecodeResponseToolParamShapeVideoReadToolParam` |

## ResponseInputContent

Source: `responses/response_input_content.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `ResponseInputText` | `ResponseInputContentShapeInputText`, `DecodeResponseInputContentShapeInputText` |
| `ResponseInputImage` | `ResponseInputContentShapeInputImage`, `DecodeResponseInputContentShapeInputImage` |
| `ResponseInputFile` | `ResponseInputContentShapeInputFile`, `DecodeResponseInputContentShapeInputFile` |

## ResponseReturnedInputContent

Source: `responses/response_returned_input_content.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `ResponseInputText` | `ResponseInputContentShapeInputText`, `DecodeResponseInputContentShapeInputText` |
| `ResponseInputImage` | `ResponseInputContentShapeInputImage`, `DecodeResponseInputContentShapeInputImage` |
| `ResponseInputFile` | `ResponseInputContentShapeInputFile`, `DecodeResponseInputContentShapeInputFile` |
| `ResponseReturnedInputAudio` | `ReturnedResponseInputContentShapeReturnedInputAudio`, `DecodeReturnedResponseInputContentShapeReturnedInputAudio` |
| `ResponseReturnedVideoReference` | `ReturnedResponseInputContentShapeReturnedVideoReference`, `DecodeReturnedResponseInputContentShapeReturnedVideoReference` |

## Content

Source: `responses/response_output_message.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `ResponseOutputText` | `ResponseOutputContentShapeOutputText`, `DecodeResponseOutputContentShapeOutputText` |
| `ResponseOutputRefusal` | `ResponseOutputContentShapeOutputRefusal`, `DecodeResponseOutputContentShapeOutputRefusal` |

## ResponseUserInputContent

Source: `responses/response_user_input_content.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `ResponseInputTextContent` | `ResponseUserInputContentShapeInputTextContent`, `DecodeResponseUserInputContentShapeInputTextContent` |
| `ResponseInputImageContent` | `ResponseUserInputContentShapeInputImageContent`, `DecodeResponseUserInputContentShapeInputImageContent` |
| `ResponseInputFileContent` | `ResponseUserInputContentShapeInputFileContent`, `DecodeResponseUserInputContentShapeInputFileContent` |
| `ResponseInputAudioURL` | `ResponseUserInputContentShapeInputAudioURL`, `DecodeResponseUserInputContentShapeInputAudioURL` |
| `ResponseInputAudioFile` | `ResponseUserInputContentShapeInputAudioFile`, `DecodeResponseUserInputContentShapeInputAudioFile` |
| `ResponseClientVideoReference` | `ResponseUserInputContentShapeClientVideoReference`, `DecodeResponseUserInputContentShapeClientVideoReference` |
| `ResponseHostedVideoReference` | `ResponseUserInputContentShapeHostedVideoReference`, `DecodeResponseUserInputContentShapeHostedVideoReference` |

## ResponseWebsocketInputItem

Source: `responses/response_websocket_input_item.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `EasyInputMessage` | `ResponseInputShapeEasyInputMessage`, `DecodeResponseInputShapeEasyInputMessage` |
| `Message` | `ResponseInputShapeMessage`, `DecodeResponseInputShapeMessage` |
| `ResponseOutputMessage` | `ResponseOutputShapeOutputMessage`, `DecodeResponseOutputShapeOutputMessage` |
| `ResponseFileSearchToolCall` | `ResponseOutputShapeFileSearchToolCall`, `DecodeResponseOutputShapeFileSearchToolCall` |
| `ResponseComputerToolCall` | `ResponseOutputShapeComputerToolCall`, `DecodeResponseOutputShapeComputerToolCall` |
| `ComputerCallOutput` | `ResponseInputShapeComputerCallOutput`, `DecodeResponseInputShapeComputerCallOutput` |
| `ResponseFunctionWebSearch` | `ResponseOutputShapeFunctionWebSearch`, `DecodeResponseOutputShapeFunctionWebSearch` |
| `ResponseFunctionToolCall` | `ResponseOutputShapeFunctionToolCall`, `DecodeResponseOutputShapeFunctionToolCall` |
| `FunctionCallOutput` | `ResponseInputShapeFunctionCallOutput`, `DecodeResponseInputShapeFunctionCallOutput` |
| `ToolSearchCall` | `ResponseInputShapeToolSearchCall`, `DecodeResponseInputShapeToolSearchCall` |
| `ResponseToolSearchOutputItemParam` | `ResponseInputShapeToolSearchOutputItemParam`, `DecodeResponseInputShapeToolSearchOutputItemParam` |
| `AdditionalTools` | `ResponseInputShapeAdditionalTools`, `DecodeResponseInputShapeAdditionalTools` |
| `ResponseConfigurationUpdateItemParam` | `ResponseInputShapeConfigurationUpdateItemParam`, `DecodeResponseInputShapeConfigurationUpdateItemParam` |
| `ResponseReasoningItem` | `ResponseOutputShapeReasoningItem`, `DecodeResponseOutputShapeReasoningItem` |
| `ResponseReasoningDeadlineParam` | `ResponseInputShapeReasoningDeadlineParam`, `DecodeResponseInputShapeReasoningDeadlineParam` |
| `ResponseCurrentTimeReminderParam` | `ResponseInputShapeCurrentTimeReminderParam`, `DecodeResponseInputShapeCurrentTimeReminderParam` |
| `ResponseClockCallParam` | `ResponseInputShapeClockCallParam`, `DecodeResponseInputShapeClockCallParam` |
| `ResponseClockCallOutputParam` | `ResponseInputShapeClockCallOutputParam`, `DecodeResponseInputShapeClockCallOutputParam` |
| `ResponseCompactionItemParam` | `ResponseInputShapeCompactionItemParam`, `DecodeResponseInputShapeCompactionItemParam` |
| `ImageGenerationCall` | `ResponseInputShapeImageGenerationCall`, `DecodeResponseInputShapeImageGenerationCall` |
| `ResponseCodeInterpreterToolCall` | `ResponseOutputShapeCodeInterpreterToolCall`, `DecodeResponseOutputShapeCodeInterpreterToolCall` |
| `LocalShellCall` | `ResponseInputShapeLocalShellCall`, `DecodeResponseInputShapeLocalShellCall` |
| `LocalShellCallOutput` | `ResponseInputShapeLocalShellCallOutput`, `DecodeResponseInputShapeLocalShellCallOutput` |
| `ShellCall` | `ResponseInputShapeShellCall`, `DecodeResponseInputShapeShellCall` |
| `ShellCallOutput` | `ResponseInputShapeShellCallOutput`, `DecodeResponseInputShapeShellCallOutput` |
| `ApplyPatchCall` | `ResponseInputShapeApplyPatchCall`, `DecodeResponseInputShapeApplyPatchCall` |
| `ApplyPatchCallOutput` | `ResponseInputShapeApplyPatchCallOutput`, `DecodeResponseInputShapeApplyPatchCallOutput` |
| `McpListTools` | `ResponseInputShapeMcpListTools`, `DecodeResponseInputShapeMcpListTools` |
| `McpApprovalRequest` | `ResponseInputShapeMcpApprovalRequest`, `DecodeResponseInputShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `ResponseInputShapeMcpApprovalResponse`, `DecodeResponseInputShapeMcpApprovalResponse` |
| `McpCall` | `ResponseInputShapeMcpCall`, `DecodeResponseInputShapeMcpCall` |
| `ResponseCustomToolCallOutput` | `ResponseInputShapeCustomToolCallOutput`, `DecodeResponseInputShapeCustomToolCallOutput` |
| `ResponseCustomToolCall` | `ResponseOutputShapeCustomToolCall`, `DecodeResponseOutputShapeCustomToolCall` |
| `CompactionTrigger` | `ResponseInputShapeCompactionTrigger`, `DecodeResponseInputShapeCompactionTrigger` |
| `ItemReference` | `ResponseInputShapeItemReference`, `DecodeResponseInputShapeItemReference` |
| `Program` | `ResponseInputShapeProgram`, `DecodeResponseInputShapeProgram` |
| `ProgramOutput` | `ResponseInputShapeProgramOutput`, `DecodeResponseInputShapeProgramOutput` |
| `ResponseMediaUserMessage` | `ResponseInputShapeMediaUserMessage`, `DecodeResponseInputShapeMediaUserMessage` |
| `ResponsesCustomToolCallOutputItemParam` | `ResponseInputShapesCustomToolCallOutputItemParam`, `DecodeResponseInputShapesCustomToolCallOutputItemParam` |
| `ResponseVideoMetadataCallInput` | `ResponseInputShapeVideoMetadataCallInput`, `DecodeResponseInputShapeVideoMetadataCallInput` |
| `ResponseVideoReadCallInput` | `ResponseInputShapeVideoReadCallInput`, `DecodeResponseInputShapeVideoReadCallInput` |
| `ResponseVideoMetadataCallOutputInput` | `ResponseInputShapeVideoMetadataCallOutputInput`, `DecodeResponseInputShapeVideoMetadataCallOutputInput` |
| `ResponseVideoReadCallOutputInput` | `ResponseInputShapeVideoReadCallOutputInput`, `DecodeResponseInputShapeVideoReadCallOutputInput` |
| `ResponseWebsocketUserMessage` | `ResponseWebsocketInputShapeWebsocketUserMessage`, `DecodeResponseWebsocketInputShapeWebsocketUserMessage` |
| `ResponsesCustomToolCallOutputItemParam` | `ResponseWebsocketInputShapesCustomToolCallOutputItemParam`, `DecodeResponseWebsocketInputShapesCustomToolCallOutputItemParam` |
| `ResponseVideoMetadataCallInput` | `ResponseInputShapeVideoMetadataCallInput`, `DecodeResponseInputShapeVideoMetadataCallInput` |
| `ResponseVideoReadCallInput` | `ResponseInputShapeVideoReadCallInput`, `DecodeResponseInputShapeVideoReadCallInput` |
| `ResponseVideoMetadataCallOutputInput` | `ResponseInputShapeVideoMetadataCallOutputInput`, `DecodeResponseInputShapeVideoMetadataCallOutputInput` |
| `ResponseVideoReadCallOutputInput` | `ResponseInputShapeVideoReadCallOutputInput`, `DecodeResponseInputShapeVideoReadCallOutputInput` |

## BetaResponseOutputItem

Source: `beta/beta_response_output_item.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `BetaResponseOutputMessage` | `BetaResponseOutputShapeOutputMessage`, `DecodeBetaResponseOutputShapeOutputMessage` |
| `BetaResponseFileSearchToolCall` | `BetaResponseOutputShapeFileSearchToolCall`, `DecodeBetaResponseOutputShapeFileSearchToolCall` |
| `BetaResponseFunctionToolCall` | `BetaResponseOutputShapeFunctionToolCall`, `DecodeBetaResponseOutputShapeFunctionToolCall` |
| `BetaResponseFunctionToolCallOutputItem` | `BetaResponseOutputShapeFunctionToolCallOutputItem`, `DecodeBetaResponseOutputShapeFunctionToolCallOutputItem` |
| `AgentMessage` | `BetaResponseOutputShapeAgentMessage`, `DecodeBetaResponseOutputShapeAgentMessage` |
| `MultiAgentCall` | `BetaResponseOutputShapeMultiAgentCall`, `DecodeBetaResponseOutputShapeMultiAgentCall` |
| `MultiAgentCallOutput` | `BetaResponseOutputShapeMultiAgentCallOutput`, `DecodeBetaResponseOutputShapeMultiAgentCallOutput` |
| `BetaResponseFunctionWebSearch` | `BetaResponseOutputShapeFunctionWebSearch`, `DecodeBetaResponseOutputShapeFunctionWebSearch` |
| `BetaResponseComputerToolCall` | `BetaResponseOutputShapeComputerToolCall`, `DecodeBetaResponseOutputShapeComputerToolCall` |
| `BetaResponseComputerToolCallOutputItem` | `BetaResponseOutputShapeComputerToolCallOutputItem`, `DecodeBetaResponseOutputShapeComputerToolCallOutputItem` |
| `BetaResponseReasoningItem` | `BetaResponseOutputShapeReasoningItem`, `DecodeBetaResponseOutputShapeReasoningItem` |
| `BetaResponseReasoningDeadline` | `BetaResponseOutputShapeReasoningDeadline`, `DecodeBetaResponseOutputShapeReasoningDeadline` |
| `BetaResponseCurrentTimeReminder` | `BetaResponseOutputShapeCurrentTimeReminder`, `DecodeBetaResponseOutputShapeCurrentTimeReminder` |
| `BetaResponseClockCall` | `BetaResponseOutputShapeClockCall`, `DecodeBetaResponseOutputShapeClockCall` |
| `BetaResponseClockCallOutput` | `BetaResponseOutputShapeClockCallOutput`, `DecodeBetaResponseOutputShapeClockCallOutput` |
| `Program` | `BetaResponseOutputShapeProgram`, `DecodeBetaResponseOutputShapeProgram` |
| `ProgramOutput` | `BetaResponseOutputShapeProgramOutput`, `DecodeBetaResponseOutputShapeProgramOutput` |
| `BetaResponseToolSearchCall` | `BetaResponseOutputShapeToolSearchCall`, `DecodeBetaResponseOutputShapeToolSearchCall` |
| `BetaResponseToolSearchOutputItem` | `BetaResponseOutputShapeToolSearchOutputItem`, `DecodeBetaResponseOutputShapeToolSearchOutputItem` |
| `AdditionalTools` | `BetaResponseOutputShapeAdditionalTools`, `DecodeBetaResponseOutputShapeAdditionalTools` |
| `BetaResponseCompactionItem` | `BetaResponseOutputShapeCompactionItem`, `DecodeBetaResponseOutputShapeCompactionItem` |
| `ImageGenerationCall` | `BetaResponseOutputShapeImageGenerationCall`, `DecodeBetaResponseOutputShapeImageGenerationCall` |
| `BetaResponseCodeInterpreterToolCall` | `BetaResponseOutputShapeCodeInterpreterToolCall`, `DecodeBetaResponseOutputShapeCodeInterpreterToolCall` |
| `LocalShellCall` | `BetaResponseOutputShapeLocalShellCall`, `DecodeBetaResponseOutputShapeLocalShellCall` |
| `LocalShellCallOutput` | `BetaResponseOutputShapeLocalShellCallOutput`, `DecodeBetaResponseOutputShapeLocalShellCallOutput` |
| `BetaResponseFunctionShellToolCall` | `BetaResponseOutputShapeFunctionShellToolCall`, `DecodeBetaResponseOutputShapeFunctionShellToolCall` |
| `BetaResponseFunctionShellToolCallOutput` | `BetaResponseOutputShapeFunctionShellToolCallOutput`, `DecodeBetaResponseOutputShapeFunctionShellToolCallOutput` |
| `BetaResponseApplyPatchToolCall` | `BetaResponseOutputShapeApplyPatchToolCall`, `DecodeBetaResponseOutputShapeApplyPatchToolCall` |
| `BetaResponseApplyPatchToolCallOutput` | `BetaResponseOutputShapeApplyPatchToolCallOutput`, `DecodeBetaResponseOutputShapeApplyPatchToolCallOutput` |
| `McpCall` | `BetaResponseOutputShapeMcpCall`, `DecodeBetaResponseOutputShapeMcpCall` |
| `McpListTools` | `BetaResponseOutputShapeMcpListTools`, `DecodeBetaResponseOutputShapeMcpListTools` |
| `McpApprovalRequest` | `BetaResponseOutputShapeMcpApprovalRequest`, `DecodeBetaResponseOutputShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `BetaResponseOutputShapeMcpApprovalResponse`, `DecodeBetaResponseOutputShapeMcpApprovalResponse` |
| `BetaResponseCustomToolCall` | `BetaResponseOutputShapeCustomToolCall`, `DecodeBetaResponseOutputShapeCustomToolCall` |
| `BetaResponseCustomToolCallOutputItem` | `BetaResponseOutputShapeCustomToolCallOutputItem`, `DecodeBetaResponseOutputShapeCustomToolCallOutputItem` |
| `BetaResponseVideoMetadataCall` | `BetaResponseOutputShapeVideoMetadataCall`, `DecodeBetaResponseOutputShapeVideoMetadataCall` |
| `BetaResponseVideoMetadataCallOutput` | `BetaResponseOutputShapeVideoMetadataCallOutput`, `DecodeBetaResponseOutputShapeVideoMetadataCallOutput` |
| `BetaResponseVideoReadCall` | `BetaResponseOutputShapeVideoReadCall`, `DecodeBetaResponseOutputShapeVideoReadCall` |
| `BetaResponseVideoReadCallOutput` | `BetaResponseOutputShapeVideoReadCallOutput`, `DecodeBetaResponseOutputShapeVideoReadCallOutput` |
| `BetaResponseConfigurationUpdateItem` | `BetaResponseOutputShapeConfigurationUpdateItem`, `DecodeBetaResponseOutputShapeConfigurationUpdateItem` |

## BetaResponseInputItem

Source: `beta/beta_response_input_item.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `BetaEasyInputMessage` | `BetaResponseInputShapeEasyInputMessage`, `DecodeBetaResponseInputShapeEasyInputMessage` |
| `Message` | `BetaResponseInputShapeMessage`, `DecodeBetaResponseInputShapeMessage` |
| `BetaResponseOutputMessage` | `BetaResponseOutputShapeOutputMessage`, `DecodeBetaResponseOutputShapeOutputMessage` |
| `BetaResponseFileSearchToolCall` | `BetaResponseOutputShapeFileSearchToolCall`, `DecodeBetaResponseOutputShapeFileSearchToolCall` |
| `BetaResponseComputerToolCall` | `BetaResponseOutputShapeComputerToolCall`, `DecodeBetaResponseOutputShapeComputerToolCall` |
| `ComputerCallOutput` | `BetaResponseInputShapeComputerCallOutput`, `DecodeBetaResponseInputShapeComputerCallOutput` |
| `BetaResponseFunctionWebSearch` | `BetaResponseOutputShapeFunctionWebSearch`, `DecodeBetaResponseOutputShapeFunctionWebSearch` |
| `BetaResponseFunctionToolCall` | `BetaResponseOutputShapeFunctionToolCall`, `DecodeBetaResponseOutputShapeFunctionToolCall` |
| `FunctionCallOutput` | `BetaResponseInputShapeFunctionCallOutput`, `DecodeBetaResponseInputShapeFunctionCallOutput` |
| `AgentMessage` | `BetaResponseInputShapeAgentMessage`, `DecodeBetaResponseInputShapeAgentMessage` |
| `MultiAgentCall` | `BetaResponseInputShapeMultiAgentCall`, `DecodeBetaResponseInputShapeMultiAgentCall` |
| `MultiAgentCallOutput` | `BetaResponseInputShapeMultiAgentCallOutput`, `DecodeBetaResponseInputShapeMultiAgentCallOutput` |
| `ToolSearchCall` | `BetaResponseInputShapeToolSearchCall`, `DecodeBetaResponseInputShapeToolSearchCall` |
| `BetaResponseToolSearchOutputItemParam` | `BetaResponseInputShapeToolSearchOutputItemParam`, `DecodeBetaResponseInputShapeToolSearchOutputItemParam` |
| `AdditionalTools` | `BetaResponseInputShapeAdditionalTools`, `DecodeBetaResponseInputShapeAdditionalTools` |
| `BetaResponseConfigurationUpdateItemParam` | `BetaResponseInputShapeConfigurationUpdateItemParam`, `DecodeBetaResponseInputShapeConfigurationUpdateItemParam` |
| `BetaResponseReasoningItem` | `BetaResponseOutputShapeReasoningItem`, `DecodeBetaResponseOutputShapeReasoningItem` |
| `BetaResponseReasoningDeadlineParam` | `BetaResponseInputShapeReasoningDeadlineParam`, `DecodeBetaResponseInputShapeReasoningDeadlineParam` |
| `BetaResponseCurrentTimeReminderParam` | `BetaResponseInputShapeCurrentTimeReminderParam`, `DecodeBetaResponseInputShapeCurrentTimeReminderParam` |
| `BetaResponseClockCallParam` | `BetaResponseInputShapeClockCallParam`, `DecodeBetaResponseInputShapeClockCallParam` |
| `BetaResponseClockCallOutputParam` | `BetaResponseInputShapeClockCallOutputParam`, `DecodeBetaResponseInputShapeClockCallOutputParam` |
| `BetaResponseCompactionItemParam` | `BetaResponseInputShapeCompactionItemParam`, `DecodeBetaResponseInputShapeCompactionItemParam` |
| `ImageGenerationCall` | `BetaResponseInputShapeImageGenerationCall`, `DecodeBetaResponseInputShapeImageGenerationCall` |
| `BetaResponseCodeInterpreterToolCall` | `BetaResponseOutputShapeCodeInterpreterToolCall`, `DecodeBetaResponseOutputShapeCodeInterpreterToolCall` |
| `LocalShellCall` | `BetaResponseInputShapeLocalShellCall`, `DecodeBetaResponseInputShapeLocalShellCall` |
| `LocalShellCallOutput` | `BetaResponseInputShapeLocalShellCallOutput`, `DecodeBetaResponseInputShapeLocalShellCallOutput` |
| `ShellCall` | `BetaResponseInputShapeShellCall`, `DecodeBetaResponseInputShapeShellCall` |
| `ShellCallOutput` | `BetaResponseInputShapeShellCallOutput`, `DecodeBetaResponseInputShapeShellCallOutput` |
| `ApplyPatchCall` | `BetaResponseInputShapeApplyPatchCall`, `DecodeBetaResponseInputShapeApplyPatchCall` |
| `ApplyPatchCallOutput` | `BetaResponseInputShapeApplyPatchCallOutput`, `DecodeBetaResponseInputShapeApplyPatchCallOutput` |
| `McpListTools` | `BetaResponseInputShapeMcpListTools`, `DecodeBetaResponseInputShapeMcpListTools` |
| `McpApprovalRequest` | `BetaResponseInputShapeMcpApprovalRequest`, `DecodeBetaResponseInputShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `BetaResponseInputShapeMcpApprovalResponse`, `DecodeBetaResponseInputShapeMcpApprovalResponse` |
| `McpCall` | `BetaResponseInputShapeMcpCall`, `DecodeBetaResponseInputShapeMcpCall` |
| `BetaResponseCustomToolCallOutput` | `BetaResponseInputShapeCustomToolCallOutput`, `DecodeBetaResponseInputShapeCustomToolCallOutput` |
| `BetaResponseCustomToolCall` | `BetaResponseOutputShapeCustomToolCall`, `DecodeBetaResponseOutputShapeCustomToolCall` |
| `CompactionTrigger` | `BetaResponseInputShapeCompactionTrigger`, `DecodeBetaResponseInputShapeCompactionTrigger` |
| `ItemReference` | `BetaResponseInputShapeItemReference`, `DecodeBetaResponseInputShapeItemReference` |
| `Program` | `BetaResponseInputShapeProgram`, `DecodeBetaResponseInputShapeProgram` |
| `ProgramOutput` | `BetaResponseInputShapeProgramOutput`, `DecodeBetaResponseInputShapeProgramOutput` |
| `BetaResponseMediaUserMessage` | `BetaResponseInputShapeMediaUserMessage`, `DecodeBetaResponseInputShapeMediaUserMessage` |
| `BetaResponsesCustomToolCallOutputItemParam` | `BetaResponseInputShapesCustomToolCallOutputItemParam`, `DecodeBetaResponseInputShapesCustomToolCallOutputItemParam` |
| `BetaResponseVideoMetadataCallInput` | `BetaResponseInputShapeVideoMetadataCallInput`, `DecodeBetaResponseInputShapeVideoMetadataCallInput` |
| `BetaResponseVideoReadCallInput` | `BetaResponseInputShapeVideoReadCallInput`, `DecodeBetaResponseInputShapeVideoReadCallInput` |
| `BetaResponseVideoMetadataCallOutputInput` | `BetaResponseInputShapeVideoMetadataCallOutputInput`, `DecodeBetaResponseInputShapeVideoMetadataCallOutputInput` |
| `BetaResponseVideoReadCallOutputInput` | `BetaResponseInputShapeVideoReadCallOutputInput`, `DecodeBetaResponseInputShapeVideoReadCallOutputInput` |

## BetaResponseItem

Source: `beta/beta_response_item.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `BetaResponseInputMessageItem` | `BetaResponseItemShapeInputMessageItem`, `DecodeBetaResponseItemShapeInputMessageItem` |
| `BetaResponseOutputMessage` | `BetaResponseOutputShapeOutputMessage`, `DecodeBetaResponseOutputShapeOutputMessage` |
| `BetaResponseFileSearchToolCall` | `BetaResponseOutputShapeFileSearchToolCall`, `DecodeBetaResponseOutputShapeFileSearchToolCall` |
| `BetaResponseComputerToolCall` | `BetaResponseOutputShapeComputerToolCall`, `DecodeBetaResponseOutputShapeComputerToolCall` |
| `BetaResponseComputerToolCallOutputItem` | `BetaResponseOutputShapeComputerToolCallOutputItem`, `DecodeBetaResponseOutputShapeComputerToolCallOutputItem` |
| `BetaResponseFunctionWebSearch` | `BetaResponseOutputShapeFunctionWebSearch`, `DecodeBetaResponseOutputShapeFunctionWebSearch` |
| `BetaResponseFunctionToolCallItem` | `BetaResponseItemShapeFunctionToolCallItem`, `DecodeBetaResponseItemShapeFunctionToolCallItem` |
| `BetaResponseFunctionToolCallOutputItem` | `BetaResponseOutputShapeFunctionToolCallOutputItem`, `DecodeBetaResponseOutputShapeFunctionToolCallOutputItem` |
| `AgentMessage` | `BetaResponseItemShapeAgentMessage`, `DecodeBetaResponseItemShapeAgentMessage` |
| `MultiAgentCall` | `BetaResponseItemShapeMultiAgentCall`, `DecodeBetaResponseItemShapeMultiAgentCall` |
| `MultiAgentCallOutput` | `BetaResponseItemShapeMultiAgentCallOutput`, `DecodeBetaResponseItemShapeMultiAgentCallOutput` |
| `BetaResponseToolSearchCall` | `BetaResponseOutputShapeToolSearchCall`, `DecodeBetaResponseOutputShapeToolSearchCall` |
| `BetaResponseToolSearchOutputItem` | `BetaResponseOutputShapeToolSearchOutputItem`, `DecodeBetaResponseOutputShapeToolSearchOutputItem` |
| `AdditionalTools` | `BetaResponseItemShapeAdditionalTools`, `DecodeBetaResponseItemShapeAdditionalTools` |
| `BetaResponseConfigurationUpdateItem` | `BetaResponseOutputShapeConfigurationUpdateItem`, `DecodeBetaResponseOutputShapeConfigurationUpdateItem` |
| `BetaResponseReasoningItem` | `BetaResponseOutputShapeReasoningItem`, `DecodeBetaResponseOutputShapeReasoningItem` |
| `BetaResponseReasoningDeadline` | `BetaResponseOutputShapeReasoningDeadline`, `DecodeBetaResponseOutputShapeReasoningDeadline` |
| `BetaResponseCurrentTimeReminder` | `BetaResponseOutputShapeCurrentTimeReminder`, `DecodeBetaResponseOutputShapeCurrentTimeReminder` |
| `BetaResponseClockCall` | `BetaResponseOutputShapeClockCall`, `DecodeBetaResponseOutputShapeClockCall` |
| `BetaResponseClockCallOutput` | `BetaResponseOutputShapeClockCallOutput`, `DecodeBetaResponseOutputShapeClockCallOutput` |
| `Program` | `BetaResponseItemShapeProgram`, `DecodeBetaResponseItemShapeProgram` |
| `ProgramOutput` | `BetaResponseItemShapeProgramOutput`, `DecodeBetaResponseItemShapeProgramOutput` |
| `BetaResponseCompactionItem` | `BetaResponseOutputShapeCompactionItem`, `DecodeBetaResponseOutputShapeCompactionItem` |
| `ImageGenerationCall` | `BetaResponseItemShapeImageGenerationCall`, `DecodeBetaResponseItemShapeImageGenerationCall` |
| `BetaResponseCodeInterpreterToolCall` | `BetaResponseOutputShapeCodeInterpreterToolCall`, `DecodeBetaResponseOutputShapeCodeInterpreterToolCall` |
| `LocalShellCall` | `BetaResponseItemShapeLocalShellCall`, `DecodeBetaResponseItemShapeLocalShellCall` |
| `LocalShellCallOutput` | `BetaResponseItemShapeLocalShellCallOutput`, `DecodeBetaResponseItemShapeLocalShellCallOutput` |
| `BetaResponseFunctionShellToolCall` | `BetaResponseOutputShapeFunctionShellToolCall`, `DecodeBetaResponseOutputShapeFunctionShellToolCall` |
| `BetaResponseFunctionShellToolCallOutput` | `BetaResponseOutputShapeFunctionShellToolCallOutput`, `DecodeBetaResponseOutputShapeFunctionShellToolCallOutput` |
| `BetaResponseApplyPatchToolCall` | `BetaResponseOutputShapeApplyPatchToolCall`, `DecodeBetaResponseOutputShapeApplyPatchToolCall` |
| `BetaResponseApplyPatchToolCallOutput` | `BetaResponseOutputShapeApplyPatchToolCallOutput`, `DecodeBetaResponseOutputShapeApplyPatchToolCallOutput` |
| `McpListTools` | `BetaResponseItemShapeMcpListTools`, `DecodeBetaResponseItemShapeMcpListTools` |
| `McpApprovalRequest` | `BetaResponseItemShapeMcpApprovalRequest`, `DecodeBetaResponseItemShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `BetaResponseItemShapeMcpApprovalResponse`, `DecodeBetaResponseItemShapeMcpApprovalResponse` |
| `McpCall` | `BetaResponseItemShapeMcpCall`, `DecodeBetaResponseItemShapeMcpCall` |
| `BetaResponseCustomToolCallItem` | `BetaResponseItemShapeCustomToolCallItem`, `DecodeBetaResponseItemShapeCustomToolCallItem` |
| `BetaResponseCustomToolCallOutputItem` | `BetaResponseOutputShapeCustomToolCallOutputItem`, `DecodeBetaResponseOutputShapeCustomToolCallOutputItem` |
| `BetaResponseVideoMetadataCall` | `BetaResponseOutputShapeVideoMetadataCall`, `DecodeBetaResponseOutputShapeVideoMetadataCall` |
| `BetaResponseVideoReadCall` | `BetaResponseOutputShapeVideoReadCall`, `DecodeBetaResponseOutputShapeVideoReadCall` |
| `BetaResponseVideoMetadataCallOutput` | `BetaResponseOutputShapeVideoMetadataCallOutput`, `DecodeBetaResponseOutputShapeVideoMetadataCallOutput` |
| `BetaResponseVideoReadCallOutput` | `BetaResponseOutputShapeVideoReadCallOutput`, `DecodeBetaResponseOutputShapeVideoReadCallOutput` |

## BetaResponseInputItemParam

Source: `beta/beta_response_input_item_param.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `BetaEasyInputMessageParam` | `BetaResponseInputParamShapeEasyInputMessageParam`, `DecodeBetaResponseInputParamShapeEasyInputMessageParam` |
| `Message` | `BetaResponseInputParamShapeMessage`, `DecodeBetaResponseInputParamShapeMessage` |
| `BetaResponseOutputMessageParam` | `BetaResponseInputParamShapeOutputMessageParam`, `DecodeBetaResponseInputParamShapeOutputMessageParam` |
| `BetaResponseFileSearchToolCallParam` | `BetaResponseInputParamShapeFileSearchToolCallParam`, `DecodeBetaResponseInputParamShapeFileSearchToolCallParam` |
| `BetaResponseComputerToolCallParam` | `BetaResponseInputParamShapeComputerToolCallParam`, `DecodeBetaResponseInputParamShapeComputerToolCallParam` |
| `ComputerCallOutput` | `BetaResponseInputParamShapeComputerCallOutput`, `DecodeBetaResponseInputParamShapeComputerCallOutput` |
| `BetaResponseFunctionWebSearchParam` | `BetaResponseInputParamShapeFunctionWebSearchParam`, `DecodeBetaResponseInputParamShapeFunctionWebSearchParam` |
| `BetaResponseFunctionToolCallParam` | `BetaResponseInputParamShapeFunctionToolCallParam`, `DecodeBetaResponseInputParamShapeFunctionToolCallParam` |
| `FunctionCallOutput` | `BetaResponseInputParamShapeFunctionCallOutput`, `DecodeBetaResponseInputParamShapeFunctionCallOutput` |
| `AgentMessage` | `BetaResponseInputParamShapeAgentMessage`, `DecodeBetaResponseInputParamShapeAgentMessage` |
| `MultiAgentCall` | `BetaResponseInputParamShapeMultiAgentCall`, `DecodeBetaResponseInputParamShapeMultiAgentCall` |
| `MultiAgentCallOutput` | `BetaResponseInputParamShapeMultiAgentCallOutput`, `DecodeBetaResponseInputParamShapeMultiAgentCallOutput` |
| `ToolSearchCall` | `BetaResponseInputParamShapeToolSearchCall`, `DecodeBetaResponseInputParamShapeToolSearchCall` |
| `BetaResponseToolSearchOutputItemParamParam` | `BetaResponseInputParamShapeToolSearchOutputItemParamParam`, `DecodeBetaResponseInputParamShapeToolSearchOutputItemParamParam` |
| `AdditionalTools` | `BetaResponseInputParamShapeAdditionalTools`, `DecodeBetaResponseInputParamShapeAdditionalTools` |
| `BetaResponseConfigurationUpdateItemParamParam` | `BetaResponseInputParamShapeConfigurationUpdateItemParamParam`, `DecodeBetaResponseInputParamShapeConfigurationUpdateItemParamParam` |
| `BetaResponseReasoningItemParam` | `BetaResponseInputParamShapeReasoningItemParam`, `DecodeBetaResponseInputParamShapeReasoningItemParam` |
| `BetaResponseReasoningDeadlineParamParam` | `BetaResponseInputParamShapeReasoningDeadlineParamParam`, `DecodeBetaResponseInputParamShapeReasoningDeadlineParamParam` |
| `BetaResponseCurrentTimeReminderParamParam` | `BetaResponseInputParamShapeCurrentTimeReminderParamParam`, `DecodeBetaResponseInputParamShapeCurrentTimeReminderParamParam` |
| `BetaResponseClockCallParamParam` | `BetaResponseInputParamShapeClockCallParamParam`, `DecodeBetaResponseInputParamShapeClockCallParamParam` |
| `BetaResponseClockCallOutputParamParam` | `BetaResponseInputParamShapeClockCallOutputParamParam`, `DecodeBetaResponseInputParamShapeClockCallOutputParamParam` |
| `BetaResponseCompactionItemParamParam` | `BetaResponseInputParamShapeCompactionItemParamParam`, `DecodeBetaResponseInputParamShapeCompactionItemParamParam` |
| `ImageGenerationCall` | `BetaResponseInputParamShapeImageGenerationCall`, `DecodeBetaResponseInputParamShapeImageGenerationCall` |
| `BetaResponseCodeInterpreterToolCallParam` | `BetaResponseInputParamShapeCodeInterpreterToolCallParam`, `DecodeBetaResponseInputParamShapeCodeInterpreterToolCallParam` |
| `LocalShellCall` | `BetaResponseInputParamShapeLocalShellCall`, `DecodeBetaResponseInputParamShapeLocalShellCall` |
| `LocalShellCallOutput` | `BetaResponseInputParamShapeLocalShellCallOutput`, `DecodeBetaResponseInputParamShapeLocalShellCallOutput` |
| `ShellCall` | `BetaResponseInputParamShapeShellCall`, `DecodeBetaResponseInputParamShapeShellCall` |
| `ShellCallOutput` | `BetaResponseInputParamShapeShellCallOutput`, `DecodeBetaResponseInputParamShapeShellCallOutput` |
| `ApplyPatchCall` | `BetaResponseInputParamShapeApplyPatchCall`, `DecodeBetaResponseInputParamShapeApplyPatchCall` |
| `ApplyPatchCallOutput` | `BetaResponseInputParamShapeApplyPatchCallOutput`, `DecodeBetaResponseInputParamShapeApplyPatchCallOutput` |
| `McpListTools` | `BetaResponseInputParamShapeMcpListTools`, `DecodeBetaResponseInputParamShapeMcpListTools` |
| `McpApprovalRequest` | `BetaResponseInputParamShapeMcpApprovalRequest`, `DecodeBetaResponseInputParamShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `BetaResponseInputParamShapeMcpApprovalResponse`, `DecodeBetaResponseInputParamShapeMcpApprovalResponse` |
| `McpCall` | `BetaResponseInputParamShapeMcpCall`, `DecodeBetaResponseInputParamShapeMcpCall` |
| `BetaResponseCustomToolCallOutputParam` | `BetaResponseInputParamShapeCustomToolCallOutputParam`, `DecodeBetaResponseInputParamShapeCustomToolCallOutputParam` |
| `BetaResponseCustomToolCallParam` | `BetaResponseInputParamShapeCustomToolCallParam`, `DecodeBetaResponseInputParamShapeCustomToolCallParam` |
| `CompactionTrigger` | `BetaResponseInputParamShapeCompactionTrigger`, `DecodeBetaResponseInputParamShapeCompactionTrigger` |
| `ItemReference` | `BetaResponseInputParamShapeItemReference`, `DecodeBetaResponseInputParamShapeItemReference` |
| `Program` | `BetaResponseInputParamShapeProgram`, `DecodeBetaResponseInputParamShapeProgram` |
| `ProgramOutput` | `BetaResponseInputParamShapeProgramOutput`, `DecodeBetaResponseInputParamShapeProgramOutput` |
| `BetaResponseMediaUserMessageParam` | `BetaResponseInputParamShapeMediaUserMessageParam`, `DecodeBetaResponseInputParamShapeMediaUserMessageParam` |
| `BetaResponsesCustomToolCallOutputItemParam` | `BetaResponseInputParamShapesCustomToolCallOutputItemParam`, `DecodeBetaResponseInputParamShapesCustomToolCallOutputItemParam` |
| `BetaResponseVideoMetadataCallInputParam` | `BetaResponseInputParamShapeVideoMetadataCallInputParam`, `DecodeBetaResponseInputParamShapeVideoMetadataCallInputParam` |
| `BetaResponseVideoReadCallInputParam` | `BetaResponseInputParamShapeVideoReadCallInputParam`, `DecodeBetaResponseInputParamShapeVideoReadCallInputParam` |
| `BetaResponseVideoMetadataCallOutputInputParam` | `BetaResponseInputParamShapeVideoMetadataCallOutputInputParam`, `DecodeBetaResponseInputParamShapeVideoMetadataCallOutputInputParam` |
| `BetaResponseVideoReadCallOutputInputParam` | `BetaResponseInputParamShapeVideoReadCallOutputInputParam`, `DecodeBetaResponseInputParamShapeVideoReadCallOutputInputParam` |

## BetaTool

Source: `beta/beta_tool.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `BetaFunctionTool` | `BetaResponseToolShapeFunctionTool`, `DecodeBetaResponseToolShapeFunctionTool` |
| `BetaFileSearchTool` | `BetaResponseToolShapeFileSearchTool`, `DecodeBetaResponseToolShapeFileSearchTool` |
| `BetaComputerTool` | `BetaResponseToolShapeComputerTool`, `DecodeBetaResponseToolShapeComputerTool` |
| `BetaComputerUsePreviewTool` | `BetaResponseToolShapeComputerUsePreviewTool`, `DecodeBetaResponseToolShapeComputerUsePreviewTool` |
| `BetaWebSearchTool` | `BetaResponseToolShapeWebSearchTool`, `DecodeBetaResponseToolShapeWebSearchTool` |
| `Mcp` | `BetaResponseToolShapeMcp`, `DecodeBetaResponseToolShapeMcp` |
| `CodeInterpreter` | `BetaResponseToolShapeCodeInterpreter`, `DecodeBetaResponseToolShapeCodeInterpreter` |
| `BetaClockTool` | `BetaResponseToolShapeClockTool`, `DecodeBetaResponseToolShapeClockTool` |
| `ProgrammaticToolCalling` | `BetaResponseToolShapeProgrammaticToolCalling`, `DecodeBetaResponseToolShapeProgrammaticToolCalling` |
| `ImageGeneration` | `BetaResponseToolShapeImageGeneration`, `DecodeBetaResponseToolShapeImageGeneration` |
| `LocalShell` | `BetaResponseToolShapeLocalShell`, `DecodeBetaResponseToolShapeLocalShell` |
| `BetaFunctionShellTool` | `BetaResponseToolShapeFunctionShellTool`, `DecodeBetaResponseToolShapeFunctionShellTool` |
| `BetaCustomTool` | `BetaResponseToolShapeCustomTool`, `DecodeBetaResponseToolShapeCustomTool` |
| `BetaNamespaceTool` | `BetaResponseToolShapeNamespaceTool`, `DecodeBetaResponseToolShapeNamespaceTool` |
| `BetaToolSearchTool` | `BetaResponseToolShapeToolSearchTool`, `DecodeBetaResponseToolShapeToolSearchTool` |
| `BetaWebSearchPreviewTool` | `BetaResponseToolShapeWebSearchPreviewTool`, `DecodeBetaResponseToolShapeWebSearchPreviewTool` |
| `BetaApplyPatchTool` | `BetaResponseToolShapeApplyPatchTool`, `DecodeBetaResponseToolShapeApplyPatchTool` |
| `BetaResponseVideoReadTool` | `BetaResponseToolShapeVideoReadTool`, `DecodeBetaResponseToolShapeVideoReadTool` |

## BetaToolParam

Source: `beta/beta_tool_param.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `BetaFunctionToolParam` | `BetaResponseToolParamShapeFunctionToolParam`, `DecodeBetaResponseToolParamShapeFunctionToolParam` |
| `BetaFileSearchToolParam` | `BetaResponseToolParamShapeFileSearchToolParam`, `DecodeBetaResponseToolParamShapeFileSearchToolParam` |
| `BetaComputerToolParam` | `BetaResponseToolParamShapeComputerToolParam`, `DecodeBetaResponseToolParamShapeComputerToolParam` |
| `BetaComputerUsePreviewToolParam` | `BetaResponseToolParamShapeComputerUsePreviewToolParam`, `DecodeBetaResponseToolParamShapeComputerUsePreviewToolParam` |
| `BetaWebSearchToolParam` | `BetaResponseToolParamShapeWebSearchToolParam`, `DecodeBetaResponseToolParamShapeWebSearchToolParam` |
| `Mcp` | `BetaResponseToolParamShapeMcp`, `DecodeBetaResponseToolParamShapeMcp` |
| `CodeInterpreter` | `BetaResponseToolParamShapeCodeInterpreter`, `DecodeBetaResponseToolParamShapeCodeInterpreter` |
| `BetaClockToolParam` | `BetaResponseToolParamShapeClockToolParam`, `DecodeBetaResponseToolParamShapeClockToolParam` |
| `ProgrammaticToolCalling` | `BetaResponseToolParamShapeProgrammaticToolCalling`, `DecodeBetaResponseToolParamShapeProgrammaticToolCalling` |
| `ImageGeneration` | `BetaResponseToolParamShapeImageGeneration`, `DecodeBetaResponseToolParamShapeImageGeneration` |
| `LocalShell` | `BetaResponseToolParamShapeLocalShell`, `DecodeBetaResponseToolParamShapeLocalShell` |
| `BetaFunctionShellToolParam` | `BetaResponseToolParamShapeFunctionShellToolParam`, `DecodeBetaResponseToolParamShapeFunctionShellToolParam` |
| `BetaCustomToolParam` | `BetaResponseToolParamShapeCustomToolParam`, `DecodeBetaResponseToolParamShapeCustomToolParam` |
| `BetaNamespaceToolParam` | `BetaResponseToolParamShapeNamespaceToolParam`, `DecodeBetaResponseToolParamShapeNamespaceToolParam` |
| `BetaToolSearchToolParam` | `BetaResponseToolParamShapeToolSearchToolParam`, `DecodeBetaResponseToolParamShapeToolSearchToolParam` |
| `BetaWebSearchPreviewToolParam` | `BetaResponseToolParamShapeWebSearchPreviewToolParam`, `DecodeBetaResponseToolParamShapeWebSearchPreviewToolParam` |
| `BetaApplyPatchToolParam` | `BetaResponseToolParamShapeApplyPatchToolParam`, `DecodeBetaResponseToolParamShapeApplyPatchToolParam` |
| `BetaResponseVideoReadToolParam` | `BetaResponseToolParamShapeVideoReadToolParam`, `DecodeBetaResponseToolParamShapeVideoReadToolParam` |

## BetaResponseInputContent

Source: `beta/beta_response_input_content.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `BetaResponseInputText` | `BetaResponseInputContentShapeInputText`, `DecodeBetaResponseInputContentShapeInputText` |
| `BetaResponseInputImage` | `BetaResponseInputContentShapeInputImage`, `DecodeBetaResponseInputContentShapeInputImage` |
| `BetaResponseInputFile` | `BetaResponseInputContentShapeInputFile`, `DecodeBetaResponseInputContentShapeInputFile` |

## Content

Source: `beta/beta_response_output_message.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `BetaResponseOutputText` | `BetaResponseOutputContentShapeOutputText`, `DecodeBetaResponseOutputContentShapeOutputText` |
| `BetaResponseOutputRefusal` | `BetaResponseOutputContentShapeOutputRefusal`, `DecodeBetaResponseOutputContentShapeOutputRefusal` |

## BetaResponseWebsocketInputItem

Source: `beta/beta_response_websocket_input_item.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `BetaEasyInputMessage` | `BetaResponseInputShapeEasyInputMessage`, `DecodeBetaResponseInputShapeEasyInputMessage` |
| `Message` | `BetaResponseInputShapeMessage`, `DecodeBetaResponseInputShapeMessage` |
| `BetaResponseOutputMessage` | `BetaResponseOutputShapeOutputMessage`, `DecodeBetaResponseOutputShapeOutputMessage` |
| `BetaResponseFileSearchToolCall` | `BetaResponseOutputShapeFileSearchToolCall`, `DecodeBetaResponseOutputShapeFileSearchToolCall` |
| `BetaResponseComputerToolCall` | `BetaResponseOutputShapeComputerToolCall`, `DecodeBetaResponseOutputShapeComputerToolCall` |
| `ComputerCallOutput` | `BetaResponseInputShapeComputerCallOutput`, `DecodeBetaResponseInputShapeComputerCallOutput` |
| `BetaResponseFunctionWebSearch` | `BetaResponseOutputShapeFunctionWebSearch`, `DecodeBetaResponseOutputShapeFunctionWebSearch` |
| `BetaResponseFunctionToolCall` | `BetaResponseOutputShapeFunctionToolCall`, `DecodeBetaResponseOutputShapeFunctionToolCall` |
| `FunctionCallOutput` | `BetaResponseInputShapeFunctionCallOutput`, `DecodeBetaResponseInputShapeFunctionCallOutput` |
| `AgentMessage` | `BetaResponseInputShapeAgentMessage`, `DecodeBetaResponseInputShapeAgentMessage` |
| `MultiAgentCall` | `BetaResponseInputShapeMultiAgentCall`, `DecodeBetaResponseInputShapeMultiAgentCall` |
| `MultiAgentCallOutput` | `BetaResponseInputShapeMultiAgentCallOutput`, `DecodeBetaResponseInputShapeMultiAgentCallOutput` |
| `ToolSearchCall` | `BetaResponseInputShapeToolSearchCall`, `DecodeBetaResponseInputShapeToolSearchCall` |
| `BetaResponseToolSearchOutputItemParam` | `BetaResponseInputShapeToolSearchOutputItemParam`, `DecodeBetaResponseInputShapeToolSearchOutputItemParam` |
| `AdditionalTools` | `BetaResponseInputShapeAdditionalTools`, `DecodeBetaResponseInputShapeAdditionalTools` |
| `BetaResponseConfigurationUpdateItemParam` | `BetaResponseInputShapeConfigurationUpdateItemParam`, `DecodeBetaResponseInputShapeConfigurationUpdateItemParam` |
| `BetaResponseReasoningItem` | `BetaResponseOutputShapeReasoningItem`, `DecodeBetaResponseOutputShapeReasoningItem` |
| `BetaResponseReasoningDeadlineParam` | `BetaResponseInputShapeReasoningDeadlineParam`, `DecodeBetaResponseInputShapeReasoningDeadlineParam` |
| `BetaResponseCurrentTimeReminderParam` | `BetaResponseInputShapeCurrentTimeReminderParam`, `DecodeBetaResponseInputShapeCurrentTimeReminderParam` |
| `BetaResponseClockCallParam` | `BetaResponseInputShapeClockCallParam`, `DecodeBetaResponseInputShapeClockCallParam` |
| `BetaResponseClockCallOutputParam` | `BetaResponseInputShapeClockCallOutputParam`, `DecodeBetaResponseInputShapeClockCallOutputParam` |
| `BetaResponseCompactionItemParam` | `BetaResponseInputShapeCompactionItemParam`, `DecodeBetaResponseInputShapeCompactionItemParam` |
| `ImageGenerationCall` | `BetaResponseInputShapeImageGenerationCall`, `DecodeBetaResponseInputShapeImageGenerationCall` |
| `BetaResponseCodeInterpreterToolCall` | `BetaResponseOutputShapeCodeInterpreterToolCall`, `DecodeBetaResponseOutputShapeCodeInterpreterToolCall` |
| `LocalShellCall` | `BetaResponseInputShapeLocalShellCall`, `DecodeBetaResponseInputShapeLocalShellCall` |
| `LocalShellCallOutput` | `BetaResponseInputShapeLocalShellCallOutput`, `DecodeBetaResponseInputShapeLocalShellCallOutput` |
| `ShellCall` | `BetaResponseInputShapeShellCall`, `DecodeBetaResponseInputShapeShellCall` |
| `ShellCallOutput` | `BetaResponseInputShapeShellCallOutput`, `DecodeBetaResponseInputShapeShellCallOutput` |
| `ApplyPatchCall` | `BetaResponseInputShapeApplyPatchCall`, `DecodeBetaResponseInputShapeApplyPatchCall` |
| `ApplyPatchCallOutput` | `BetaResponseInputShapeApplyPatchCallOutput`, `DecodeBetaResponseInputShapeApplyPatchCallOutput` |
| `McpListTools` | `BetaResponseInputShapeMcpListTools`, `DecodeBetaResponseInputShapeMcpListTools` |
| `McpApprovalRequest` | `BetaResponseInputShapeMcpApprovalRequest`, `DecodeBetaResponseInputShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `BetaResponseInputShapeMcpApprovalResponse`, `DecodeBetaResponseInputShapeMcpApprovalResponse` |
| `McpCall` | `BetaResponseInputShapeMcpCall`, `DecodeBetaResponseInputShapeMcpCall` |
| `BetaResponseCustomToolCallOutput` | `BetaResponseInputShapeCustomToolCallOutput`, `DecodeBetaResponseInputShapeCustomToolCallOutput` |
| `BetaResponseCustomToolCall` | `BetaResponseOutputShapeCustomToolCall`, `DecodeBetaResponseOutputShapeCustomToolCall` |
| `CompactionTrigger` | `BetaResponseInputShapeCompactionTrigger`, `DecodeBetaResponseInputShapeCompactionTrigger` |
| `ItemReference` | `BetaResponseInputShapeItemReference`, `DecodeBetaResponseInputShapeItemReference` |
| `Program` | `BetaResponseInputShapeProgram`, `DecodeBetaResponseInputShapeProgram` |
| `ProgramOutput` | `BetaResponseInputShapeProgramOutput`, `DecodeBetaResponseInputShapeProgramOutput` |
| `BetaResponseMediaUserMessage` | `BetaResponseInputShapeMediaUserMessage`, `DecodeBetaResponseInputShapeMediaUserMessage` |
| `BetaResponsesCustomToolCallOutputItemParam` | `BetaResponseInputShapesCustomToolCallOutputItemParam`, `DecodeBetaResponseInputShapesCustomToolCallOutputItemParam` |
| `BetaResponseVideoMetadataCallInput` | `BetaResponseInputShapeVideoMetadataCallInput`, `DecodeBetaResponseInputShapeVideoMetadataCallInput` |
| `BetaResponseVideoReadCallInput` | `BetaResponseInputShapeVideoReadCallInput`, `DecodeBetaResponseInputShapeVideoReadCallInput` |
| `BetaResponseVideoMetadataCallOutputInput` | `BetaResponseInputShapeVideoMetadataCallOutputInput`, `DecodeBetaResponseInputShapeVideoMetadataCallOutputInput` |
| `BetaResponseVideoReadCallOutputInput` | `BetaResponseInputShapeVideoReadCallOutputInput`, `DecodeBetaResponseInputShapeVideoReadCallOutputInput` |
| `BetaResponseWebsocketUserMessage` | `BetaResponseWebsocketInputShapeWebsocketUserMessage`, `DecodeBetaResponseWebsocketInputShapeWebsocketUserMessage` |
| `BetaResponsesCustomToolCallOutputItemParam` | `BetaResponseWebsocketInputShapesCustomToolCallOutputItemParam`, `DecodeBetaResponseWebsocketInputShapesCustomToolCallOutputItemParam` |
| `BetaResponseVideoMetadataCallInput` | `BetaResponseInputShapeVideoMetadataCallInput`, `DecodeBetaResponseInputShapeVideoMetadataCallInput` |
| `BetaResponseVideoReadCallInput` | `BetaResponseInputShapeVideoReadCallInput`, `DecodeBetaResponseInputShapeVideoReadCallInput` |
| `BetaResponseVideoMetadataCallOutputInput` | `BetaResponseInputShapeVideoMetadataCallOutputInput`, `DecodeBetaResponseInputShapeVideoMetadataCallOutputInput` |
| `BetaResponseVideoReadCallOutputInput` | `BetaResponseInputShapeVideoReadCallOutputInput`, `DecodeBetaResponseInputShapeVideoReadCallOutputInput` |

## ConversationItem

Source: `conversations/conversation_item.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `Message` | `ConversationItemShapeMessage`, `DecodeConversationItemShapeMessage` |
| `ResponseFunctionToolCallItem` | `ResponseItemShapeFunctionToolCallItem`, `DecodeResponseItemShapeFunctionToolCallItem` |
| `ResponseFunctionToolCallOutputItem` | `ResponseOutputShapeFunctionToolCallOutputItem`, `DecodeResponseOutputShapeFunctionToolCallOutputItem` |
| `ResponseFileSearchToolCall` | `ResponseOutputShapeFileSearchToolCall`, `DecodeResponseOutputShapeFileSearchToolCall` |
| `ResponseFunctionWebSearch` | `ResponseOutputShapeFunctionWebSearch`, `DecodeResponseOutputShapeFunctionWebSearch` |
| `ImageGenerationCall` | `ConversationItemShapeImageGenerationCall`, `DecodeConversationItemShapeImageGenerationCall` |
| `ResponseComputerToolCall` | `ResponseOutputShapeComputerToolCall`, `DecodeResponseOutputShapeComputerToolCall` |
| `ResponseComputerToolCallOutputItem` | `ResponseOutputShapeComputerToolCallOutputItem`, `DecodeResponseOutputShapeComputerToolCallOutputItem` |
| `ResponseToolSearchCall` | `ResponseOutputShapeToolSearchCall`, `DecodeResponseOutputShapeToolSearchCall` |
| `ResponseToolSearchOutputItem` | `ResponseOutputShapeToolSearchOutputItem`, `DecodeResponseOutputShapeToolSearchOutputItem` |
| `AdditionalTools` | `ConversationItemShapeAdditionalTools`, `DecodeConversationItemShapeAdditionalTools` |
| `ResponseConfigurationUpdateItem` | `ResponseOutputShapeConfigurationUpdateItem`, `DecodeResponseOutputShapeConfigurationUpdateItem` |
| `ResponseReasoningItem` | `ResponseOutputShapeReasoningItem`, `DecodeResponseOutputShapeReasoningItem` |
| `Program` | `ConversationItemShapeProgram`, `DecodeConversationItemShapeProgram` |
| `ProgramOutput` | `ConversationItemShapeProgramOutput`, `DecodeConversationItemShapeProgramOutput` |
| `ResponseCompactionItem` | `ResponseOutputShapeCompactionItem`, `DecodeResponseOutputShapeCompactionItem` |
| `ResponseCodeInterpreterToolCall` | `ResponseOutputShapeCodeInterpreterToolCall`, `DecodeResponseOutputShapeCodeInterpreterToolCall` |
| `LocalShellCall` | `ConversationItemShapeLocalShellCall`, `DecodeConversationItemShapeLocalShellCall` |
| `LocalShellCallOutput` | `ConversationItemShapeLocalShellCallOutput`, `DecodeConversationItemShapeLocalShellCallOutput` |
| `ResponseFunctionShellToolCall` | `ResponseOutputShapeFunctionShellToolCall`, `DecodeResponseOutputShapeFunctionShellToolCall` |
| `ResponseFunctionShellToolCallOutput` | `ResponseOutputShapeFunctionShellToolCallOutput`, `DecodeResponseOutputShapeFunctionShellToolCallOutput` |
| `ResponseApplyPatchToolCall` | `ResponseOutputShapeApplyPatchToolCall`, `DecodeResponseOutputShapeApplyPatchToolCall` |
| `ResponseApplyPatchToolCallOutput` | `ResponseOutputShapeApplyPatchToolCallOutput`, `DecodeResponseOutputShapeApplyPatchToolCallOutput` |
| `McpListTools` | `ConversationItemShapeMcpListTools`, `DecodeConversationItemShapeMcpListTools` |
| `McpApprovalRequest` | `ConversationItemShapeMcpApprovalRequest`, `DecodeConversationItemShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `ConversationItemShapeMcpApprovalResponse`, `DecodeConversationItemShapeMcpApprovalResponse` |
| `McpCall` | `ConversationItemShapeMcpCall`, `DecodeConversationItemShapeMcpCall` |
| `ResponseCustomToolCall` | `ResponseOutputShapeCustomToolCall`, `DecodeResponseOutputShapeCustomToolCall` |
| `ResponseCustomToolCallOutput` | `ResponseInputShapeCustomToolCallOutput`, `DecodeResponseInputShapeCustomToolCallOutput` |

## ConversationInputItemParam

Source: `conversations/conversation_input_item_param.py`.

| Python variant | Blood shape and decoder |
| --- | --- |
| `EasyInputMessageParam` | `ResponseInputParamShapeEasyInputMessageParam`, `DecodeResponseInputParamShapeEasyInputMessageParam` |
| `Message` | `ConversationInputParamShapeMessage`, `DecodeConversationInputParamShapeMessage` |
| `ResponseOutputMessageParam` | `ResponseInputParamShapeOutputMessageParam`, `DecodeResponseInputParamShapeOutputMessageParam` |
| `ResponseFileSearchToolCallParam` | `ResponseInputParamShapeFileSearchToolCallParam`, `DecodeResponseInputParamShapeFileSearchToolCallParam` |
| `ResponseComputerToolCallParam` | `ResponseInputParamShapeComputerToolCallParam`, `DecodeResponseInputParamShapeComputerToolCallParam` |
| `ComputerCallOutput` | `ConversationInputParamShapeComputerCallOutput`, `DecodeConversationInputParamShapeComputerCallOutput` |
| `ResponseFunctionWebSearchParam` | `ResponseInputParamShapeFunctionWebSearchParam`, `DecodeResponseInputParamShapeFunctionWebSearchParam` |
| `ResponseFunctionToolCallParam` | `ResponseInputParamShapeFunctionToolCallParam`, `DecodeResponseInputParamShapeFunctionToolCallParam` |
| `FunctionCallOutput` | `ConversationInputParamShapeFunctionCallOutput`, `DecodeConversationInputParamShapeFunctionCallOutput` |
| `ToolSearchCall` | `ConversationInputParamShapeToolSearchCall`, `DecodeConversationInputParamShapeToolSearchCall` |
| `ResponseToolSearchOutputItemParamParam` | `ResponseInputParamShapeToolSearchOutputItemParamParam`, `DecodeResponseInputParamShapeToolSearchOutputItemParamParam` |
| `AdditionalTools` | `ConversationInputParamShapeAdditionalTools`, `DecodeConversationInputParamShapeAdditionalTools` |
| `ResponseReasoningItemParam` | `ResponseInputParamShapeReasoningItemParam`, `DecodeResponseInputParamShapeReasoningItemParam` |
| `ResponseCompactionItemParamParam` | `ResponseInputParamShapeCompactionItemParamParam`, `DecodeResponseInputParamShapeCompactionItemParamParam` |
| `ImageGenerationCall` | `ConversationInputParamShapeImageGenerationCall`, `DecodeConversationInputParamShapeImageGenerationCall` |
| `ResponseCodeInterpreterToolCallParam` | `ResponseInputParamShapeCodeInterpreterToolCallParam`, `DecodeResponseInputParamShapeCodeInterpreterToolCallParam` |
| `LocalShellCall` | `ConversationInputParamShapeLocalShellCall`, `DecodeConversationInputParamShapeLocalShellCall` |
| `LocalShellCallOutput` | `ConversationInputParamShapeLocalShellCallOutput`, `DecodeConversationInputParamShapeLocalShellCallOutput` |
| `ShellCall` | `ConversationInputParamShapeShellCall`, `DecodeConversationInputParamShapeShellCall` |
| `ShellCallOutput` | `ConversationInputParamShapeShellCallOutput`, `DecodeConversationInputParamShapeShellCallOutput` |
| `ApplyPatchCall` | `ConversationInputParamShapeApplyPatchCall`, `DecodeConversationInputParamShapeApplyPatchCall` |
| `ApplyPatchCallOutput` | `ConversationInputParamShapeApplyPatchCallOutput`, `DecodeConversationInputParamShapeApplyPatchCallOutput` |
| `McpListTools` | `ConversationInputParamShapeMcpListTools`, `DecodeConversationInputParamShapeMcpListTools` |
| `McpApprovalRequest` | `ConversationInputParamShapeMcpApprovalRequest`, `DecodeConversationInputParamShapeMcpApprovalRequest` |
| `McpApprovalResponse` | `ConversationInputParamShapeMcpApprovalResponse`, `DecodeConversationInputParamShapeMcpApprovalResponse` |
| `McpCall` | `ConversationInputParamShapeMcpCall`, `DecodeConversationInputParamShapeMcpCall` |
| `ResponseCustomToolCallOutputParam` | `ResponseInputParamShapeCustomToolCallOutputParam`, `DecodeResponseInputParamShapeCustomToolCallOutputParam` |
| `ResponseCustomToolCallParam` | `ResponseInputParamShapeCustomToolCallParam`, `DecodeResponseInputParamShapeCustomToolCallParam` |
| `CompactionTrigger` | `ConversationInputParamShapeCompactionTrigger`, `DecodeConversationInputParamShapeCompactionTrigger` |
| `ItemReference` | `ConversationInputParamShapeItemReference`, `DecodeConversationInputParamShapeItemReference` |
| `Program` | `ConversationInputParamShapeProgram`, `DecodeConversationInputParamShapeProgram` |
| `ProgramOutput` | `ConversationInputParamShapeProgramOutput`, `DecodeConversationInputParamShapeProgramOutput` |
