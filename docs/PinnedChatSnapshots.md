# Source-pinned Chat snapshots

These offline native fixtures replay actual recorded response JSON and SSE bytes
from `openai-python` commit `3e432ed070623e8b2ea7e131d06b297ca0d36b73` (the
archive hash is retained by the three corresponding inventories). No upstream
Python SDK code is imported or executed and no provider is contacted. The
fixture generators recover request literals, original response bodies and SSE
external snapshots from the pinned archive; SSE external snapshot names must
match their SHA-256 exactly. The source's `print_obj` snapshots are interpreted
only as data through a restricted AST traversal, with explicit fixture-native
models and schemas. For rich's line-wrapped raw content, exact bytes come from
the recorded wire rather than reconstructed display text.

- Eleven ordinary structured-completion scenarios exercise real typed request
  planning, helper headers, strict tools, typed output and nested models.
- Eleven typed streamed scenarios exercise 376 recorded chunks and 756 expected
  events through fragmented stub SSE; raw chunks, event order and fields,
  complete JSON prefixes, done events, source-pinned parsed values, current and
  final snapshots, strict and nonstrict tools, and closure are checked.
- Three additional source-pinned scenarios cover streaming length failure,
  independently feeding recorded raw chunks through the typed accumulator, and
  nonstrict parse preflight that performs no HTTP request.

The typed fixture schemas describe the semantics of the source toy models;
Blood does not generate Pydantic title/reference metadata or Python class
identity automatically. Stream snapshots expose explicit native indices and
JSON prefix/arguments projections; callers can decode registered argument
shapes into their own typed models. Incomplete scalar prefix behavior and
Python exception-message/class identity may differ. The strict reader requires
`[DONE]`; loose malformed typed chunks, Pydantic field-set bookkeeping, and
unexpected future fields in typed state are not claimed equivalent here.

The generators support `--check` for byte-for-byte reconstruction against the
pinned archive. The corresponding Blood tests exercise only synthetic HTTP
clients, not live service or native TLS.
