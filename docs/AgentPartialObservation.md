# Agent root observation retains bounded partial results

Preserve successful root results
without storing a duplicate partial message collection. Failed, cancelled,
incomplete, caller-stopped and requires-action outcomes expose completed
non-commentary partial messages and actual unresolved required actions.
With explicit `retainReadFailure` enabled, read/parse failure produces a
redacted typed `observationFailure` and incomplete result with the bounded
already-observed payload. Default existing fail-fast reader errors remain
unchanged. No replay, reconnection, automatic submission, or arbitrary tool
action. Source fixtures verify exact body read counts and closure,
including one actual accepted body read error after one completed message.
No Python exception identity or raw-iteration continuation after root boundary
claim.
