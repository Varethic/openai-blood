# Changelog

This file records noteworthy SDK changes. A version tag identifies a tested
development milestone; it does not establish production readiness or official
OpenAI SDK parity.

## [0.32.0] - 2026-12-26

### Added and fixed
- [Visible response snapshots](docs/ResponseVisibleSnapshot.md) explicitly separate owned raw event wire, loose projected lifecycle and bounded sparse state. Null/missing item-added events stay invisible without erasing real items; exact missing/null/explicit output, provisional failure/incomplete, immutable response identity, sparse index collision, unfinished output validation, exact text/argument deltas, future metadata, caller stop, cancellation and handle closure verified. Existing strict collectors and raw transport remain unchanged.
- [Explicit provider-completed read history](docs/ResponseRunnerHostedRead.md) validates and retains inert completed web/file search payloads, reasoning history and opaque compaction replay (explicit opt-ins), before any dependent local function or recorder continuation. Exact raw metadata, isolated declaration admission, one closed request on invalid sibling, and completed-boundary restoration without repeated pure callback. No hosted tool execution, browser, external file/URL read, context-budget/eager/streaming effect claim.
- [Compaction progress](docs/PinnedCompactionProgress.md) exact zero/two SSE progress, untouched accumulated value, native stable/beta binary socket projection and beta agent metadata with an injected trusted adapter.
- Reassessed 26 already reviewed exact SDK-facing source definitions: 20 newly wholly verified native alternatives and six still partial. No new definition, eligibility or N/A change. Every 6,078 SDK-facing definition remains individually reviewed; this is not implementation completion.

### Verification
- Blood 0.0.21 / Clang 19.1.7 Linux: **9,357/9,357 fresh SDK native**, **131/131 independent public consumers**, 28/28 exact new focused, 97/97 affected existing regressions, 6/6 actual synthetic localhost HTTPS/WSS. Zero failed/cache/skip/refused; full check/lint0 (192 advice only). Four exact locked dependencies, 321 symbols/131 groups (all319 prior exact); two new exact literal generators, 372 Advanced generated artifacts deterministic; audit7+6 and native shard accounting4. 429/429 REST names/427 pairs (+2 deprecated), 30 helpers/29 bindings, 1,216 direct+36 alternate=1,252 references. No full Windows native/live production TLS claim.
- Whole-definition SDK-facing floor **4,350/6,051 = 71.888944%** (6 strict,4,344 alternate; 1,008 partial, 557 missing, 136 reviewed unverified, zero not reviewed; 27 justified N/A). All6,078 SDK-facing definitions individually reviewed. Entire 4,350/6,395 = 68.021892%, 6,204/6,422 reviewed; remaining218 separately scoped examples/repository. All3,793 generated definitions native alternate; 90 source-only obligations unchanged.

## [0.31.0] - 2026-12-26

### Added and fixed
- [Safety case retrieval](docs/PinnedSafetyCases.md) permits an encoded literal percent only at the final path boundary, without permitting nested/nonterminal percent escapes or traversal. Exact case ID, strict/raw unknown fields, ordinary credential and no admin fallback verified. [Credential wire and redacted display](docs/PinnedEnvironmentCredentials.md) cover exact create/rotate/static/MCP synthetic auth variants, actual typed/raw metadata, safe trace and redacted request/response Show; explicit caller JSON unchanged.
- [Compaction trigger IDs](docs/PinnedCompactionTriggerIDs.md) preserve omitted/null/empty/value membership across stable/beta create and retrieve; [Agent environment events and history session tools](docs/PinnedEnvironmentEvents.md) preserve exact reset/suspended/expired and memory/history alias source cases. [Live sideband](docs/PinnedLiveSideband.md) preserves all eleven typed/raw frames, including intentionally minimal close and future fields. [Small wire cases](docs/PinnedSmallWireCases.md) verify SVG reasoning, native typed tool constructor and mixed Realtime references.
- [Owned stream projection](docs/PinnedStreamProjection.md) offers explicit legacy domain-error vs events delivery, optional synthesized event/data and raw originals; completed Agent result survives later domain error, HTTP/JSON/read failures stay distinct and close. Existing strict typed readers unchanged. [Realtime offer](docs/PinnedRealtimeOfferRetry.md) keeps encoder-owned Content-Type and explicit opt-in idempotent mutation retry, preserving exact bodies. [Native HTTP adapter](docs/PinnedNativeHttpAdapter.md) and real locked [compressed response decoding](docs/PinnedCompressedResponses.md) test literal wire, timeout, gzip/deflate failure closure and no replay.
- [Foreground owned runner output](docs/PinnedRunnerOwnedOutputs.md) permits opt-in bounded text-part outputs and exact compaction hints with durable receipt/restore validation; original string-only callbacks remain. [Caller-owned synthetic PCM](docs/PinnedPcmCapture.md) preserves exact interleaved five sample formats and 24kHz WAV output in memory without accessing audio devices or files. No hosted tool, browser, real credentials, local device or live provider actions.
- Reviewed all 98 previously unreviewed SDK-facing definitions: 29 new whole native-alternate, 41 partial, 9 missing and 19 reviewed unverified. No eligibility or N/A change. All 6,078 SDK-facing definitions now individually reviewed; this is review completion, not behavior completion.

### Verification
- Blood 0.0.21 / Clang 19.1.7 native Linux: **9,329/9,329 fresh SDK**, **128/128 independent public consumers**, 34/34 new exact focused, 154/154 affected existing regressions, 6/6 synthetic localhost HTTPS/WSS. Zero failed/cache/skip/refused; full check/lint0 (192 advice only). Four exact locked dependencies, 319 runtime symbols/128 source groups (all315 prior exact); four new exact source generators, 372 Advanced generated files deterministic, audit7+6 and native runner4. 429/429 REST names/427 distinct pairs (+2 deprecated extra bindings), 30 helpers/29 mapped bindings, 1,216 direct+36 alternate=1,252 references. No full native Windows/live production TLS claim.
- Whole-definition SDK-facing floor **4,330/6,051 = 71.558420%** (6 strict,4,324 alternate; 1,007 partial, 565 missing, 149 reviewed unverified, zero not reviewed; 27 justified N/A). All 6,078 SDK-facing definitions reviewed, not all behavior implemented. Entire 4,330/6,395 = 67.709148%, 6,204/6,422 reviewed; remaining218 separate example/repository cases; all3,793 generated definitions verified alternate. 90 separate source-only obligations unchanged.

## [0.30.0] - 2026-12-25

### Added and fixed
- [Bounded rich Responses WebSocket progress](docs/RichResponsesProgress.md) projects reasoning content/summary, code, status, inert shell command/output and exact raw future fields. Twenty-eight deterministic literal variants, immutable input and detached snapshots, authority and command-bound refresh, sparse lexical indexes, invalid-no-mutation, 2,048-fragment and 64-independent-group bounds, and absent/null/present tool identity across families. No shell or external action executes.
- [Typed request routing](docs/TypedRequestRouting.md) prioritizes model, applicable stream and service_tier before large typed input/messages for Chat parse and stable/beta Responses without rewriting caller raw JSON; preserve explicit false/null. [Conversation cursor](docs/PinnedConversationLazyCursor.md) verifies distinct top-level last_id, retained limit/order, no prefetch and terminal no-third-call.
- [Pinned organization usage and key/subagent fields](docs/PinnedUsageWire.md): actual exact cache-read zero/null/omitted, all three completion windows, opaque query cursor and admin/beta metadata. [Agent message text](docs/AgentMessageText.md), [domain error events](docs/PinnedAgentErrorEvents.md), and [spend controls](docs/PinnedAgentSpendControl.md) preserve exact output projection, raw unknown/error/budget/idle events and nested nullable limit wire, direct and native task where applicable.
- [Decisions checked raw prompt cache](docs/DecisionWireReplay.md) validates source-derived exact nested requests and preserves original raw membership, null, omission and loose response usage. Explicit prepared planner grants no dispatch or action.
- Reviewed 102 previously unreviewed pinned definitions and reassessed 25 previously unverified rich progress rows; 39 new complete native-alternate definitions among 127 reviewed or updated cases. No N/A or eligibility change. Browser and socket source reviews identify actual missing/partial capability; no credit from inert wire DTOs, no auto tools or browser effects, no Python reflection or native-live TLS claim.

### Verification
- Blood 0.0.21 / Clang 19.1.7 native Linux: **9,295/9,295 fresh SDK** tests, **122/122 independent public consumers**, 37/37 exact focused, 201/201 fresh regressions, 6/6 synthetic localhost HTTPS/WSS. Zero cache/failure/refusal/skip; full check/lint0 (192 advice only).
- Four exact locked dependencies, 315 runtime symbols/119 source groups, all314 prior hashes and signatures unchanged and zero runtime drift. Three exact source fixture generators, 372 generated Advanced files deterministic, source audit7+6 and runner4. Verified 429 REST names/427 distinct pairs (+2 deprecated extra bindings), 30 helpers/29 bindings, 1,216 direct+36 alternate=1,252 type names. No full native Windows/live/production TLS assurance.
- SDK-facing whole-definition evidence floor **4,301/6,051 = 71.079160%** (6 strict,4,295 native alternate; 966 partial, 556 missing, 130 reviewed unverified, 98 not reviewed). Overall 4,301/6,395 = 67.255668%; 6,106/6,422 reviewed; all3,793 generated definitions complete native alternate. 90 separate source-only obligations outside definition denominator.

## [0.29.0] - 2026-12-25

