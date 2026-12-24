# Explicit loose embedding post-parser

The ordinary `EmbeddingVector` and `EmbeddingResponse` codecs remain
schema-strict, reject malformed or nonfinite base64 vectors, and expose
`GetFloats`. The separate `ParseLooseEmbeddingWire` helper is an opt-in
wire view for compatibility with the pinned Python embedding post-parser.
It never sends a request and returns both original text/JSON and an
independent parsed JSON view.

- Explicit float, base64, or parser-only null policy leaves valid JSON
  unchanged, including opaque malformed encoded strings and empty data.
  Parser-only null is not accepted as a new API request encoding.
- Implicit encoding requires nonempty data, decodes only string embeddings
  as bounded little-endian finite float32 arrays, and retains every non-string
  vector, JSON number spelling, usage field and provider extra as observed.
  Explicit raw values are not silently presented as valid typed vectors.
- Duplicate keys in objects the implicit parser rewrites are rejected; no
  ambiguous `data` or `embedding` member is selected. Explicit passthrough
  is not schema validation.
- `TypedEmbeddingPlan.ParseLooseRawResponse` binds the policy to its
  original request preference, preserves byte caps and HTTP failure
  status, and never resends the request.
- `LooseEmbeddingWireReply.Strict` explicitly requests the normal typed,
  validated response view; it can fail for otherwise preserved raw values.

This is scoped native behavior, not implementation of Python object identity,
NumPy discovery, Pydantic unchecked attribute construction or arbitrary
numeric coercion. No network or credentials are used by the pure parser.
