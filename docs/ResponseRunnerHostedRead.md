# Explicit provider-completed read history

This explicit opt-in extends the existing foreground function-only runner
with explicit `providerHistory` and already-existing `compactionHints`
opt-ins. It admits type-only web search declarations (including pinned
aliases), explicit nonempty file-search vector-store identifiers, and only
ordinary automatic selection. It validates completed native web and file
search receipts, supported reasoning summary/content, and opaque compaction
history before every dependent local function validation or callback. Existing
defaults reject these extra types. Provider values are preserved as JSON;
unknown fields in search results remain inert. Compaction replay requires the
current request to supply the explicit native compaction declaration,
including on resume. No external URL fetching, file searching, computer,
browser, MCP, code execution, or native provider action is performed.

Pinned reference: openai-python commit
`3e432ed070623e8b2ea7e131d06b297ca0d36b73`,
`tests/lib/test_responses_tool_runner.py`, literal source SHA-256
`92c58a9174e2eed0805e45e4ce946481e8254be464ddc2aa091991231d301953`.
A literal AST extractor produces six source groups / 36 response cases,
seven rejected and one valid reasoning histories. Actual checks use actual
foreground runner and synthetic HTTP routes, direct/task invocation, sibling
preflight, durable boundary, repeated request body, preserved native raw
receipt, compaction resume without repeated local effect, and zero dispatch
for unsupported declarations. This is not support for eager/streaming local
effects, Python Pydantic coercion, native context-budget eviction/policy,
arbitrary provider tool option shapes, or live tool execution.

8/8 native tests passed (including one additional declaration guard); source cases with unmatched eager/stream or budget lanes remain partial.
