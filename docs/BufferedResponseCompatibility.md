# Explicit buffered response parser compatibility

The ordinary typed SDK remains strict. A caller can explicitly choose
a bounded compatible buffered JSON or boolean parser, or a typed native
model with optional text fallback for an explicitly non-JSON content
type. Status errors still use the shared bounded error contract; response
metadata remains separate from the decoded DTO. The SDK neither resends
the request nor changes a previously captured result.

The JSON parser accepts UTF-8, UTF-8 BOM and UTF-16 LE/BE BOM; invalid
encodings, unsupported UTF-32, malformed UTF-16 surrogate pairs,
duplicate fields and malformed JSON remain explicit native errors.
A finite wire/decoded size, depth and node bound applies. JSON numeric
lexemes remain exact when using the raw Value; no f64 approximation is
introduced for the pinned 2^80 value or Decimal spelling. A caller can
set a finite per-decode integer digit limit; it does not modify global
process settings.

Exact pinned fixtures include all eight case/whitespace boolean forms,
caller-owned foo/bar model, separate request ID metadata, explicit
non-JSON response text fallback, 1 MiB image payload with emoji in
three pinned encoding variants plus big-endian UTF-16, exact wide
integer and decimal lexemes, and the 640/641 digit boundary. Python
Pydantic base classes, runtime generic/Annotated reflection, decoder
monkeypatch proxies and permissive unpaired-surrogate/duplicate-field
fallback behavior are not reproduced. The original strict typed parsing
API is unchanged. Source: [pinned response tests](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/test_response.py).