### Added and fixed
- [Agent session checked update wire and state projection](docs/AgentSessionWire.md): fifteen exact nullable and omitted update bodies, three expiration states, five raw access-program variants and minimal nullable prompt-cache/approval metadata. No capability activation or tool execution.
- [Explicit registered Agent foreground function stream](docs/AgentRegisteredFunctionStream.md): observed-root-bound caller-controlled resolution, bounded immutable receipt, safe duplicate JSON text/object argument equivalence, changed same-ID arguments refused before callback or result dispatch. Only exact known-pending 400 permits bounded identical-key retries; uncertain delivery has no automatic replay. No automatic external tools.
- [Exact token and cursor progress](docs/AdvancedTokenPageBehavior.md): only explicit token continuation may advance an empty page, matching core cursor behavior. Verified actual environment, memory/history, root turn and health pages. [Cost-family and vault query fidelity](docs/UsageCostsQuery.md) preserves empty metadata string, rejects explicitly empty model-family arrays before dispatch, and retains raw nullable billing dimensions.
- [File processing](docs/PinnedFileProcessing.md), [shared streaming delta variants](docs/PinnedStreamingDeltaSemantics.md), and [pure bounded URI path templates](docs/PathTemplate.md) reproduce pinned portable cases while retaining stricter native deadlines and path/origin safeguards.
- [Request-owned provider socket credential](docs/ProviderSocket.md): actual all-seven trusted WebSocket upgrade interleavings with received future frame, source-matched HTTP A/B isolation, explicit empty credentials/protected headers fail closed. No implicit credential reuse or native-live WSS claim.
- Reviewed 50 previously unreviewed pinned definitions and reassessed four earlier partial rows; 34 new complete native-alternate definitions among 54 reviewed or updated cases. No N/A or eligibility change. Source-specific Python overload reflection, mutable authentication hooks, automatic Agent callbacks and arbitrary/live tool execution remain incomplete or intentionally stricter.

### Verification
- Blood 0.0.21 / Clang 19.1.7 native Linux: **9,258/9,258 fresh SDK** tests, **116/116 independent public consumers**, 38/38 exact focused, 99/99 fresh regressions, 6/6 synthetic localhost HTTPS/WSS. Zero cache/failure/refusal/skip; full check/lint0 (192 advice: 191 prior plus one compiler-required fixture service-wiring advisory).
- Four exact locked dependencies, 314 runtime symbols/112 source groups, all309 prior hashes and signatures unchanged and zero runtime drift. Three exact source fixture generators, 372 generated Advanced files deterministic, source audit7+6 and runner4. Verified 429 REST names/427 distinct pairs (+2 deprecated extra bindings), 30 helpers/29 bindings, 1,216 direct+36 alternate=1,252 type names. No full native Windows/live/production TLS assurance.
- SDK-facing whole-definition evidence floor **4,262/6,051 = 70.434639%** (6 strict,4,256 native alternate; 931 partial, 504 missing, 154 reviewed unverified, 200 not reviewed). Overall 4,262/6,395 = 66.645817%; 6,004/6,422 reviewed; all3,793 generated definitions complete native alternate. 89 separate source-only obligations outside definition denominator.

## [0.28.0] - 2026-12-25

### Added
- [Parsed Agent output](docs/AgentParsedOutput.md) with retained raw completed result and typed/redacted parse reasons; [partial observation](docs/AgentPartialObservation.md) preserves bounded prior root messages and actionable results after an actual read failure, without changing fail-fast defaults.
- [Exact source-derived Agent and Responses strict schema parity](docs/AgentOutputSchemaParity.md): 26 canonical schema inputs across 18 pinned source definitions, independent pinned Pydantic 2 oracle, real typed native map/default/dataclass projections and three actual schema-rejection request/response cases. Explicit schema/trait APIs, not dynamic Pydantic runtime.
- [Explicit bounded Agent function invocation](docs/AgentExplicitToolInvocation.md): caller-owned ledger, same call identity and receipt replay checks, typed arguments, callback effect retention, role/name/schema validation and redacted output conversion. No automatic tools or network effects.
- [Explicit trusted same-origin WSS redirect](docs/SocketSameOriginRedirect.md), [owned Assistant observer](docs/AssistantOwnedObserver.md), [decimal read-timeout header mode](docs/ReadTimeoutHeaderFormat.md) and [detailed workload issuer/API failure origin](docs/WorkloadDetailedCalls.md). Default credential, redirect and transport restrictions unchanged.
- [Complete function-runner structural preflight](docs/RunnerServerPreflight.md): incomplete output blocks sibling validation and effects; stateless hosted image generation refused before request or callback.
- Reviewed 109 previously unreviewed pinned definitions and reassessed 14 earlier incomplete rows; 46 new whole verified native alternatives among 123 reviewed or updated definitions. No N/A or eligibility change. Automatic tool dispatch, Python VM/reflection and late collection, unsupported hosted tools, HTTPX2 runtime identity and broader provider/transport behaviors remain explicitly incomplete.

### Verification
- Blood 0.0.21 / Clang 19.1.7 native Linux: **9,220/9,220 fresh SDK** tests, **108/108 independent public consumers**, 50/50 exact focused tests; check/lint exit 0 (191 advice only), exact four locked dependencies, 6/6 actual synthetic localhost HTTPS/WSS with 16 valid application requests and no invalid-peer application dispatch.
- All 306 prior runtime fingerprints unchanged; 309 compiler-resolved symbols in 104 source groups. 429 indexed HTTP names, 30 helper names, 1,252 indexed type references unchanged. Python audit7+6, native runner4 and three deterministic source-gate generators.
- SDK-facing whole-definition floor **4,228/6,051 = 69.872748%** (6 strict,4,222 alternate; 917 partial, 502 missing, 154 reviewed unverified, 250 not reviewed). Overall 4,228/6,395 = 66.114152%; 5,954/6,422 reviewed. All 3,793 generated definitions complete native alternate. 84 separate source-only obligations. Full 1:1 Goal remains open.

## [0.27.0] - 2026-12-25

### Added
- [Agents budget observation](docs/AgentBudgetObservation.md): explicit bounded foreground create/follow/turn observation, exact private/named budget frames and stable warning IDs, typed outcomes, contradictory/foreign identity guards and actual owned early termination. Exact direct/task cases and one nonstreaming raw creation without event-version header.
- [Checked Agent wire replay/default environments](docs/AgentDefaultEnvironmentFixture.md): strict pinned graph validation, exact omitted-versus-null request/response membership, native typed projection and raw preservation for retrieved Agent replay or default-environment clear. Blood 0.0.21's generic derived nullable decoder remains unchanged; explicit typed `Some(None)` or checked wire replay retains JSON null.
- [Safe SDK diagnostics](docs/SdkSafeTrace.md): explicit metadata-only HTTP and retry observation, valid opt-in bounded request ID, forwarding and ordered native batch results. No arbitrary URL, body, custom header, credential or exception disclosure; no ambient log switch.
- [Foreground Decisions runner](docs/DecisionForegroundRunner.md): bounded owned observation/answer validation, explicit caller choices and pure/synthetic callbacks, no default retry, exact metadata and raw extras, typed diagnostic stage/usage/timing, attempted/completed receipts and cancellation. No automatic external or hosted tool action or reusable concurrent admission claim.
- Review 116 previously unreviewed pinned declarations: 29 complete verified native alternates, 55 partial, nine missing, 23 reviewed unverified. No new N/A or denominator change; 54 Agents tool/file declarations remain explicitly reviewed but not complete.

### Verification
- Blood 0.0.21 / Clang 19.1.7 native Linux: **9,170/9,170 fresh SDK** tests, **100/100 independent public consumers**, 52/52 combined focused validation; check/lint exit 0 (191 prior advice only), exact four locked dependencies, 6/6 actual synthetic localhost HTTPS/WSS (16 application requests; invalid peers never dispatched HTTP).
- All 299 prior runtime fingerprints unchanged; 306 compiler-resolved symbols in 96 source groups. 429 indexed REST names,30 helper names,1,252 indexed type references unchanged. Python audit7+6 and native runner4, three deterministic source fixture generators.
- SDK-facing whole-definition evidence floor **4,182/6,051 = 69.112543%** (6 strict,4,176 alternate; 870 partial, 484 missing, 156 reviewed unverified, 359 not reviewed). Overall 4,182/6,395 = 65.394840%; 5,845/6,422 reviewed. All3,793 generated definitions remain verified alternate. 78 source-only cases independent. The v0.25→v0.26 eligibility change remains historical; v0.27's +29 whole verified uses the same v0.26 denominator. Not a functionality estimate or full parity certification.

## [0.26.0] - 2026-12-25

### Added
- [External storage/provider and key request contracts](docs/AdminExternalProtection.md): strict pinned tagged projection, explicit raw preservation, redacted display, exact admin-only bearer, four storage/three key inputs and two-page/OCI audit/raw/owned response tests. No provider driver or real credentials.
- [Explicit hosted clock receipts](docs/ResponseRunnerHostedTiming.md): opt-in foreground runner, bounded UTC Gregorian leap-day/fractional lexical checks, correlated calls/results and collision/malformed/mismatched receipt refusal before sibling effects, verified boundary restoration. No local clock execution, eager/stream runner or real hosted tools.
- [Caller-owned platform metadata](docs/SdkPlatformMetadata.md): exact pinned platform and architecture classifier, one explicit snapshot callback, immutable optional client copy/clear and actual HTTP diagnostic headers; no ambient OS file or fabricated Python metadata.
- [Configured owned Chat stream](docs/ChatOwnedStream.md): typed accepted-HTTP-body timeout phase, redacted request inspection, no reopening/replay after HTTP 200, exact first-event before/after exceptions and terminal/stop closure. Existing generic reader defaults preserved.
- Review 54 previously unreviewed definitions and upgrade one prior partial case. Twenty-six new and one existing whole native alternate verified, nine new partial, one missing, nine reviewed unverified. Nine individual Python-only reflection/import declarations are explicitly N/A, changing the SDK-facing denominator from 6,060 to 6,051; historical figures preserved and portable parts of mixed cases stay applicable.

