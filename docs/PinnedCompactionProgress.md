# Pinned compaction progress

Exact source: openai-python pinned commit
`3e432ed070623e8b2ea7e131d06b297ca0d36b73`,
`tests/lib/responses/test_compaction_progress.py`,
SHA-256 `2e6f5f7235a2b9cf4e7a592524af3c0f2d3ec1d361129d0ad088a1e681f9fd75`.

Three native fixtures cover zero/two progress events in the actual
compatible HTTP SSE collector, preservation of the response snapshot value
under the progress events, and binary receipt through actual injected trusted
socket with stable/beta typed event projection (beta agent metadata). The
first and third exercise both ordinary and structured task invocation. Native
snapshot value equality substitutes for Python object identity; stored raw
wire is compared explicitly. No live connection or compaction execution.
There are no production changes. Three exact native tests passed.
