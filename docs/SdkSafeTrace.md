# Explicit metadata-only SDK diagnostics

`SdkSafeTraceSink` is a caller-supplied capability. Install
`SdkSafeHttpTrace` explicitly around the chosen HTTP capability. It forwards
actual calls, owned body operations and `execute_all` in the provider's result
order. Only typed standard method, bounded effective retry count, numeric
status and opt-in bounded lexical request identifier are disclosed. No raw URL,
arbitrary header, body, exception detail, or module logging state reaches the
sink. Request ID disclosure is caller-selected because a provider-supplied
opaque identifier can be sensitive; default behavior excludes even a valid
`req_...` identifier. `SdkSafeRetryTrace` is an explicit diagnostics-only retry
observer, not an automatic replacement for a caller's cancellation policy.

Five exact fresh native offline fixtures passed: the four representable
buffered request-body modes from the pinned source privacy grid, exact public
Responses MCP declaration (no execution), status/timeout/connection retry
metadata and error body separation, default/rejected request identifiers, and
actual HTTP `execute_all` two ordered results with handle closure. Direct and
actual native tasks are tested where appropriate. Existing typed SDK APIs and
transport error/body access remain unchanged.

The pinned Blood 0.0.21 runtime provides buffered Empty/Bytes/Text/Json bodies;
true iterable/async input producers and arbitrary custom method transport
semantics remain unresolved. This explicit metadata-only approach is intentionally
not Python logging filter dictionaries, global environment/logger switches,
raw URL/custom-header logging, socket-specific receive or recovery logs, nor
production transport instrumentation. No real credentials or live service.