### Verification
- Blood 0.0.21 / Clang 19.1.7 native Linux: **9,139/9,139 fresh SDK** tests, **96/96 independent public consumers**, 95/95 focused, check/lint exit 0 (191 prior advice only). Four exact locked dependencies; actual synthetic localhost HTTPS/WSS 6/6 with exactly 16 application requests and no invalid-peer HTTP dispatch.
- All 298 prior runtime fingerprints unchanged; 299 compiler-resolved symbols in 92 source groups. 429 indexed REST names,30 helpers and 1,252 indexed public references unchanged. Python audit7+6 and native runner4, deterministic admin generator verification. No entire Windows/native live provider audit.
- SDK-facing whole-definition evidence floor **4,153/6,051 = 68.633284%** (6 strict,4,147 native alternate; 815 partial, 475 missing, 133 reviewed unverified, 475 not reviewed). Overall 4,153/6,395 = 64.941360%; 5,729/6,422 reviewed; all3,793 generated definitions remain native alternate. 74 source-only cases separate, excluded from this denominator.

## [0.25.0] - 2026-12-25

### Added
- [Explicit provider and credential selection](docs/SdkProviderSelection.md): named injected provider presence, ambiguity and selected Azure/Bedrock auth precedence. No Python mutable singleton or generic cross-provider credential reuse.
- [Regional socket routing](docs/SdkRegionalSocketRouting.md): all seven residency values, immutable copy and explicitly separate WSS credential/header/query authority, no inherited HTTP credentials across origins.
- [Explicit Bedrock static sources](docs/BedrockStaticSources.md): foreground named environment snapshot and bounded caller-selected INI profile paths, scope-bound signer authority and real signed synthetic Models/profile rotation. Reject dynamic credentials, ambiguous/partial sections and malformed access-key identifiers; no botocore discovery, process, roles, STS or metadata.
- [Bounded raw socket recovery receipt](docs/SocketRecoveryReceipt.md): original text/binary opcode and bytes, valid UTF-8 textual inspection, redacted metadata, explicit definite-unsent tail vs unresolved offered frame. No automatic recovery takeover or uncertain replay.
- [Foreground realtime Translation session](docs/TranslationSocketSession.md): typed known events plus raw wire, finish once, malformed terminal handling, final audio and bounded explicit drain/cleanup. No auto-reconnect, background reader or production provider connection.
- [Audio format selection and deferred parsing](docs/MediaAudioFormatCompatibility.md): exact 13 formats, omitted/null defaults, five explicit fallback notices and raw/owned-open parse retaining original response; normal/raw/streaming and native task fixtures. No automatic Python logging or warning emission.
- 240 previously unreviewed pinned test definitions audited: 13 new complete native alternate, 82 partial, 144 missing (including 124 computer/browser driver/toolset behaviors), one reviewed unverified. [Computer/browser backlog](docs/ComputerBrowserParityRoadmap.md) separates synthetic driver admission, policy, bounded state and continuation from generated action DTOs. No actual browser/OS actions or live keys.

### Verification
- Blood 0.0.21 / Clang 19.1.7: **9,119/9,119 fresh native Linux SDK**, **92/92** independent public consumers, 27/27 focused, full check/lint 0 (191 advice only); four exact locked dependencies. Synthetic local HTTPS/WSS 6/6 and 16 valid application requests; invalid peers never dispatched HTTP. Zero failed/refused/skipped/cached native choices.
- 295 prior dependency fingerprints unchanged; 298 actual compiler-resolved symbols across 88 source groups. 429 HTTP names, 30 helpers, 1,252 indexed types unchanged. Behavioral/partition/native-runner Python units 7+6+4 passed. No complete Windows, production TLS/mTLS or live-provider proof.
- SDK-facing whole-definition strict plus explicit alternate evidence floor **4,126/6,060 = 68.085809%** (6 strict,4,120 native alternate; 807 partial, 474 missing, 124 reviewed unverified, 529 not reviewed). Overall 4,126/6,404 = 64.428482%, 5,675/6,422 reviewed; all 3,793 generated definitions retained as native alternate; 70 separate source-only obligations,18 individually justified N/A. This is not an estimate of total SDK functionality.

## [0.24.0] - 2026-12-25

### Added
- Explicit foreground Responses WebSocket named/default lane routing over a caller-trusted linear socket. Raw UTF-8/binary JSON, unknown event retention, finite lane/event/frame/byte budgets, reserved detached IDs, explicit lane-matching create and buffer-reference preflight, finite completed-response ID retention, exact matching terminal receipt and no uncertain-create replay. No background reader, reconnect migration, steering or managed buffer lifecycle.
- Split-phase outbound send reservations: owner/generation, outstanding offer charge, confirmed-write retirement, definitely-unsent FIFO restoration and separate uncertain frames. Explicit terminal seal drains unoffered tail and refuses later admission; actual native two-worker seal while a write is active, without holding a queue lock during transport.
- Explicit bounded selected Kubernetes mount and injected fixed Azure/GCP metadata subject plans with exact JWT/ID modes and query/header options. No ambient credential discovery, ordinary private-IP exception, real metadata or production identity claim. Existing trusted synthetic JWT exchange/cache and opt-in bounded OAuth rejection details, while default errors/display remain redacted.
- Exact native compact JSON fixtures for declared aliases, optional presence/default omission, nested shapes, required nullable fields and one-MiB explicit raw key. No Python Pydantic reflection, dynamic key coercion, naive datetime or surrogate/float error precedence claim.
- Reproducible [public consumer verifier](docs/Consumer.md) builds independent SDK/consumer package boundaries and exercises 82 published public-oriented regression fixtures and 4 new public-entry fixtures in bounded disjoint native shards.
- 87 exact pinned declaration reviews: 71 previously unreviewed and 16 previously missing WebSocket session definitions deepened. 27 newly whole explicit native alternates, 56 partial, 3 reviewed unverified, 1 missing.

### Verification
- Blood 0.0.21 / Clang 19.1.7: **9,092/9,092 fresh native Linux SDK** tests, **86/86** fresh independent public consumers, 96/96 focused fresh (30 new,66 related); full check/lint exit 0 (191 advice, no warnings/errors), four exact locked packages. The new generic fixture-only Copy advice reflects a deliberately generic payload type. Actual synthetic local HTTPS/WSS 6/6, 16 application requests; invalid peers never HTTP. No cached, skipped, failed or refused native choices.
- 290 prior runtime fingerprints unchanged; five actual new dependency calls captured (295 symbols,82 groups). 429 HTTP names,30 helpers,1,252 indexed public types unchanged. Pinned behavior audit, scope partition, and mutation units 7+6 pass. No production TLS/mTLS, real hosted inference, full native Windows or full Python-runtime claim.
- SDK-facing whole-definition evidence floor **4,113/6,060 = 67.871287%** (6 strict,4,107 explicit native alternate; 725 partial, 330 missing, 123 reviewed unverified, 769 not reviewed). Whole pinned inventory 4,113/6,404 = 64.225484%, 5,435/6,422 reviewed. Generated-resource definitions remain 3,793/3,793 explicit native alternate, not total SDK functionality; 18 justified N/A, 64 source-only cases separately.

## [0.23.0] - 2026-12-24

### Added
- Explicit foreground pure-handler Responses function caller-policy admission: omitted/null/explicit caller registry, direct/programmatic call metadata, captured declaration, checked before argument parsing and any sibling effects; policy included in durable checkpoint binding, completed imported history and exact raw replay preserved. Seven focused native cases; no stream/eager/hosted or automatic external effects.
- Bounded caller-fed Responses WebSocket accumulator with exact sparse decimal numeric positions (two 2,048-position source grids), detached snapshots, reset, raw terminal missing/null/list, basic message/text/logprobs/annotations/function/custom/MCP argument projection and retired-identity guard. Nine focused native cases. Not a full WebSocket session, multiplexed lane, overflow or rich progress implementation.
- Explicit bounded buffered response compatibility decode: exact eight bool forms, user-selected native model and explicit non-JSON text alternative, UTF-8/BOM and UTF-16 BOM both orders, 1 MiB Unicode and exact wide/decimal numbers, per-reader integer limit and strict malformed/duplicate rejection. Four native cases; no Python decoder monkeypatch/reflection.
- Three exact publicly pinned synthetic Bedrock SigV4 vectors (shared/static/session), payload and canonical request hashes plus exact authorization/date/token; validated explicit buffered Content-Length may be signed only when accurate and unambiguous. Reject protected aliases, duplicate/incorrect framing and unsafe transfer encoding. No ambient AWS credentials, live signing, or production crypto claim.
- Optional redacted native WSS initial upgrade classification sharing HTTP status kinds, explicit trusted captured rejection status/header/bounded decoded-body helper. Native runtime exposes rejected HTTP status but not its response headers/body. Preserve legacy coarse API and public WSS origin/no redirect rules, protect underscore/hyphen credential aliases and redact plan display. Actual synthetic localhost rejection cases added.
- Explicit X509 Host authority assertion, matching configured official host case/default port only; all six pinned mismatch inputs rejected before exchange/API. No raw caller Host override, arbitrary hook, custom origin, or real client mTLS. Explicit caller-selected UTF-8/Latin-1 native text decode retains exact bytes/encoding/metadata with bounded send and read; actual pinned X509 /text mock direct/task.
- Review 226 additional pinned declarations (116 X509, 88 Bedrock/Vertex/WS upgrade, 22 buffered response) and deepen existing accumulator/function runner evidence. No missing example app or Python runtime identity silently credited.

### Verification
- Blood 0.0.21 / Clang 19.1.7 native Linux: **9,062/9,062 fresh SDK** tests, 82/82 fresh independent public consumers; all 6/6 actual synthetic localhost HTTPS/WSS tests, exactly 16 application requests (13 rejections, three success flows), invalid peers never dispatched HTTP; zero cached/failed/skipped/refused. Check/lint exit 0 (190 advice only). Four official locked dependency hashes unchanged. Deterministic three pinned signer vectors reproduced; canonical audit/mutation units pass.
- 287 prior compiler runtime fingerprints unchanged, three newly exercised native error enums captured (290 symbols, 78 groups). 429 REST names, 30 helpers, and 1,252 indexed types retained. No full native Windows or production TLS claim.
- SDK-facing whole-definition verified evidence floor **4,086/6,060 = 67.425743%** (6 strict, 4,080 alternate; 669 partial, 345 missing, 120 reviewed unverified, 840 not reviewed). Generated resource test-definition stratum remains 3,793/3,793 native alternate; this is not total functionality. Entire inventory 4,086/6,404 = 63.803873%, 5,364/6,422 reviewed; eighteen justified N/A unchanged. 61 separate source-only cases, not added to the denominator.

