# Explicit typed Agents function tools and decisions

An application may build a flat Beta Agents function definition using its
own JSON argument schema:

```blood
let parameters = std.json.Value.parse(r#"{"type":"object","properties":{"count":{"type":"integer"}},"required":["count"]}"#)?
let tool = AgentFunctionTool.New("lookup","Look up a count",parameters)?
let defined = tool.Wire()?
```

Add `defined` to the agent's tools. The SDK preserves the non-strict input
schema from the pinned Python helper, including defaults, nested definitions,
and local object references. It rejects nonobject and remote-reference roots.
`AgentFunctionToolOptions` exposes optional `deferLoading`, optional
`asynchronous` (the source's reserved `async` key), and bounded argument
and output sizes. The definition contains no handler or authorization.

Once a managed stream presents a pending function call, a caller that has
explicitly authorized and selected its local handler may use
`tool.DecodeArguments<MyArguments>(call)`. This verifies the tool name and
call/turn identifiers, accepts the pinned object or encoded-object wire
shape, rejects duplicate keys, excessive JSON depth/size, invalid typed
values, and nonfinite decimal/exponent numbers. The Blood `std.Json` codec
does the typed decode. This is **not** Pydantic reflection or a full JSON
Schema instance validator: the application must separately validate any
schema-specific constraints and all side-effect authorization. There is no
automatically invoked callback or tool.

Convert a locally produced, explicitly accepted result using
`tool.OutputFromJson(value)` or `tool.OutputFromValue(dom)`. These follow
the pin's convenience conversion to plain text, an exact nonempty
text/image content-part list, compact JSON text, or explicit JSON null.
The existing managed `SubmitFunctionResults` accepts the result.
`SafeAgentFunctionFailure(callId, turnId)` produces the generic source
failure message instead of exposing an application exception or secrets.

## Manual approvals

A managed stream will stop at `RequiresAction`. It does not interpret
tool messages, approve calls or origins, or acquire browser authentication
values. An application must present the actual pending request and obtain
the appropriate human decision. Only then should it explicitly call
`stream.SubmitApproval(turnId, requestId, reply, idempotencyKey)`. The
supported reply types correspond to the source request:
- `.Mcp { decision: .Approve | .Deny | .Cancel }`
- `.BrowserOrigin { decision: .Approve | .Deny | .Cancel }`
- `.BrowserAuthenticationCancel` (never collects user credentials).

The method requires the exact pending session action, turn, request ID
and subtype, and idempotency key. A known accepted identical retry
returns `.AlreadyAccepted`; conflicting key/payload or turn is refused.
Ambiguous request failures reserve the same key and body for an explicit
retry only. Accepted actions no longer block draining the managed stream.
Standalone `EncodeAgentApprovalReply` and `PrepareAgentApprovalReply`
construct the same source wire body without dispatch. They do not
authorize decisions or check an active stream's pending state. For
credential-bearing authentication forms, the ordinary typed event route
remains available to an application with its own appropriate user-approved,
secure credential handling; this helper never collects those values.

## Lossless typed field projection

For any existing `CheckedAdvancedWire` obtained using the pinned wire
registry, `checked.Read<T>(path)` projects a single value through the
Blood codec and returns `.Missing`, `.Null`, or `.Present { value }`.
This is useful where a generated optional record field alone cannot
preserve the distinction between absent and explicit null, and it
leaves the original raw value and typed record API intact.

All examples describe application-owned code, and native verification
uses local fixtures with harmless strings only. No tool, provider,
external service, or authentication flow is run by those tests.
