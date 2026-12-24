# Advanced operation wire validation

The Advanced route registry links every prepared binding (316 pinned API index entries and the two source-declared deprecated beta Realtime methods) to the exact pinned synchronous Python method's verb, path, transformed JSON request body and returned JSON type or page envelope. The source pin is `3e432ed070623e8b2ea7e131d06b297ca0d36b73`. This opt-in layer does not change existing route methods.

Pass the local contents of [AdvancedOperationWires.json](AdvancedOperationWires.json) to `AdvancedOperationWireCatalog.New`. Its `Contract("RealtimeClientSecretsCreate")` returns the source-qualified operation metadata, declared query and path names, and exact request/response schema root names. The registry never fetches a schema or opens a path itself. Only pass the reviewed, pinned catalog distributed with the SDK; it is source data, not a trust boundary.

For a prepared `AdvancedCall`:

- `CheckOperationRequest(catalog, binding)` checks the HTTP verb, prepared route template and actual encoded JSON body without sending. JSON presence, literal and nested variant checks, duplicate keys and bounded validation reuse the shared Advanced wire registry. Unknown fields remain preserved by default; strict callers can opt into rejection.
- `DecodeOperationChecked(catalog, binding)` additionally sends the real prepared call and validates its bounded, original JSON result bytes or source-specific page envelope. `DecodeOperationValue<T>` projects that already-checked result into a Blood JSON type. Keep the lossless checked result if exact extras or missing/null presence matter. These helpers refuse known SSE routes and requests explicitly marked as streams.
- `RawOperationChecked` validates the request before normal raw HTTP dispatch (response status/body remain governed by the existing transport).
- `OpenOperationChecked` validates the request and transfers the live body handle to the caller; it does not parse streams or validate raw response bytes. Close or consume that handle.

Coverage is 318 operation contracts with 412 JSON roots and 2,980 nodes: 109 JSON-only request bodies, three conditional JSON/multipart bodies, one SDP/multipart body, 205 without a modeled request body; 233 JSON, 67 paginated JSON, six raw, eleven empty and one SSE result. Some JSON methods can select an SSE transport with a stream flag, so buffering helpers refuse that selection. No-body contracts reject attempts to supply a JSON body via this strict path; the ordinary extra-body API remains available.

Multipart and SDP are explicit unchecked content alternatives; this validator does not inspect their bytes, represent FileTypes as JSON, read named files, or claim server upload validity. Query keys and parameter names are metadata only, not a substitute for query-value validation or the server's own cross-field and business rules. Parameter serialization defaults, Python runtime-specific object conversion, asynchronous semantics and live/native TLS interoperability remain separate concerns. Use the actual prepared route methods rather than fabricating requests.

## Reproduce the source audit and fixtures offline

Run `python tools/Advanced/RenderOperationWires.py --source /path/to/verified-pinned-archive.tar.gz --check`. This validates the SHA-256 archive (or clean exact checkout), parses the AST without importing upstream, reconciles actual sync resource dispatch against the SDK binding list, audits 109 request and 288 response or page-item DTO wire field sets and omission markers (including four source-declared vault metadata factory defaults), and compares generated catalog and fixtures byte-for-byte.

Run `python tools/Advanced/VerifyOperationWires.py --blood /path/to/pinned/blood` to verify 4,921 source-derived positive, union/page-item, required omission, required/optional nullability, literal/discriminator and unknown-field assertions. This verifier compiles the exact SDK validator in an isolated local native package, without network calls or credentials. The normal SDK native tests also exercise the operation guard through actual stub routes, including paginated and raw/SSE ownership behavior.
