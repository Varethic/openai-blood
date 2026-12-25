# Bounded rich Responses WebSocket progress projection

The generator reads only the
exact pinned source AST of
tests/lib/responses/test_websocket_accumulator_rich.py and emits 28 literal
parameter variants (8 reasoning/summary/code, 15 status, 5 shell command/output).
Eighteen exact native fixture declarations cover these variants and additional
source-derived multi-event scenarios: content part replacement, queued
metadata, detached snapshots and authoritative lifecycle, neighboring text,
optional code seed and ignored unrelated events. Shell cases observe empty,
sparse and arbitrary-size lexical indexes; command replacement and optional
unmodeled item ID; late companion growth, removal and reset; invalid streams
without partial mutation; authoritative done arrays; 2,048 fragments with or
without a companion amid 64 unrelated items; 64 independent call/output bounds
and unrelated additions.

The candidate only aggregates fixed known provider event families. It matches
previously observed item identity and kind, except shell command events follow
the observed item index and never interpret an unmodeled item ID as routing
authority. Shell output progress is separate from the provider's original
flat array, does not seed or fabricate outcomes, and preserves authoritative
per-command arrays, observed stream data, raw future fields and earlier
independent snapshots. Companion call bounds refresh on growth, replacement,
lifecycle and explicit reset. Malformed input or out-of-range command indexes
cannot partially extend the other stream. No actual command, interpreter, file,
image, MCP or external tool executes; all these event values are inert.

Reasoning content does not become compact assistant message text. Explicit
bounded indexes, event limits and typed errors are intentional language
alternates, not Python's unbounded container/exception class behavior.
Three additional exact tool-identity fixtures cover source variants across absent, null, present and bootstrap IDs; family isolation and authoritative lifecycle. All 21 new rich focused native fixtures passed, as did check, lint, existing regressions and integrated public/full gates. Three exact Python exception-prose declarations remain partial. No live transport claim.