## [0.22.0] - 2026-12-24

### Added
- Explicit source-pinned field-specific empty-path diagnostics on 233 Advanced planners and 32 specialized Media/Responses planners. Direct and task lanes check every 315 Advanced empty parameter, actual multiple-ID guard order, 17 paired Response and 16 paired Media groups (538 pinned definitions / 70 specialized individual assertions). Preserve legacy InvalidRequest, valid request and notice behavior.
- Complete the remaining 88 reviewed generated-resource whole-definition cases (42 Advanced warning paths, 34 Responses/Conversations paths, 12 Media warning paths) using exact source field and diagnostic wording before zero HTTP dispatch. All 3,793 **pinned generated-resource test definitions** now have verified explicit native-alternate evidence; this is not exhaustive runtime, live provider or total SDK parity.
- Shared protected header comparison normalizes underscore/hyphen credential aliases without renaming allowed custom wire headers. Exact pinned 14 X.509 spellings rejected before issuer/API dispatch, cloud signing aliases and parsed response metadata redaction checked. Explicit safe workload token decode reason API preserves existing coarse provider failures, exact Bearer/unsafe token cases, separate admin scope and foreign-target refusal. Thirty-one additional X.509 security definitions source-reviewed, remaining partial/missing/unverified; not a production mTLS guarantee.
- Legacy pinned Assistants polling retains the first suggested/fallback interval, explicit positive interval and poll helper headers, stops at requires_action without automatic submission. Synthetic direct/task fixtures cover six terminal states by three pinned delays (36 represented combinations), exact two GETs/one captured sleep, fallback/changed hints and bounds. Historical source compatibility only; caller option overrides and actual service availability are separate.

### Verification
- Blood 0.0.21 / Clang 19.1.7 Linux x86-64: **9,032/9,032 fresh native** SDK tests, zero cached/failed/skipped/refused; 76/76 fresh independent public consumers; 4/4 synthetic localhost native HTTPS/WSS; full check/lint exit 0 (190 existing advice only, no warnings/errors). Four official locked package hashes unchanged. No full native Windows or live-service claim.
- 284 previously resolved runtime fingerprints unchanged; 3 already exercised runtime API symbols additionally captured (287 total, 72 source groups). 429 REST names, 30 helpers and 1,252 indexed types retained. Exact deterministic 372 Advanced generated outputs, 233 path model groups, 32 specialized wrappers and 12 Response fixture artifacts reproduced; media input/notice catalog and 5 source guard mutation tests passed.
- SDK-facing whole-definition evidence floor **4,069/6,060 = 67.145215%** (6 strict, 4,063 alternate; 492 partial, 306 missing, 127 reviewed unverified, 1,066 not-reviewed). Generated 3,793/3,793 wholly native alternate (100% of this finite definition inventory, zero partial). Overall 4,069/6,404 = 63.538413%; 5,138/6,422 reviewed; 18 independently justified N/A. Source-only55 separate. No denominator change from v0.21. An evidence floor is not an estimate of total SDK functionality.

## [0.21.0] - 2026-12-24

### Added
- Source-derived explicit native deprecation notice inventory for 24 Advanced logical operations, exact pinned messages and prepared-call metadata preserved through composition without wire leakage. 66 direct/task fixture groups cover 248 warning definitions; 206 ordinary or stream definitions gain complete native-alternate evidence, 42 empty-path definitions remain partial for exact field-specific diagnostics.
- Configured `SdkClient.SendDiscard` for native unit-success results with bounded body/status/retry handling and owned-body closure. Six stable/Beta Responses ordinary delete definitions now use that result instead of a raw-response surrogate; 200 opaque, 204, and non-success status regressions verified.
- Explicit bounded raw incremental SSE decoder and owned HTTP visitor, separately from existing strict media defaults. Optional event name/ID, metadata-only frames, UTF-8 fragmentation, multiline/EOF/reset, early stop/closure, bounded event/byte counts and opt-in 64 MiB+1 event verified in direct and structured-task lanes. Twenty complete pinned raw streaming/framing cases; UTF-8 byte positions, Python decoder subclass behavior and unbounded input remain separate.

### Verification
- Blood 0.0.21 / Clang 19.1.7 Linux x86-64: **9,021/9,021 fresh native** SDK tests, zero cached/failed/skipped/refused, 72/72 fresh independent public consumer tests, 4/4 synthetic localhost native HTTPS/WSS fixtures; check/lint exit0 (190 advice only, no warnings/errors). Four official locked package hashes unchanged. No complete Windows suite, live-provider or audited production TLS claim.
- 284 compiler-resolved runtime symbols unchanged across 69 mapped source groups; 429 named HTTP methods, 30 helpers and 1,252 indexed public type references unchanged. Deterministic 371-output Advanced baseline, positive/path/SSE cases, Responses fixture regeneration, and notice/audit units passed.
- SDK-facing whole-definition evidence floor **3,981/6,060 = 65.693069%** (6 strict equivalent, 3,975 native alternate; 557 partial, 299 missing, 126 unverified, 1,097 not-reviewed). Generated API: 3,705/3,793 = 97.679937%; 88 partial. Overall inventory 3,981/6,404 = 62.164272%; 5,107/6,422 reviewed, 18 individually justified N/A. Added 232 wholly verified definitions. Re-review restored 11 former N/A mixed portable/identity cases as partial, changing the scoped denominator from 6,049 to 6,060. The published v0.20 historical denominator and result remain intact. Source-only cases tracked separately (52 total). This is a conservative evidence floor, not estimated total SDK functionality.

## [0.20.0] - 2026-12-24

### Added
- Complete source-pinned ordinary Advanced argument fixture matrix (479 literal groups, 2,222 pinned generated declarations), adding 431 previously unexercised native direct and structured-task groups. Exact request method/URL/query/body/header assertions, raw/open lifecycle and checked synthetic response decoding; separate specialized stream/SDP/multipart cases remain inventoried.
- Preserve explicit false/null/omission in five stream-capable ordinary Advanced request shapes, with buffered true refusal before dispatch and explicit owned SSE streaming instead. All 318 Advanced operations retain their source-derived graph contracts.
- Source-derived explicit native Media deprecation notice inventory for 15 logical methods, 13 ordinary plan stamps, typed checked-plan propagation and distinct alias/poll helper notices. All 100 pinned warning assertions covered by explicit lookup/metadata and 73 generated fixture groups; 12 invalid-ID declarations remain partial for exact Python diagnostic text. No ambient Python warnings, real retired service calls or wire injection.
- Recorded Chat source behavior fixtures: 11 exact completion and 11 exact SSE snapshots (376 raw chunks / 756 projected events), plus three edge cases. Typed/native raw payloads, partial and final snapshots, strict tool schema behavior and ownership remain explicit; no production transport changes.
- Durable [1:1 parity goal](docs/ParityGoal.md), source obligations and exact audited remaining-case checklist. Goal completion is distinct from name coverage and requires assertion-level evidence.

### Verification
- Blood 0.0.21 / Clang 19.1.7 Linux x86-64: **9,004/9,004 fresh native** exact SDK tests; zero cached, failed, skipped or refused. 69/69 freshly executed independent public consumer tests in a separate local dependency workspace, four synthetic localhost native HTTPS/WSS tests; full check and lint exit0 (190 advice only, no warnings/errors). Four official locked package hashes unchanged. No complete native Windows gate or live provider claim.
- Runtime audit 284 compiler-resolved symbols, 66 source groups, zero signature/definition drift for the previously resolved 284. Independent 429 REST names, 30 helpers and 1,252 indexed types (1,216 direct +36 evidenced alternate) unchanged. Deterministic generated 370-file baseline plus exact Advanced cases/operation-wire graph, Media notice generation and recorded Chat source extraction verified; generator and behavioral audit unit checks pass.
- SDK-facing exact pinned declaration evidence floor **3,749/6,049 = 61.977186%** (6 strict equivalent, 3,743 explicit native alternates; 742 partial, 297 missing, 124 unverified, 1,137 not-reviewed). Generated API strata 3,493/3,793 = 92.090693%; full inventory 3,749/6,393 = 58.642265%. 5,067/6,422 reviewed; 29 individually justified N/A. The release introduces 1,938 complete alternate definitions but corrects 42 historical path-case overcredits because the pinned methods also assert unimplemented Advanced deprecation warnings: net +1,896 over the published v0.19 ledger. Source-only capabilities separate (49 total). This is a conservative test-definition floor, not a total SDK/functionality or live-provider estimate.

## [0.19.0] - 2026-12-24

### Added
- Native typed Responses and Conversations request graph: 19 pinned roots, 239 concrete native model declarations, 249 documented aliases; 437 exact codec fixtures and 115 source-derived native route cases for 230 pinned sync/async resource declarations, including all 117 literal operation/path cases. Preserve signed query values, zero list limit, explicit stream false and beta header separation, native typed/raw/open ownership and structured task lanes.
- Explicit foreground pure-function Responses runner with bounded steps and response bytes, preflight validation, caller-provided handler/recorder, durable pending/receipt/checkpoint transitions, strict matching boundary resume and fail-closed handling of lost acknowledgment/cancellation. Does not automatically execute external or hosted tools; no Python runner/reflection equivalence claim.
- Raw typed Chat pull snapshots, single-pass tools, lazy structured Chat parsing and length details; explicit loose embedding wire parser with original/raw and normalized fields, preserving strict native embedding accessor. Model wire fixtures distinguish aliases, defaults, null and omitted fields.
- Explicit opt-in bounded redirects with original secure default retained. Same-origin retryable redirects enforce API prefix and no unsafe mutation replay without stable key; explicitly allowed cross-origin GET/HEAD never inherits credentials, private extension headers or body. Bedrock immutable, credential-free options preserve derived/explicit region URL provenance and reject old-origin credential reuse; no implicit AWS profile/ambient credential chain.
- Native retry raw and owned-open summaries with optional observer callbacks and typed serialized reasons, including incomplete error body and no-retry cases.
- Bounded pure explicit-clock Live transcript grouping state, Unicode acknowledgment handling, predecessor-linked append snapshots and validation. Advanced 36 additional ordinary positive native groups and 19 special multipart/SDP/SSE groups; no automatic live session or external action.
- Azure credential-free configured base URL inspection and immutable same-origin deployment copy/version behavior (36 pinned table cases); Media lifecycle direct/native-task tests verify FD closure and metadata. Added explicit isolated positive and three compile-negative Media/Azure static contract checks, verified on portable Windows. No implicit auth/redirect permission weakening.

