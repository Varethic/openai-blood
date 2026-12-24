# Static typed schema helpers for Agents

When a native Blood type implements the SDK's explicit
[OpenAIJsonSchema](OpenAIJsonSchema.md) trait, use
`NewAgentFunctionToolFor<MyArgs>(name, description)` to derive the same
tool definition as `AgentFunctionTool.New`, or
`WithStrictAgentOutputType<MyResult>(request)` to attach a normalized
strict output schema.

The trait is a caller-written static schema contract, not runtime
reflection, automatic Pydantic conversion, or a full instance validator.
For locally provided arguments, implement `std.Json` and explicitly
decode with `tool.DecodeArguments<MyArgs>(pending)`; for completed output,
use the existing `AgentCollectedResult.Parse<MyResult>()`. Validate
application-specific constraints and obtain the appropriate authorization
before any side effect. Nothing here invokes tools or approves requests.

Input schemas retain the nonstrict declared required/optional/default
contract. Strict output schemas use the shared pinned normalization.
Both reject bad schema construction rather than sending an unvalidated
configuration. Existing explicit JSON-schema APIs remain unchanged.
