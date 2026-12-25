# Explicit visible response snapshots

Reference: openai-python pin `3e432ed070623e8b2ea7e131d06b297ca0d36b73`,
`tests/lib/responses/test_null_output_items.py`. The literal source extractor
requires its exact SHA-256 and interprets only restricted constant/control-flow
AST nodes; it never imports or executes the Python SDK or its test suite.

The opt-in visible snapshot stream separates the original event wire
from the loose projected event and the bounded indexed accumulator. Null or
missing output-item-added events do not emit a managed event or erase an
existing item. Sparse indices are supported without allocating index-sized
arrays. A missing or null lifecycle output is distinct from a supplied empty
list; a completed output may recover previously completed items, reject absent
unfinished items, or present its own authoritative list. An intermediate
failed or incomplete snapshot can be observed while later input continues.
A caller can explicitly require a completed snapshot.

The existing strict collectors, canonical codecs, raw transport, and native
security defaults are unchanged. Original event payloads retain unknown
metadata. Captured values are owned. Python reflection/mutable attribute
overrides are not emulated. The native test fixture observes the caller's
owned copy; it does not claim equivalence with monkeypatching a Python event
object. The explicit result enum and typed diagnostics differ from Python's
RuntimeError wording. No provider calls or credentials are used.

Verified fixture inventory: fifteen pinned definitions, 58 distinct literal wire
sequences, actual direct and bounded native-task runs, explicit source
assertion transcription, raw frame checks, typed error category, retained
sparse index/identity/text/function call arguments, lifecycle projection,
request count and body closure. 15/15 native source-linked cases passed, plus two native admission/closure policy cases; the source monkeypatch case remains partial.