### Verification
- Exact Linux Blood 0.0.21/Clang19.1.7 integrated native **8,542/8,542 fresh** zero failures, skips, refusals or cache; 51/51 independent native public consumer tests. Full check/lint exit0 (190 advice only, no warnings/errors). Local synthetic native TLS1.3 HTTPS/WSS 4/4 fresh, exactly three valid localhost application requests; invalid peer does not reach HTTP. No production TLS/mTLS or live provider claim.
- Independent exact native review on Windows portable 0.0.21/LLVM21.1.8: Core summary17 and redirect/Bedrock45 (including regression cases); Common67; Advanced positive36, Live39 and specialized19; Media lifecycle5 and Azure6. Responses codecs437, paired resource routes115 and bounded runner15 independently executed on Linux. Full integrated declaration inventory counts each case once and is not a sum of repeated gates. Full native Windows SDK suite remains unverified.
- Four official package lock hashes unchanged; 284 actual compiler-resolved runtime symbols across 63 source areas, 16 additions, every previous 268 exact signature and definition hash unchanged. 429 REST binding names / 30 helper names, 1,216 direct +36 evidenced alternate indexed type references =1,252, zero unreconciled. Exact Responses generated graph and request fixture bytes (21+12 files), Advanced special/stream and selected 48 ordinary case generator, Azure36 exact source cases reproduced. Both behavior validators and 7+6 mutation/unit tests pass.
- Pinned test declaration evidence audited 5,067/6,422 (78.90% reviewed), **1,853/6,393 =28.984827%** (six strict equivalent +1,847 idiomatic alternate, after29 individually justified N/A), 2,643 partial,398 missing,144 reviewed unverified,1,355 not reviewed. SDK-facing stratum excludes 236 example-app and108 repository workflow definitions from that narrower denominator: **1,853/6,049 =30.633163%**, strict6/6,049=0.099190%, 2,638 partial,297 missing,124 reviewed unverified and1,137 not reviewed. This is a conservative whole-definition verification floor, not an estimate of overall SDK functionality or live provider parity. See [BehaviorParity.md](docs/BehaviorParity.md) and [BehaviorScopes.md](docs/BehaviorScopes.md).

## [0.18.0] - 2026-12-24

### Added
- Exact generated behavioral fixtures against the pinned official Python source: Data 46 operation groups covering 416 declarations and 121 distinct requests (71 valid, 50 empty path checks), including direct, checked, configured typed/raw/owned-open and structured native tasks. Expose the 26 pinned route deprecation notices as explicit typed metadata; does not pretend to emit Python warnings. Route-aware configured Data client preserves singular vector batch wire compatibility, original record and details; exact polling/ingestion helper cases include creation-only options, time budgets, retries, cancellation and native worker-pool upload overlap.
- Media 73 generated argument cases (57 minimal/all-parameter positive cases, 16 empty path cases) with actual typed/raw/open/compatible stream and native worker lanes, plus 14 offline upload/Azure/poll/image cases. Configured bounded upload distinguishes actual byte integrity from explicit provider-declared metadata; never automatically replays mutation. Seven separate native tests exercise bounded immutable nested attachment extraction, original tree preservation, four array-key forms, explicit bytes, validation and residual JSON.
- Public native Responses typed stable/beta SSE/WS, native deep REST result/raw preservation and shared cursor helpers; ten exact isolated Windows-native fixtures passed. The separate full native request graph and 115 source-derived paired route fixtures remain outside this version pending complete codec gate.
- Advanced path preflight verifies 233 actual operation-level fixtures and all 315 distinct empty-ID cases in both direct and native structured-task lanes, zero dispatch/handles; 472 pinned source declarations. Positive pilot twelve literal pinned argument cases (56 source declarations) exercises real typed Automation and other wrappers, configured raw/open, checked response projection and native tasks. Fileless encoded SDP/multipart and optional attachment/default helpers, nine additional native cases, keep original strict APIs and credential guards. The frozen score intentionally excludes the new multipart whole-case promotions until the next evidence-ledger refresh.
- Common typed list requests preserve zero limits and metadata-root replacement, explicit legacy safety bounds unchanged; typed lazy embedding raw/open parsing bound to original encoding and closes exactly once; Chat length/content-filter diagnostics and moderation stream compatibility. Twelve source-derived API fixtures map 96 pinned declarations/24 input cases, plus independent fidelity/regression tests.
- Source-qualified scope audit partitions generated resources, SDK library/cross-cutting candidates, example apps and Python repository workflows without silently removing unreviewed or partial assertions. Audited an additional 191 previously unreviewed Core client, retry-observer and Bedrock test declarations, including concrete missing behaviors and intentional auth/transport safety limits.

### Verification
- Exact pinned Blood 0.0.21 Linux/Clang19.1.7 native SDK gate **7,836/7,836 fresh**; zero failed, skipped, refused or cached; 41/41 independent external public consumer tests fresh. Full check/lint exit 0 (190 advice, no warnings/errors), all four dependency locks unchanged. Local synthetic native HTTPS/WSS reverified 4/4, exactly three valid loopback application requests, no actual credentials/live provider/mTLS/production security claim.
- Independently isolated Windows portable 0.0.21/LLVM21.1.8 native exact reviewed subsets: Data61/61, Media87/87 + attachment extraction7/7, Responses10/10, Advanced multipart/attachment9/9, all freshly executed; these are not the full Windows SDK suite. Advanced path233/233 and positive pilot12/12, Common46/46 also passed targeted Linux review before integration. Final integrated native count is the exact declaration inventory, not a sum of repeated peer runs.
- Committed structural inventories unchanged 429/429 REST names (427 distinct verb/path pairs), 30/30 helper names, 1,216 direct +36 evidenced alternate all 1,252 public type references. All five Common/Data/Media/Advanced path and positive-pilot source-derived generators reproduce the reviewed artifact bytes. 7+6 Python behavior/scope validator tests pass. Runtime baseline 268 compiler-resolved symbols across 56 source groups, 21 new, every prior 247 signature and definition hash unchanged; zero drift; exact four-package dependency lock unchanged.
- Reviewed 4,920/6,422 pinned test definitions (76.61% review progress), 6 strict equivalent +1,353 verified native alternate = **1,359/6,397 =21.244333%** complete whole-definition evidence floor for the entire inventory, after 25 individually justified N/A; 2,962 fixture-backed partial,399 identified missing,175 reviewed unverified,1,502 not reviewed. In the separately stratified SDK-facing candidate universe, exclude 236 example-app and 108 Python repository-workflow declarations from that narrower denominator only; after 25 N/A, **1,359/6,053 =22.451677%** conservative wholly verified floor, strict 6/6,053 =0.099124%; 2,957 partial,298 missing,155 reviewed unverified,1,284 not reviewed. These are tested-definition evidence floors, not a claim about fraction of total SDK functionality or actual provider compatibility. No automatic credit for route/type mapping, source inspection, partial case or example-app semantics. See [BehaviorParity.md](docs/BehaviorParity.md) and [BehaviorScopes.md](docs/BehaviorScopes.md).

## [0.17.0] - 2026-12-24

### Added
- Reproducible source-qualified behavioral evidence audit against all 6,422 exact test declarations in 362 pinned upstream test files. Distinguish verified equivalent, verified idiomatic alternative, partial fixture-backed, missing, unverified, not reviewed and individually justified N/A. Include checked source-only obligations independently. No percentage inferred from endpoint/type-name coverage or fixture count.
- Explicit pinned query form serialization with repeated-array defaults and source null/empty-string handling, logical inner status-error projection preserving original envelope and redacted display, and opt-in pinned numeric/date Retry-After interpretation. Retain existing safe retry defaults, idempotency and deadline bounds. Translate all 48 pinned retry-overflow parameters (direct and native structured tasks where headers allow), six error-code values and native client copy/raw response cases; protect the HTTP field-value control boundary rather than silently accepting form-feed headers.
- X.509 issuer-specific bounded retry (two retries maximum), explicit per-phase capped timeout, positive finite bearer response validation, rejection of present non-Bearer token types and duplicate JSON fields, generation-aware fallback only to an unexpired cached token after transient proactive failure, invalidation on permanent rejection. Optional separate explicitly bound admin credential never borrows or refreshes a workload bearer; an admin 401 does not replay a static key. Trusted injected mTLS/issuer authority still required.
- Compatible Responses nullable text/content projection with preserved original wire and normalized strict snapshot adaptation; compatible media terminal/clean-EOF stream behavior opt-in, voice-sample omission and managed polling retaining created/last confirmed state, metadata, partial failures and configured client options.
- Actual pinned vector-store batch observed singular discriminator is accepted at the route compatibility boundary, preserving original raw result and response error payload; canonical generated codec remains strict. Exact create-and-poll creation-only prepared options, no mutation replay and preflight validation.
- Explicit webhook verifier failure stages, original timestamp and raw-byte signing checks, raw+typed verified event envelope, redacted ordinary endpoint representations while retaining explicitly requested raw JSON. Embedding billing in-memory pause/confirmation/probe coordination with scoped private aliases and exact mock denial evidence; no billing/cap/balance modification operation or automatic probe. Caller-controlled probes using a real credential can be billable; tests only use synthetic stubs.
- Reproducible opt-in local synthetic TLS1.3 HTTPS/WSS verifier, generating fresh one-day CA/leaf in isolated temp only, no machine trust changes. Actual native SDK prepared HTTPS response and owned body, wrong-host and untrusted-root failure, native beta Realtime WSS validated handshake, masked reply and close, wrong host rejected before upgrade. Exactly three successful localhost application requests in four native fixture tests; audited crypto, client mTLS, real provider and complete cross-platform transport remain unverified.

