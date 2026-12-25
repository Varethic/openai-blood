# Source-linked shared streaming delta semantics

Focused v0.29 native candidate. The fixtures use
`MergeAssistantDelta` directly for every 3/10/3 parameter variant from
pinned `tests/lib/test_streaming_deltas.py`, including duplicate indexed
fragments in the original list, initial missing/null/empty list state,
append-only primitive arrays, full non-indexed starting snapshots, scalar
count addition, discriminant replacement, nested function text concatenation
and invalid indexed entries. Inputs remain unchanged in the native value API.
The last definition is only partially compatible: the typed native
`InvalidIndex` error intentionally does not distinguish Python TypeError
and RuntimeError classes or their exact diagnostic strings. Existing bounded
sparse/negative-index and overflow refusal remains unchanged; these fixtures
never dispatch a request.
