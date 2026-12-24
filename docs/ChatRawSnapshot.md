# Raw-preserving parsed Chat stream snapshot

The existing strict final completion API remains unchanged.
`TypedChatParsedPullReader.NextEnvelope()` exposes one typed event and,
for Chunk events only, the original parsed SSE JSON object. The raw object
retains observed field presence, values, duplicate indexed tool-delta
entries and their order, while the snapshot may accumulate those deltas.
This is the original logical JSON node, not a promise of exact SSE bytes,
whitespace or transport framing. The reader retains at most one current
raw chunk alongside its bounded parser state.

Call `FinalSnapshot()` after the literal [DONE] marker, or
`GetFinalSnapshot()` to drain to it. The returned choice snapshots preserve
each actual choice index and optional finish reason. An incomplete sibling
choice is not fabricated into a completed typed DTO. Strict `Final()` and
`GetFinalCompletion()` still require a representable finished aggregate.
Failed or truncated streams cannot become final snapshots. Callers continue
to own and close the native linear reader.

The source-derived fixture covers the six pinned duplicate-tool scenarios
(initial, after-role, empty, new-choice, existing-tool, parallel), observable
argument fragment order, exactly one done event, typed caller decode, final
tool IDs/arguments and raw chunk equality. No automatic tool execution,
Python object identity, or live server compatibility is implied.