### Verification
- Exact native Blood 0.0.21 Linux/Clang 19.1.7 gate 7,397/7,397 all freshly executed; zero failures, skipped, refused or cache hits. Full check/lint exit 0 (159 SDK and 28 dependency advice, no warnings/errors); independent external public consumer 34/34 fresh. Four additional actual local native TLS/WSS fixture tests passed. Windows portable 0.0.21/LLVM21.1.8: three new exact isolated Response compatibility native tests passed, full reduced check and exact source/lock checks; no full Windows SDK native regression claim.
- Committed source inventories unchanged: 429/429 named REST methods (427 distinct routes), 30/30 helper names and 1,216 direct +36 documented alternate = all 1,252 indexed public references. Reference-type crosswalk exact. 247 compiler-resolved runtime symbols across 48 groups (17 additions; all prior 230 signatures and definition hashes unchanged); zero drift; four-package lock d714cc98afc9a8f564d93ba513e6a2f5039cf8b11949074715b9b223da5a6da0 unchanged.
- Pinned behavior ledger and seven checker mutation unit tests pass: 4,690/6,422 reviewed, 6 complete equivalent, 80 verified alternate, 3,539 partial with actual fixture references, 359 identified missing, 688 reviewed unverified, 1,732 not reviewed, 18 individually N/A. Strict verified floor 6/6,404 = 0.093691%; equivalent-or-alternate verified floor 86/6,404 = 1.342911%. These are conservative whole-definition evidence floors, **not** the percent of SDK functionality implemented or an estimated service compatibility rate. The 39 separately reviewed source-only obligations are not in this denominator. Larger generated resource matrices audited but not yet fully integrated are not promoted on this release. No real credentials, live providers, production TLS claims, CI or registry publication.

## [0.16.0] - 2026-12-24

### Added
- Explicit Vertex and AWS Bedrock client routing, origin-bound rotating bearer credentials, canonical runtime/mantle region/partition resolution, opt-in SigV4 signing with independent HMAC vectors and re-signing of permitted retries. Explicit OpenAI workload JWT/ID/X.509 exchange plans, scoped redacted token cache and generation-aware single refresh. X.509 requires injected trusted mTLS exchange and HTTP providers; no automatic credential discovery, certificate provision, or live service claim. The example environment file contains empty placeholders only.
- Source-matched Advanced operation validation for all 318 Advanced named routes (412 JSON roots, 2,980 nodes), prepared request body and route matching, bounded original response bytes, checked typed/raw/open results and explicit JSON/binary/SSE distinctions. Add guarded local path/directory/glob staging, destination ancestor/shared-idempotency preflight, explicit Agent native schema traits and original-byte webhook verification/typed unwrap.
- Managed Responses stream state, GET-only continuation and partial resume without replay, strict snapshot reconstruction, caller-defined typed answer schemas, partial function arguments and matching registered strict namespace tools. Add typed Chat pull/event readers, exact terminal and close handling, lazy typed item iteration, explicit typed tool binding/continuation, and deeper Common actual native codec source auditing.
- Pinned media response shape validation (47 canonical exports/aliases and nested rules), complete bounded duplicate-key/unknown subtree checking, typed lazy file/video/voice-consent item cursors, injected Azure Realtime socket/reconnect with fresh origin-bound credentials, shared Azure media prepared bridge, configurable bounded SSE parser and checked typed/raw media events supporting large image/audio payloads.
- Exact Data vector upload/attachment/polling with partial IDs on interruption; verified typed prepared transport observes effective defaults, omit/replace and query options; audited source discriminator mappings, 41 native tagged unions, and inherited metadata-root handling.

### Fixed
- Match pinned metadata query semantics: omission retains inherited root members, explicit null/empty removes them, a map replaces the complete inherited root; explicitly supplied raw extension query values remain available. Multipart null is omitted rather than sent as an empty field; JSON null and explicit empty strings remain distinct.
- Stable/beta Responses input-list continuation uses the final item ID, whereas Conversation pages use opaque last_id. Media paging preserves the separate pinned cursor conventions. Azure media custom headers obey the actual configured opt-in and protected names remain rejected.
- Preserve valid empty embedding vectors in implicit-format normalization as pinned; strict GetFloats still rejects an empty vector and malformed/non-finite values remain invalid. Concatenate indexed Chat tool ID fragments like source deltas while retaining strict stream integrity.

### Verification
- Blood 0.0.21 Linux x86-64, Clang 19.1.7, unchanged four-package lock d714cc98afc9a8f564d93ba513e6a2f5039cf8b11949074715b9b223da5a6da0: 7,272/7,272 exact native choices all freshly executed, zero failed/skipped/refused; independent external consumer 23/23 native fresh; full typecheck/lint exit 0 (159 SDK +28 dependency advice; no warnings/errors). A resource-killed overlapping check was not counted; the isolated complete check passed.
- The source-qualified type index remains 1,216 direct +36 alternate = all 1,252 references (zero unreconciled), 429/429 named REST methods (427 distinct routes) and 30/30 helper names. Actual Common native source audit checks 463 fields, 320 literal values, 31 unions/75 arms and nine controlled mutation cases. Data discriminator audit (29 aliases/41 unions), 46 exact prepared and direct native route plans, 23 request/47 response media schema roots, six request and six response Python generator tests and 318 Advanced route contracts (109 actual request and 288 result/page item DTO projections, four upstream defaults) all passed. The additional isolated native operation verifier passed 4,921 source-derived checks. Runtime baseline: 230/230 resolved across 39 scopes, 26 additions with all prior 204 fingerprints intact, zero drift.
- On the verified portable Windows compiler and LLVM setup, three new public Common consumer fixtures (pull stream, lazy cursor and typed tool) passed natively in an isolated prior SDK workspace with the reviewed Common overlay. Full Windows native regression suite, audited native TLS/WSS, live cloud provider service behavior, Python reflection/coercion and complete async/context-manager parity remain unverified. No real credentials, live calls, CI, dependency or global toolchain changes.

## [0.15.1] - 2026-12-24

