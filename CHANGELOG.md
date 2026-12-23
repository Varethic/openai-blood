# Changelog

This file records noteworthy SDK changes. A version tag identifies a tested
development milestone; it does not establish production readiness or official
OpenAI SDK parity.

## [0.7.0] - 2026-12-24

### Added
- Advanced prepared calls across 318 route bindings supporting buffered raw and owned streaming responses, 62 next-page operations across four pagination protocols, five incremental SSE overloads, and additive request options.
- Injectable Responses WebSocket channel with explicit headers and fail-closed transport.
- 59 stable and 59 beta Responses SSE event discriminators with typed top-level event records; detailed Response envelope preserving arbitrary raw fields, typed input-token and compaction parameters.
- 132 Responses WebSocket server event DTO fixtures, five socket/transport validation cases, and 394 source-mapped Responses/Conversations polymorphic top-level shape classes/decoders with 397 codec/validation tests.

### Verification
- Blood 0.0.20: 1,216/1,216 integrated native offline tests (all-reaching), 8/8 independent external consumer tests; check/lint passed (28 upstream dependency advisories only).
- REST binding denominator remains 429/429 (427 distinct routes). Typed top-level shape coverage with selected dynamic nested values, offline sockets/SSE, not full Python nested schema, live native TLS/WebSocket or async parity.

## [0.6.0] - 2026-12-24

### Added
- Typed Images generation, edits and variations; Audio transcription, translation, speech, voices and consent operations; Videos create, edit, extend, remix, list, retrieve, delete, download and character operations.
- Multipart and binary transport, incremental SSE variants, bounded file upload/download, native cursor page walkers, raw sender and owned streaming response modes across 34 media operations.
- Exact pinned operation inventory and committed-source coverage checker: 429 named HTTP methods / 427 distinct verb-and-route pairs, plus two deprecated compatibility bindings outside the denominator.

### Fixed
- Allow zero-byte chunked upload completion and preserve explicit binary content negotiation.

### Verification
- Blood 0.0.20: 550/550 native offline SDK tests, 7/7 independent external consumer tests; check/lint passed (28 upstream-only advisories).
- Every pinned method has a concrete binding, not a claim of full Python behavior/schema, live provider, native TLS/WebSocket or async parity.

## [0.5.0] - 2026-12-24

### Added
- 318 advanced REST bindings, including 316 pinned upstream operations and two deprecated beta Realtime compatibility operations, across administration, Agents, Assistants/Threads, ChatKit, containers and skills, webhooks, Realtime/Live, Safety, Decisions and legacy Completions.
- Typed query, request, and top-level response records; explicit administration credentials and family-specific headers.
- Webhook signature and timestamp verification; fail-closed socket adapter with offline handshake and event fixtures.

### Verification
- Blood 0.0.20: 476/476 native offline SDK tests and 6/6 separate-package consumer tests; check and lint passed (28 upstream dependency advisories only).
- Route fixtures establish transport dispatch and decoding for the documented subset, not full Python semantics. No live network, native TLS/WebSocket, or async parity claim.

## [0.4.1] - 2026-12-24

### Fixed

- Files content retrieval explicitly requests application/binary, matching upstream behavior for both raw and legacy text access.
- Offline fixture asserts the Accept header and byte-preserving response.

### Verified

- 151/151 integrated SDK tests, 5/5 separate consumer tests, check passed and lint exit 0 (28 upstream-only advisories).

## [0.4.0] - 2026-12-24

### Added

- 46 typed Batches, Fine-tuning, Evals and Vector Stores HTTP operations, including jobs/checkpoints/permissions, graders, eval runs/output items, vector files/batches/search, typed query and page metadata.
- Seven vector file and file-batch create/upload/poll helpers, bounded concurrency and server polling delay hints.
- Eleven lazy typed pagers with retained filters, continuation cursors, retry-safe state and repeated-cursor protection.
- Safely allowlisted and validated upstream polling headers.

### Verified

- 151/151 integrated SDK offline tests, 5/5 separate consumer tests, check passed and lint exit 0 (28 upstream-only advisories).
- No live calls; dynamic heterogeneous fields and other cross-cutting Python SDK conveniences remain partly implemented.

## [0.3.0] - 2026-12-24

### Added

- Stable and beta Responses create/retrieve/delete/cancel/compact, input item listing and token counting; structured request inputs, raw JSON preservation, caller-supplied schema parsing and incremental SSE callbacks.
- Conversations and conversation-item create/retrieve/update/list/delete operations; typed headers and dynamic heterogeneous item payloads.
- Chat Completions incremental SSE callback streaming, usage chunks, cancellation and incomplete-stream handling.
- Embeddings with typed string/token input variants, float/base64 response vectors and base64 float32 decoding.
- Moderations typed text/batch/multimodal inputs, category decisions/scores and applied input modalities.

### Verified

- 78/78 integrated SDK tests, 4/4 separate consumer tests, check passed and lint exit 0 (28 upstream-only advisories).
- No new live calls. Callbacks are incremental over the supplied transport, not native TLS or Python async/context-manager parity. Nested dynamic fields and auto-pagination remain incomplete.

## [0.2.0] - 2026-12-24

### Added

- Files and Uploads/Parts typed operations, filtering, binary content and multipart uploads.
- Bounded file-processing polling, in-memory chunked upload completion and content provenance checks.
- Binary-safe multipart framing, metadata validation and boundary collision protection. See [Files guide](docs/Files.md).

### Verified

- 51/51 integrated SDK tests, 3/3 separate consumer tests, type check passed, lint exit 0 with 28 upstream-only advisories; Blood 0.0.20.
- No new live calls. Disk streaming, automatic page iteration and full SDK parity remain gaps.

## [0.1.0] - 2026-12-24

### Added

- Initial Blood-native SDK package in the openai namespace and an injected HTTP
  client, with HTTPS endpoint validation, bearer header authentication, typed
  errors, ordered query parameters, safe path encoding, GET/POST/PUT/PATCH/DELETE,
  explicit allowlisted headers, buffered raw bodies, and streamed body handles.
- Typed Models operations: list, retrieve and delete, with URL segment encoding,
  object validation and mock-backed route tests.
- Chat Completions HTTP operations: create, retrieve, update, list, delete and
  list messages. Text-input convenience types, stored objects, usage and output
  text extraction, plus explicit page-query support.
- Non-streaming text-input Responses baseline, typed request/response wire
  models, usage decoding and ordered output-text extraction.
- Organized source/model/resource directories, compiler pin and lock file,
  isolated unit/integration/resource tests, external consumer example, and
  architecture, compatibility, contribution and security guidance.
- Apache 2.0 license, independent-project attribution and Blood dependency
  notices.

### Verified

- Pinned Blood 0.0.20 and Clang 19.1.7, Linux x86-64: 42/42 SDK offline tests,
  2/2 independent external-consumer tests, type/ownership check passed.
- Lint exited 0; 28 advisories are in fetched upstream packages, none in
  the SDK. Windows source/manifest bytes were compared against tested files.
- Separate one-off Responses smoke through the SDK and an injected trusted TLS
  adapter previously returned OK; native Blood TLS was not used.

### Limitations

- Experimental developer milestone, not full openai-python parity. Chat/Responses
  typed convenience models cover subsets of wire schemas; the broader API,
  streaming event iteration, asynchronous/Python helpers and automatic pagination
  are not yet equivalent to the official Python SDK.
- Native Windows compiler execution remains unverified.
- Blood is pre-alpha; its TLS and cryptography are unaudited. Do not use native
  Blood TLS with production credentials.
