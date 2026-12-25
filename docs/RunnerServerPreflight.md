# Deferred sibling admission

The pinned source definitions in tests/lib/test_runner_server_tools.py
exercise a deferred local function alongside unfinished assistant messages,
and reject stateless image generation before a request or effect. The native
function-only runner has a deliberately smaller server-tool contract than
the Python runner; it never invokes MCP, image generation, browser/computer
actions, or other hosted tools itself.

The native foreground batch now validates all structural output and capacity
bounds before invoking any caller validation callback. This preserves the
existing explicit pure callback contract and prevents even validators of
earlier siblings from observing a partially admitted output batch. An
unfinished or incomplete assistant message leaves the request's durable
reservation pending, with no callback execution and no replay. Exact source
input, raw server message and direct/native-task cases exercise this behavior.
Stateless hosted image declarations are specifically refused before any
request; the typed InvalidAdmission replaces Python ValueError wording but
does not constitute support for stored hosted image execution.

MCP metadata, approval policies, imported single-use grants, automatic
request orchestration, stored hosted calls, streaming/eager admission and
Python exception identity remain distinct unresolved obligations. These
fixtures do not credit them.