### Changed
- Upgrade the pinned Blood toolchain from 0.0.20 to 0.0.21 (Linux compiler #ecd70744, standard store #84dcf744) and all four first-party HTTP/transitive packages (http, schedule, tls, tls.io) to upstream release commit 37743b769c9addf5c6ed0357caede6d6e8979992. Verified the official release archive and all four local package contents. Exact lock SHA-256 d714cc98afc9a8f564d93ba513e6a2f5039cf8b11949074715b9b223da5a6da0; dependency capability grants unchanged. No new dependencies or production transport claims.
- Review all 201 previously mapped compiler-resolved runtime definitions: 196 unchanged, five definition-only changes with identical signatures (Map.get, Bytes.push_bytes, Bytes.push_str, Shared.with_mutex, CancelSource.close), zero removed/unresolved/signature changes. Add three actual new runtime-symbol mappings and four direct regression tests; refreshed 204-symbol baseline has zero drift on pinned 0.0.21. Update official release notices and compatibility-facing documentation/tools.
- Replace two direct simulated-clock sleeps flagged by the new compiler lint in one rate-budget fixture with equivalent explicit simulated-clock advancement. Preserve all existing deadline and bound assertions. Use actual native PoolTasks in the cancellation regression after the upgraded compiler refused a deterministic VM-fiber probe; no refused run is counted as a pass.

### Verification
- Blood 0.0.21 Linux native, Clang 19.1.7: 7,054/7,054 exact compiler-native SDK test choices (all fresh); zero failed, skipped or refused tests. Independent public consumer 14/14 fresh; full check/lint exit 0 (155 SDK advice +28 upstream dependency advice; zero errors/warnings). Four direct standard library drift tests included.
- All 174 generated Common/Responses source/catalog/test files regenerate byte-exact; pinned crosswalk still 1,216 unique direct mappings +36 evidenced alternates = all 1,252 mapped names. Advanced 32,072 source-derived additional checks (3,649 named schemas) passed with the updated verifier. Data workflow and media/request generators, Common source metadata audit, and checker unit fixtures passed. Named method inventory remains 429/429 REST and 30/30 generated helpers.
- The official checksummed experimental Windows x86-64 compiler launches, passes a minimal offline lock/typecheck and 1/1 VM-mode smoke. After explicit approval, an archive-local checksum-verified LLVM/Clang/lld 21.1.8 plus existing MSVC/Windows SDK passed native C link/run and a minimal native Blood test 1/1. An isolated SDK source checkout (599 unchanged source blobs plus two version edits from v0.15, exact 0.0.21 lock) then passed full typecheck and 2/2 native external Responses codec/HTTP-stub consumer tests. Full native Windows SDK regression suite, audited TLS/WSS and live providers remain unverified. No real credentials, live requests, global toolchain changes or registry release.

## [0.15.0] - 2026-12-24

### Added
- Generic protected pagination: query/body continuations and origin- and prefix-bound next URLs, all four pinned cursor conventions, typed/raw/metadata page results, cycle detection and explicit finite resume. Configured-client/provider/observed structured native tasks preserve scope, order, failure, correlation and bounded cancellation; shared monotonic 429 budget with original bounded error preservation. Opt-in inherited custom headers can be selectively omitted without changing previous header omission defaults.
- Native Responses/Conversations Context and Event graphs: 866 + 411 emitted native records, unions, literals and transparent codecs, 705 + 109 compatible nested aliases, 2,360 generated native fixtures. Exact required/nullable/omitted request fields, typed nested wire structures and deterministic semantic ambiguity handling. Nineteen previously unreconciled indexed names resolved; all 1,252 public references now reconciled by source-qualified mapping, not claimed field/behavior parity.
- Caller-authored `OpenAIJsonSchema` trait and strict composition, lossless original JSON envelope, typed path/field/extra projection; independent Common AST wire metadata audit of 463 field and 320 literal occurrences.
- Exact data workflow support: verified typed/raw records and structured contract errors, retry and native task batches, eleven exact cursor/item pagers and two single-page vector iterators, six bounded read-only polls, two single-mutation create/poll helpers, eleven semantic checks and 243 record/45 union ModelExtra/FieldsSet inventories (399 typed fixture cases).
- Source-derived checked media request contracts covering 23 request/query roots from 33 pinned modules, 20 request-body and four query wrappers. Credential-free media prepared plans and bounded detailed byte/text/line readers, structured concurrent stream callbacks and rich errors; explicit ownership and no hidden replay.
- Trusted socket transport adapter with scoped WSS, bounded frames/queue/error/reconnect, separate from unverified native TLS. Explicit typed Agent tool schema and argument/result helpers, manual pending MCP/browser-origin/auth-cancel responses, exact correlation and no automatic tool execution/approval.
- Runtime compatibility baseline grows from 185 to 201 actual compiler-resolved symbols; all prior definitions/signatures unchanged.

### Fixed
- Video walking advances with pinned opaque `last_id`, not the final item ID, and stops on absent/empty cursor. Files and voice-consent walks retain their different cursor semantics.
- Exact and legacy vector polling reject an explicit zero poll-header interval before any upload, create or retrieve; zero total wait remains a separate option. Avoids mutation before discovering invalid header configuration.
- Source generation retains previous reviewed bytes while supporting semantically compatible reuse in the new graph and deterministic union selection. No unresolved annotation fallback in the accepted generated graphs.

### Verification
- Blood 0.0.20 Linux native: all 7,050 explicit SDK test declarations matched one-to-one with exact native compiler choices and executed fresh with zero failures, skips or refusals. Independent consumer package 14/14 fresh. Full check/lint exit 0; 154 SDK and 28 dependency advice, zero warnings/errors; unchanged package dependency lock and 201-symbol zero-drift runtime baseline.
- Exact public pinned regeneration reproduced all 174 Common/Responses generated source, catalog and test files (Context 69, Events 35). Data workflow generation and 4 Python fixtures, media request generation and 6 Python fixtures, Common 463-field/320-literal source metadata audit and 125-record/14-union known-field generator pass.
- 429/429 named REST methods (427 distinct routes plus two deprecated extras), 30/30 generated helpers (29 bindings), 1,216 unique direct declaration mappings and 36 exact alternate representations from all 1,252 pinned public indexed names, zero unreconciled. These are verified mapping and fixture counts, not complete Python/Pydantic coercion, reflection, async, context-manager, transport or live provider parity. Native Windows and audited production TLS/WSS remain unverified.

## [0.14.0] - 2026-12-24

### Added
- Explicit rotating `SdkProviderClient` with immutable validated origin, separate ordinary/admin credential scope, per-attempt resolution, static key convenience and opt-in `OPENAI_ADMIN_KEY`/`OPENAI_API_KEY` environment adapter. One explicit safe 401 generation invalidation/replay, including deadline and stable idempotency protections; no ambient credential discovery or native issuer exchange.
- Configured observed sends: typed retry timing/status/delay-source and completion events, redacted correlation, cooperative cancellation, distinct non-retried transport cancellation, buffered/linear body ownership. Native task/clock/HTTP effects explicitly injected. Exact pinned Chat parse/stream helper headers, strict explicit JSON Schema normalization, typed per-choice parse and 11 parsed SSE event forms, bounded partial JSON and no automatic tool execution.
- Managed Agents and Assistants linear SSE, subscribe-before-input, final/session/run correlation and delta accumulation, explicit manual function submissions/cancellation, no hidden remote action. Azure immutable validated defaults/copy/Realtime options, per-attempt credential rotation and one deliberate safe 401 refresh.
- Exact data static typed models (420 native declarations, 984 fields, 223 union arms, 208 literal values), 46 exact prepare+direct operations, mapped 512 transitive source names, request/result/nullable presence and pinned catalog preflight, explicit lossless record. The 49 actual mocked route and presence tests validate the public plans.
- Reproducible optional native sharding runner (exact one-to-one compiler choices and source fingerprint) and AST-only committed direct/alternate type crosswalk checker. Runtime drift baseline expanded by 53 actual compiler-resolved symbols to 185 (all previous 132 signatures/definition hashes unchanged).

### Fixed
- Functional TypedDict inherited `async` field in 16 canonical models and 70 erroneous strict required markers. Corrected 16 non-null checks, five vault credential metadata/default model projections and source-generated fixtures; 370 advanced generated files reproduce exactly, corrected strict wire registry validates 32,072 source-derived checks.
- Type audit now consistently treats five genuine Conversations content re-exports as alternate aliases of stricter canonical Responses declarations; Data adds 34 genuinely distinct direct mappings. No loss of representation reconciliation from the alias correction.

### Verification
- Blood 0.0.20 Linux native: all 4,522 explicit SDK test declarations matched exact compiler-native choices and every test executed fresh and passed; zero failed/skipped/refused. Independent public consumer 10/10 fresh. Check and lint exit 0; 141 SDK +28 dependency advice, no warnings/errors. Scoped 185 runtime signatures/definition hashes zero drift; unchanged dependency lock. Portable sharding tool 4/4 and runtime classifier 2/2 Python unit tests. Final whitespace-only test fixture normalization preserved the exact compiler graph; all four tests in that file passed again.
- Advanced 370 generated files and 3,649 named wire schemas exactly regenerated, corrected 32,072 additional validation cases passed. Data exact generator, 984-field audit, 46 route bindings, 512 source-name map and 9/9 Python fixtures passed; 429 native codec and 49 route tests included in integrated native suite.
- Committed 429/429 REST names (427 distinct routes and two deprecated extras), 30/30 helper names (29 bindings), 1,163 unique direct source-qualified declaration mappings +70 actual documented alternate representations +19 unreconciled from 1,252 indexed types. Machine crosswalk resolves canonical pinned imports and actual declaration/evidence, not full field/behavior parity. Native Windows, live provider, audited native TLS/WSS and complete Python async/context-manager/reflection/behavior parity unverified.

## [0.13.0] - 2026-12-24

### Added
- Additive reusable `SdkClient`: immutable merge/replace/clear options, compatible 5s connect and 600s read/header/idle defaults, two safe retries, explicit per-call retry controls and SDK identity/retry-count headers. All seven pinned regional URLs; changing origins requires an explicit credential. Client/config formatting is redacted. Mutating replays still require deliberate opt-in and a stable idempotency key; existing direct methods keep their defaults.
- Source-derived strict Common AI codecs and prepared operations (46 indexed reference promotions, seven route request schemas, 272 declarations), typed Chat roles/content/tools/SSE and cursor handling, embedding default vector normalization, moderation and Models. Responses Content and Tools add 60 previously unreconciled indexed references, 423 native declarations and structural reuse of equivalent wire shapes.
- Opt-in lossless advanced wire contract validation: 3,649 named source shapes and 6,229 nodes, required/nullable/discriminator/extra metadata, checked request/response and owned bounded read. The data contract catalog covers 449 named entries/reexports, 949 rules, 211 pinned source files and all 46 named job/data operations including shared-path aliases; explicit verified raw-plus-typed records.
- Bounded reader/chunk upload and resumable interruption/progress state; strict media DTOs/stream events and scoped wire shape audit (48 indexed references, 427 field occurrences, 52 closed literals and six tagged-union sets). Seven direct media mappings promoted; intentional attachment/argument representations remain distinct.

### Fixed
- Deterministic source generation across the joined Common and Responses schemas: redundant copies and unused bindings eliminated without suppression, previously reviewed environment/compiler output reproduced, Common generator compatibility adapter preserves checked-in bytes.

### Verification
- Blood 0.0.20 Linux native: all 3,958 explicit source test declarations matched exact compiler-discovered choices in disjoint bounded shards; all 3,958 executed fresh and passed, zero failed/skipped/refused. Independent public consumer 6/6 fresh. Check/lint exit 0, 126 SDK + 28 dependency advice, no warnings/errors. Unfiltered discovery was memory-limited, not treated as a pass. 132 runtime symbols resolved, zero drift; unchanged package dependency lock.
- Deterministic generation: all 70 Common/Responses generated sources, catalogs and tests match exact pinned regeneration; Advanced 3,649-schema catalog and 32,126 additional native validation checks passed in its shipped isolated verifier; data and media source auditors match (12/12 + 6/6 Python fixture tests, 449 positive and 301 negative data schema fixtures).
- Committed declaration inventory: 429/429 REST names (427 routes, two extra deprecated bindings) and 30/30 helpers (29 unique bindings). 1,134 direct named mappings, 99 documented alternate representations, 19 unreconciled out of 1,252 indexed references. These counts are not complete shape, behavior or live-provider parity. No native Windows/live provider/audited TLS and WebSocket or complete Python async/manager/reflection parity claim.

## [0.12.0] - 2026-12-24

### Added
- Typed prepared response metadata, request IDs and rate-limit headers with credential-header redaction; structured bounded nested query encoding and logical-root overrides; opt-in validated extension headers and stricter HTTPS authority validation. Existing client behavior remains unchanged by default.
- Eight directly mapped advanced public shapes and 29 previously unreconciled Responses environment references, with 74 source-derived native models/literals/unions and typed wire fixtures.
- Known common model literals and open shared model/OAuth values; typed reasoning shapes and explicit nullable/omitted params. Six direct named mappings (three prior alternate representations promoted) and one genuine identical alias.
- Source-compatible multipart file options, bounded byte/path/descriptor/reader input, safe per-part headers and filename inference; owned response byte/text/line visitors, incremental UTF-8 and bounded no-clobber/descriptor downloads.

### Verification
- Blood 0.0.20 Linux native: compiler discovered exactly 2,565 tests; all 2,565 executed and passed in disjoint exact-name shards (no skips/refusals/failures); independent external consumer 2/2 fresh. Check/lint exit 0; 116 SDK + 28 dependency advice, no warnings/errors. All 132 pinned runtime symbols resolved, zero changes. Package dependency lock unchanged.
- REST declaration audit 429/429 (427 distinct routes, two extra deprecated bindings), helpers 30/30 (29 bindings). Type inventory 1,021 direct named mappings, 152 other documented representations, and 79 not yet reconciled out of 1,252 indexed references. These are not a field-level or behavior parity metric.
- Mock transport only; native Windows/live provider/native TLS and WebSocket and all Python async/manager/reflection semantics remain unverified. No production or complete 1:1 claim.

## [0.11.0] - 2026-12-24

### Added
- Per-call omission of inherited default headers/query values through RequestOptions; case-insensitive safe header names, case-sensitive query names, immutable accumulation and explicit request values/required authorization and routing preserved.
- 26 directly sourced Responses/Conversations referenced or variant codecs and nine typed nested concrete records, including audio/video and buffer/context shapes. 28 new native codec/validation fixtures.
- Deterministic offline alias-aware data field audit: pinned 26 request/query pairs (96 fields: 93 members + 3 URL arguments), 41 response/model pairs (263 fields), and five nested alias shapes (38 occurrences). 15 offline Python fixture tests.
- Expanded Blood dependency drift baseline: 132 compiler-resolved signatures and definition hashes mapped across 11 SDK areas, zero unresolved symbols or differences on the pinned compiler; two classifier tests.
- Audited direct type bindings increased by 24 exact pinned references (978 direct named mappings; 154 other documented representations; 120 unreconciled, not necessarily absent).

### Fixed
- Six actual pinned wire aliases in GraderRunResponse and Evals per-model usage (including model_grader_token_usage_per_model, grader error flags/details and model_name). Five formerly wrongly optional members are now required; Blood member spellings retained. Reject missing required fields rather than silently accepting invalid service payloads, and keep optional server error details optional.

### Verification
- Blood 0.0.20 Linux native all-reaching: 2,380/2,380 offline SDK tests (741 fresh, 1,639 cached), independent external consumer 12/12. Check/lint exit 0 (116 SDK + 28 dependency advice, no warnings/errors). Pinned shape audit match and fixture checks as above.
- Committed REST declaration audit 429/429 methods (427 distinct routes and two extras), helper audit 30/30 names (29 binding symbols), direct mapped type inventory 978/978 audited bindings, from 1,252 pinned module-qualified references.
- Native Windows compiler, live provider/native TLS/WebSocket, Python async/context-manager/reflection and all field/default/behavior equivalence remain unverified. No complete 1:1 or production claim.

## [0.10.0] - 2026-12-24

### Added
- Credential-free generic PreparedRequest conversion for all 318 advanced bindings; detailed status/raw/open support, including bounded failure-body capture and linear cleanup from the generic OpenDetailed.
- Typed advanced union codecs and all-arm fixtures across 327 groups and 1,308 alternatives; opt-in bounded replay-safe socket reconnect lifecycle and Agent result collection. Native live sockets and tool execution remain unverified.
- Explicit structured Responses text/schema/function-tool encoding and caller-provided result/function argument parsing.
- Native untagged embedding JSON codec with float/base64 vector validation; generic typed prepared send.
- Eleven lazy data item iterators, 64 wire-field presence/unknown-field catalogs, strict data job schemas/tools/reasoning/lifecycle variants, typed Batch helpers.
- Azure and ordinary media detailed failure/raw/owned stream handling, static-credential opt-in retry and bounded structured task batches.
- Runtime drift checker (84 scoped advanced Blood runtime signatures and definition hashes): zero differences against the pinned 0.0.20 toolchain; deterministic direct pinned type binding inventory and checker for the v0.9 audited snapshot.

### Fixed
- Preserve response-side evaluation grader pass_threshold and honor Video poll helper headers/latched interval.
- Clarify omitted versus nullable wire fields in newly typed facades.

### Verification
- Blood 0.0.20 native all-reaching offline SDK suite: 2,346/2,346 (1,069 fresh, 1,277 cached); independent external consumer 11/11. Check and lint exit 0 (116 SDK + 28 dependency advice, no warnings/errors).
- Pinned declaration checks: 429/429 named HTTP methods (427 routes plus two deprecated extras), 30/30 helper names (29 bindings). Type audit: 954 direct named mapped references and 154 documented alternate representations, 144 unreconciled as of v0.9 (not necessarily absent); 1,252 distinct upstream indexed references. No full field-level, behavioral, Python async/context-manager/reflection, native TLS/WebSocket, Azure or production parity claim.

## [0.9.0] - 2026-12-24

### Added
- 3,641 canonical model definitions mapped to pinned Python sources (3,143 records, 479 open union wrappers and 19 open literal enums), 171 discriminator/literal groups across 1,051 cases, 70 named Realtime/Live command builders/senders, and 33 authenticated webhook event variants.
- Bounded Assistants lifecycle polling, explicit recoverable Agent file preparation/upload/artifact retrieval, privacy-filtered POSIX directory snapshot selection and idle-session event subscription with explicit idempotency.
- Complete pinned generated helper declaration inventory: 30/30 names (29 binding symbols), with limitations and independent committed-source checker.
- Responses and Conversations collection and bounded cursor visitation; ordered text/refusal/function arguments, terminal raw+typed response, prepared REST/streaming calls and typed beta multi-agent/feature headers.
- Azure same-origin Realtime handshake plans and Azure media bridge preserving SDK JSON/multipart/binary semantics.
- Source mapping and reproducible optional AST generator, plus common AI type/export crosswalk.

### Changed
- Pre-1.0 advanced nested typed DTO fields can differ from earlier dynamic representations. Unknown and open unions remain explicit dynamic JSON where necessary.

### Verification
- Blood 0.0.20: 1,946/1,946 all-reaching native offline SDK tests; 10/10 independent external consumer tests. Check and lint exited 0 (116 SDK and 28 dependency advice, no warnings/errors).
- 429/429 named pinned HTTP methods (427 distinct verb/path pairs), 30/30 generated helper names (29 bindings), two deprecated extras. These are declaration inventories; no full nested model, exact Python event manager/async, automatic retry-default, live provider, production TLS or native WebSocket parity claim.

## [0.8.0] - 2026-12-24

### Added
- SDK configuration from explicitly injected process environment, organization/project, default safe query/headers and timeouts.
- Generic credential-free PreparedRequest, per-call typed options, buffered raw/owned streaming responses, structured status-specific errors retaining request ID and body without logging secrets; opt-in bounded retry with deadline, retries limited to safe/replay-authorized methods and idempotency keys.
- Bounded structured concurrent request execution, cancellation and ordered typed outcomes using Blood tasks (not Python asyncio).
- Prepared Models and all eight common AI operations; expanded Chat inputs/tools/multimodal fields, response types, parsed caller schema, lazy pagination, streaming event and multi-choice delta/final accumulation.
- All 46 data operation preparations and shared typed/raw/open dispatch, typed grader/eval/training/vector variants.
- Azure-compatible REST configuration, deployment routing, API key / Entra credential adapters and explicit refresh; trusted single-hop transport required.

### Changed
- New pre-1.0 expanded response records, including nested Chat usage, may be non-Copy. Existing text-only request entry points remain available.
- Earlier changelog lint counts corrected using complete integrated logs: v0.6.0 had 28 dependency + 9 SDK advisories, v0.7.0 had 28 dependency + 93 SDK advisories; both exited 0, no errors or warnings.

### Verification
- Blood 0.0.20 native offline suite 1,356/1,356 (637 fresh, 719 cache in final exact snapshot), independent external consumer 9/9. Check and lint exited 0; 28 dependency and 93 SDK advisories, mostly generated unused-fails annotations. REST checker 429/429 names, 427 distinct routes, 2 deprecated extras.
- No production/native TLS or WebSocket, Python async, exhaustive nested schema or live Azure claim. Retry is explicit; compatibility wrappers may retain coarse errors.

## [0.7.0] - 2026-12-24

### Added
- Advanced prepared calls across 318 route bindings supporting buffered raw and owned streaming responses, 62 next-page operations across four pagination protocols, five incremental SSE overloads, and additive request options.
- Injectable Responses WebSocket channel with explicit headers and fail-closed transport.
- 59 stable and 59 beta Responses SSE event discriminators with typed top-level event records; detailed Response envelope preserving arbitrary raw fields, typed input-token and compaction parameters.
- 132 Responses WebSocket server event DTO fixtures, five socket/transport validation cases, and 394 source-mapped Responses/Conversations polymorphic top-level shape classes/decoders with 397 codec/validation tests.

### Verification
- Blood 0.0.20: 1,216/1,216 integrated native offline tests (all-reaching), 8/8 independent external consumer tests; check/lint exited 0 (28 dependency + 93 SDK advisories).
- REST binding denominator remains 429/429 (427 distinct routes). Typed top-level shape coverage with selected dynamic nested values, offline sockets/SSE, not full Python nested schema, live native TLS/WebSocket or async parity.

## [0.6.0] - 2026-12-24

### Added
- Typed Images generation, edits and variations; Audio transcription, translation, speech, voices and consent operations; Videos create, edit, extend, remix, list, retrieve, delete, download and character operations.
- Multipart and binary transport, incremental SSE variants, bounded file upload/download, native cursor page walkers, raw sender and owned streaming response modes across 34 media operations.
- Exact pinned operation inventory and committed-source coverage checker: 429 named HTTP methods / 427 distinct verb-and-route pairs, plus two deprecated compatibility bindings outside the denominator.

### Fixed
- Allow zero-byte chunked upload completion and preserve explicit binary content negotiation.

### Verification
- Blood 0.0.20: 550/550 native offline SDK tests, 7/7 independent external consumer tests; check/lint exited 0 (28 dependency + 9 SDK advisories).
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
