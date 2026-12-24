# Single-pass caller tool declaration sources

In addition to a caller-owned Vec of tool definitions, the typed Chat parsing
and streaming helpers accept a bounded, explicit callback returning the next
tool declaration or None. `PrepareParsedTypedChatCompletionFromTools` and
`PrepareParsedTypedChatStreamFromTools` materialize this source once, then
reuse the same definitions for request serialization and strict/non-strict
parse policy. The callback is never invoked merely to execute a returned
tool call. An already-present tools field conflicts with this entrypoint;
invalid or exceeded tool count fails before any HTTP dispatch.

The callback's own typed failures propagate. Default maximum 4,096
declarations; callers may lower it. This is an explicit native source
producer, not a Python Iterable or reflection adapter. It changes only
how caller declarations enter the existing typed preparation path.
