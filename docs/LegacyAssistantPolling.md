# Legacy Assistants polling

The pinned historical Assistants resource bindings remain covered for
source compatibility. This does not assert that the retired hosted
Assistants service is available; use Responses for new integrations.
No live provider calls, automatic tool execution or migration of the
unrelated Agents resource are performed.

The pinned sync/async `runs_poll` helper selects the first suggested
`openai-poll-after-ms` value or one-second fallback and reuses it on
later polls. The bounded Blood helper retains this first selected delay,
caps it at the caller's finite maximum, adds
`X-Stainless-Poll-Helper: true`, and advertises an initially explicit
positive interval through `X-Stainless-Custom-Poll-Interval`.
Legacy local zero-interval behavior remains a bounded no-wait loop without
a custom interval header because shared native header validation requires
positive values. Invalid server delay uses a safe one-second fallback.
The native helper returns `requires_action` without automatically calling
submit_tool_outputs or executing a tool.

Synthetic native direct/task fixtures exercise exactly two GETs and one
25 ms captured sleep before requires_action, changing/absent/invalid first
hints, fixed positive override, immediate requires_action, actual beta and
poll headers, and closed response ownership. Existing attempt bounds and
validation remain. The helper still has no general ambient Python hooks.

[Exact pinned source](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/lib/_assistants_runs.py)

The six terminal states × three pinned delay policies are also exercised in
both native lanes (36 represented combinations). The source declaration
remains partial for exact caller header overrides, query, GET-body omission
and timeout options.
