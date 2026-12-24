# Exact structured required path diagnostics

The ordinary typed planners retain their established `SdkError.InvalidRequest`
behavior. Their additive `PathChecked` forms return `SdkPathPlanFailure`, with
`Missing.diagnostic.parameter` and `message` for an empty required ID, or the
underlying existing SDK plan error. All parameter names and empty-value messages
are derived from the pinned upstream source guard and both actual sync/async
resource implementations, never from a secret value. The exact guard order is
retained even when multiple required IDs are empty. Native typed error values
replace Python ValueError object identity without changing URL serialization,
valid input handling, credentials, header defaults or request ownership.

The source-derived Advanced generator emits 233 detailed plan wrappers; the
native fixture source retains each of the 315 individual empty-ID and 74
multiple-empty first-guard cases, in both direct and structured-task lanes.
A separate exact source generator derives 32 detailed Media / Responses and
Conversations native plan wrappers from the two pinned resource catalogs and
actual planner signatures, including nested conversation ID in item retrieve.
All 17 paired Responses and 16 paired Media negative groups preserve their
previous preflight checks and add exact typed field/message assertions, after
valid typed fixture parameters are decoded. These are additive native APIs,
not new indexed endpoint names. No HTTP dispatch or open handle is allowed on
any invalid path. The Media and Advanced notice metadata remains separately
explicit before preflight; it is not an HTTP field or ambient Python warning.
