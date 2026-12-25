# Blood compatibility

This SDK targets Blood 0.0.21. The workspace pins the compiler; package.lock pins the matching first-party HTTP package and its transitive dependencies to Blood commit 37743b769c9addf5c6ed0357caede6d6e8979992. Both are version-control inputs, not caches. The root package manifest is intentionally free of root-only toolchain settings so the SDK can also be used as a workspace member.

## What's coupled

| SDK location | Upstream contracts used | Verification |
| --- | --- | --- |
| src/Core/Core.blood | http.ClientRequest.new, with_bearer, with_header, with_json_body, with_bytes_body, with_text_body; http.Client.execute/open/read_body/close_body; http.ClientResponse.status, is_ok, text; OpenedResponse.into_parts; std.bytes.Bytes, std.text.ascii_lower_str | CoreTests covers bearer and Accept headers, JSON encoding, URL construction, invalid configuration, path/query escaping, safe extra headers, raw bodies, body handles, and HTTP error mapping. |
| src/Models, src/Resources | std.Json derive and wire attributes, std.json.encode and decode, str and Vec operations, language ownership/effects | See Models.md, ChatCompletions.md, Responses.md and corresponding tests. |
| Tests | http.Client.Stub, http.StubRoute.text, http.ClientStubConfig.empty, with_route, HTTP method variants, ClientStubCtrl inspection, and mock URL matching | Tests must never contact a live provider. |
| Workspace and consumers | .Blood resolution, transitive capability grants, package.lock, workspace toolchain pin, public symbols in namespace openai | Validate a separate consumer package calling openai.EncodeResponseRequest and openai.DecodeResponse. |

| Files and Uploads | http.ClientBody.Bytes, ClientResponse.body, std.bytes.Bytes and std.sys.Clock | [Files.md](Files.md), multipart, binary download and polling tests. |

## For each upstream release

1. Review the official release notes, UPGRADE.md and api-diff.txt where provided, and reread the release's Blood skill. Compare compiler/stdlib, each public symbol above, package API changes, test discovery, and wire-format behavior.
2. In a separate development branch, install the checksum-verified toolchain and run `blood toolchain use <version>` and `blood pkg lock`. Inspect the diff for changed package revisions and capability grants before accepting it. Do not copy a newer lock into an older SDK without running the checks.
3. Run the exact-name native sharding gate in `tools/TestNativeShards.py` (see [CONTRIBUTING](../CONTRIBUTING.md)), `blood check`, `blood lint`, and separate public consumer smokes. Unfiltered all-reaching discovery can exhaust memory on the full SDK, and is not a substitute for complete explicit-choice accounting. Track discovered declarations, passed, fresh/cached and any refused/skipped; do not waive regressions or new warnings.
4. Update implementation and regression tests for changed APIs. Record the exact tested version, OS/toolchain, outstanding limits and outcome before claiming support. Keep local changes reviewable. Do not publish, deploy or advance the production branch. Follow explicitly authorized verified development-branch release rules; never push unverified changes.

## Verified baseline

Blood 0.0.21 and Clang 19.1.7 on Linux x86-64: 9,357/9,357 native SDK tests (all fresh, exact-name discovery/execution shards), 131/131 independent consumer tests, and type checking passed. Lint exited 0 with 192 advice items (SDK and fetched dependencies); no warnings/errors. The portable Windows compiler passed a minimal offline typecheck, 1/1 VM and 1/1 native smoke using checksum-verified archive-local Clang/lld 21.1.8 and existing MSVC/Windows SDK; the isolated SDK source typecheck and two native external Responses codec/HTTP-stub tests passed. The complete native Windows SDK regression gate remains unverified. Use mocks only while Blood's own pre-alpha TLS is unaudited; do not use this SDK with production API keys.

[Blood releases](https://github.com/anomalyco/blood/releases) · [Pinned developer skill](https://github.com/anomalyco/blood/blob/v0.0.21/skills/blood/SKILL.md) · [Windows guide](https://github.com/anomalyco/blood/blob/dev/docs/windows-bootstrap.md)

## Streaming and expanded AI resources

Recheck http.SseEvent and incremental parser APIs, std.json.Value, the typed request/response models and chunk callbacks for [Responses](ResponsesExpanded.md), [Chat](ChatStreaming.md), [Conversations](Conversations.md), [Embeddings](Embeddings.md) and [Moderations](Moderations.md) on each Blood upgrade.

## Data and job APIs

Recheck std.Json nested options and wire field attributes, std.json.Value, std.tasks bounded concurrent processing, std.sys.Clock and response polling headers. [Data resources](DataResources.md), [vector workflows](VectorWorkflows.md) and [data pagination](DataPagination.md) cover the tested surfaces.

### v0.5.0 advanced surface

Track the pinned upstream operation catalog in `docs/AdvancedOperations.json` and the corresponding typed records, headers and fixture tests. Re-audit std.json, http.Client, HTTP response handles, socket adapter service, and crypto/HMAC interfaces with a Blood upgrade. Native TLS/WebSocket and full nested Python typing/async semantics remain unverified.

### v0.6.0 media surface

Track std.bytes, std.text UTF-8, std.fs file handles, http.ClientBody, response body ownership/close, stream callbacks, JSON and safe media headers. Re-run media multipart, byte framing, cursor, transfer and SSE lifecycle tests after compiler/library upgrades. Native file operations and TLS adapters remain platform-sensitive.

### v0.7.0 typed events and prepared transports

Audit JSON codecs, Option and open discriminant semantics, HTTP body ownership, SSE parser fragmentation, WebSocket service contract and frame validation on Blood upgrades. Use `blood test --all-reaching` for the full suite (the default selector may cap at 500). Verify the Responses shape catalog and deterministic generator against the pinned Python source.

### v0.8.0 shared Core and Azure

Re-audit std.sys.Env, std.sys.Clock, task service/cancellation, http.ClientTimeout, HTTP body ownership, status classification, and JSON codecs after Blood upgrades. Run retry, concurrency, detailed error, defaults, paging, stream accumulation, Azure routing/auth boundary tests and external consumer suite. Lint exit 0 does not imply advice-free: integrated v0.8 has 93 SDK and 28 dependency advisories.

### v0.9.0 source mapping and composite helpers

Re-audit generated canonical models and discriminator cases from the pinned API index and AST generator, WebSocket event and handshake contracts, webhook signatures, filesystem descriptor/snapshot helpers, and pagination/stream accumulation. A committed method/helper declaration count is not behavior or exact type equivalence.

### v0.10.0 runtime drift and typed lifecycle

Run `python tools/Advanced/CheckBloodRuntime.py --blood /path/to/blood --sdk .`
against a separately installed candidate toolchain and lock. It compares 84
compiler-resolved advanced runtime signature/definition hashes against the
verified baseline; do not treat an unchanged hash list as replacing the full
native suite, other SDK subsystems, dependency pin review or independent
consumer test. The pinned compiler reported zero differences. Inspect the
changed API and review the mapped source paths before adapting; no automatic
network, credential or deployment changes. Re-test structured outputs, untagged
embedding codecs, detailed opened errors, item iterators, raw record presence
and nullable fields, Azure and replay-safe socket contracts.

### v0.11.0 broader runtime and exact wire auditing

The [runtime drift baseline](../tools/Advanced/RuntimeBaseline.json) now tracks
132 compiler-resolved signatures/definition hashes across 11 SDK areas
(advanced, shared HTTP/errors, configuration, Azure, retry, tasks, media/files,
and JSON/stream codecs); every baseline symbol resolves on Blood 0.0.20 and the
integrated check reports zero differences. It remains a deliberate scoped
inventory rather than every Blood API. Run the offline checker on each approved
candidate compiler, inspect affected source paths before adapting, and re-run
all-reaching SDK tests plus the separate consumer.

The [data wire auditor](DataShapeAudit.md) compares pinned literal Python field
aliases, Blood rename attributes and explicit route arguments: 26 request/query
pairs, 41 response/model pairs, five selected nested alias shapes. It verified
the local reference pin and matching fields (96/263/38 field occurrences) and
15 offline unit tests. A new upstream fingerprint requires deliberate review;
matching names do not prove all types, null/default semantics or behavior.

### v0.12.0 metadata, structured query, typed models and media ownership

Re-audit header iteration and case-insensitive access, nested JSON and numeric
lexeme codecs, file descriptor/reader bounds, incremental UTF-8 and linear body
handle ownership. Verify the exact pinned generator inputs/outputs when
upgrading: common model literals, advanced public types and environment shapes.
The 132-symbol runtime inventory remains zero-drift on Blood 0.0.20. The full
suite passed using disjoint exact-name native shards of the compiler-enumerated
all-reaching tests; every discovered test executed without a failed, skipped or
refused result. A single-process out-of-memory interruption is not a test pass.

### v0.13.0 configured client and strict wire registries

Audit URL authority/port parsing, credential redaction, timeout projection,
retry-header generation, JSON wire registries and required/null/discriminator
validation, media reader progress/body close, and generated native models.
Regenerate Common/Responses source/test/catalog inputs and verify the advanced,
data and media AST-only pinned source contracts. The scoped runtime checker
continues to resolve all 132 baseline signatures/definition hashes with zero
changes. Native test discovery and execution can be split into disjoint bounded
exact-name shards when the unfiltered compiler process exceeds memory. Match
every explicit SDK test declaration one-to-one to the compiler-discovered native
choice and require every test to pass (no omissions, refusals or skips), then
exercise the separate public consumer. Do not count terminated processes as passes.

### v0.14.0 scoped provider, observed calls and larger runtime baseline

The scoped runtime checker now records 185 compiler-resolved signatures and
actual definition hashes across 20 review groups (53 additions; all 132 prior
symbols unchanged). It covers the new configured provider/observer and Azure
options, strict media and schema codecs, Common/data exact shapes and managed
Agent/Assistant stream ownership. The pinned toolchain reports zero drift.
Revalidate these definitions and mapped SDK source files before upgrading;
check/lint and complete offline native/consumer gates are still required.

Use the portable sharded native gate when the compiler's unfiltered discovery
or test process exceeds memory:

```sh
python -B tools/tests/TestNativeShards.py
python -B tools/TestNativeShards.py --repo . --blood /path/to/blood --report-dir /path/to/new/offline-reports --chunk 160
```

It checks every explicit SDK test declaration against an exact compiler-native
choice, requires disjoint execution/cache accounting and no failed, skipped or
refused tests, and verifies a stable compiler graph, source and manifest hashes.
It never treats a memory-killed subprocess as passing. Also run the separate
consumer package and all source-generation/contract audit scripts. The
AST-only `CheckTypeCrosswalk.py` verifies the exact pinned direct/alternate
public-type mappings, not arbitrary runtime behavior or Pydantic semantics.

### v0.15.0 generic continuations, native graphs, trusted adapters

The runtime checker now tracks 201 compiler-resolved symbols across 27 review
groups (16 additions, all previous 185 signatures and actual definition hashes
unchanged). The exact pinned compiler reports zero drift. Review structured
tasks, protected page continuation, monotonic rate budget, trusted socket and
stream ownership, schema composition, strict media request and exact Data
workflow codecs before upgrading. Verify all generated native graph source and
catalog hashes, direct/alternate canonical crosswalk and field/literal audits.
All 7,050 native test declarations matched actual disjoint compiler choices;
14 independent consumer tests validate public package usability. Complete
indexed name reconciliation does not establish full behavioral parity.

### v0.15.1 Blood 0.0.21 lockstep migration

Review the exact [toolchain migration audit](Blood021Upgrade.md), official
release notes and the [Windows portable compiler probe](Blood021WindowsProbe.md).
The compiler and all four first-party dependencies now pin 0.0.21. All
201 previously resolved signatures remain unchanged, including five
implementation/definition hash changes. Three actual extra runtime
references bring the refreshed zero-drift baseline to 204 symbols across
28 review groups; four direct runtime tests and the complete offline SDK
and public-consumer gates pass. The dependency lock SHA-256 is
d714cc98afc9a8f564d93ba513e6a2f5039cf8b11949074715b9b223da5a6da0.
Preserve the distinction between compiler/VM availability, actual native
Windows verification, audited transport security and live service behavior.


### v0.16.0 cloud providers and deeper checked contract behavior

The refreshed runtime baseline resolves 230 actual compiler symbols across
39 source review groups (26 additions; all 204 earlier signature and
definition fingerprints unchanged on the exact 0.0.21 lock). Review explicit
Vertex and Bedrock routing/SigV4, caller-supplied workload identity and mTLS
authority, original-byte webhooks, prepared JSON operation contracts, bounded
SSE limits, linear streams, native task cancellation, and verified data/media
paging and multipart omission. The joint exact-name native gate executed
7,272/7,272 tests fresh, the independent public consumer 23/23, and the
operation validation verifier executed 4,921 additional source-derived
assertions. Three additional public Common consumer tests passed on native
Windows after applying a reviewed Common source overlay to the previously
verified SDK workspace, not a full v0.16 Windows gate. No live service,
real credentials, native TLS/WSS assurance or interpreter-specific Python
behavior equivalence is established.


### v0.17.0 behavioral audit and synthetic local real transport

The refreshed compiler-symbol baseline includes 247 actual resolved names
across 48 review groups; all earlier 230 signatures and definition hashes are
identical to the v0.16.0 baseline. Review pinned retry-hint parsing, scoped
X.509 issuer refresh/cancellation/admin behavior, original error body
projection, nullable response and media lifecycle helpers, exact vector
compatibility, webhook raw verified envelopes, and explicit in-memory billing
scope/probe synchronization on future updates. No dependency lock change.

The separate [synthetic local TLS/WSS verifier](LocalTransportVerification.md)
freshly executed all four expected native tests (exactly three valid local
application requests). It uses one-time ephemeral local certificates and a
fixture-only explicitly private-IP transport; production security remains
unaudited and live/mTLS/full Windows native SDK coverage is not verified.
Three new Response compatibility fixtures passed natively on the isolated
portable Windows 0.0.21 toolchain. Re-run the exact native sharding gate,
independent public consumer, local transport verifier if the pinned runtime
can safely support it, and [behavior audit](BehaviorParity.md). The whole
upstream test declaration denominator is 6,422; complete verified evidence is
86/6,404 applicable/unknown definitions (1.342911%), **not** a claimed SDK
implementation parity percentage.


### v0.18.0 exact generated behavior

The integrated offline Linux native test declaration gate passed 7,836/7,836
all fresh; independent external public consumers 41/41; local synthetic
TLS/WSS verifier 4/4. The four official locked package fingerprints are
unchanged. The refreshed runtime baseline resolves 268 compiler symbols across
56 source groups, retaining every prior 247 exact signature and definition
hash; 21 new concrete names and zero drift. Re-run the source-derived Common,
Data, Media and Advanced behavior generators, [behavior audit](BehaviorParity.md)
and [scope partition](BehaviorScopes.md) as well as the usual exact declaration
gate. This includes original request-parameter and path refusal checks, not just
route name inventories.

Windows native portable specific overlays Data61/61, Media87/87 plus seven
attachment extraction tests, Responses10/10 and Advanced9/9 passed independently.
No full Windows SDK native suite is claimed. The source-qualified SDK-facing
candidate whole-definition verification floor is 1,359/6,053 (22.451677% including
documented idiomatic alternatives), not implementation completeness.
No live API/mTLS/production security assurance.


### v0.19.0 exact typed request and SDK behavior

The integrated offline Linux native declaration gate passed 8,542/8,542
all fresh; separate independent public consumers 51/51; local synthetic
native TLS/WSS 4/4. The four official locked package fingerprints are
unchanged. Full check/lint exit0 (190 advice, no warning/error).
The refreshed runtime baseline resolves 284 compiler symbols across
63 source groups; every previous 268 signature and definition hash
is retained, 16 additional concrete names and zero drift.

Regenerate the Responses typed request graph and paired resources, selected
Advanced positive and special stream/multipart/SDP fixtures, and Azure
inspection source cases. See [typed request operations](ResponseTypedRequestOperations.md),
[bounded function runner](ResponseFunctionRunner.md), [live transcript grouping](LiveTranscript.md)
and [behavioral evidence](BehaviorParity.md). The SDK-facing candidate
whole-definition floor is 1,853/6,049 (30.633163% including explicit native
alternates), not overall implementation completeness.

The reviewed Windows portable isolated Core17+45, Common67, Advanced94
and Media11 test groups passed; compile-negative Media/Azure checker
verified one positive and three rejected typed contracts. This is not a
full Windows native SDK suite or an audited production TLS/live-provider claim.

### v0.20.0 source-pinned Advanced and Media behavior

The exact Linux native offline gate passed 9,004/9,004 fresh tests, 69/69
independent public consumer tests and 4/4 synthetic local native HTTPS/WSS
fixtures. Check and lint exited zero (190 advice, no warnings/errors).
The runtime checker retains all 284 Blood 0.0.21 compiler-resolved signature
and definition hashes unchanged and expands the source mapping to 66 groups.
All four locked package dependencies match the previous exact hashes.
The full native Windows suite and live-provider/production TLS remain unverified.
Behavioral evidence is distinct: see the [audit](BehaviorParity.md),
[scope partition](BehaviorScopes.md), and [durable goal](ParityGoal.md).

### v0.21.0 explicit notices, unit results and raw SSE

The Linux native offline gate passed 9,021/9,021 fresh SDK tests, 72/72
independent consumer tests and 4/4 synthetic local native HTTPS/WSS
fixtures. Check/lint exited zero (190 advice, no warnings/errors).
All 284 previously captured Blood 0.0.21 runtime signatures and definitions
are unchanged, now mapped to 69 source groups; four exact dependency
archive hashes are unchanged. Raw SSE compatibility is opt-in and bounded,
not a change to existing strict media parsing. Full native Windows, live
provider and audited production TLS remain unverified. See the
[behavior audit](BehaviorParity.md) and [scope](BehaviorScopes.md).

### v0.22.0 source-exact path diagnostics and protected provider behavior

Linux offline native gate: 9,032/9,032 fresh SDK, 76/76 independent public
consumers, 4/4 synthetic local native HTTPS/WSS, full typecheck and lint
exit0 (190 advice only). All 284 prior runtime fingerprints unchanged;
three already used runtime API symbols are additionally captured (287).
Four locked package hashes unchanged. Detailed path diagnostics are an
explicit native typed API, and protected credential alias comparison does
not rename allowed wire headers. Complete pinned generated-definition
evidence does not establish full Windows, production TLS/mTLS, live
provider or broader workflow parity.

### v0.23.0 native library and provider boundary fidelity

Linux offline 9,062/9,062 fresh SDK and 82/82 independent consumers;
6/6 local synthetic HTTPS/WSS, including eleven actual representative
HTTP rejection statuses, redirect rejection and malformed handshake.
Native WebSocket failure reports status but not rejected response
body/headers; a trusted explicit captured-body adapter is separate.
Check and lint exit0 (190 advice only). All 287 prior runtime
fingerprints unchanged; three newly exercised native error enums captured
(290 total / 78 source groups). Deterministic pinned signature vectors
and explicit safe framing validated. No production TLS/mTLS,
full native Windows, live provider, or full Python runtime parity claim.

### v0.24.0 foreground lifecycle and explicit subject sources

Linux offline 9,092/9,092 fresh native SDK and 86/86 independent consumer;
96/96 focused exact tests and 6/6 actual synthetic local HTTPS/WSS.
Full check/lint 0 (191 advice only). The 290 prior runtime fingerprints
are unchanged; 295 captured across 82 actual groups. Bounded foreground
session/lane creation and receipt, split-phase terminal seal, explicit
fixture mount and injected fixed metadata provider, and exact compact
native JSON presence fixtures retain closed default credential/redirect
policies. No automatic session recovery or real cloud metadata.
No live/provider, production TLS, or full native Windows certification.

### v0.25.0 foreground provider, socket and audio compatibility

Linux exact 9,119 native + 92 independent public consumers, 27 focused; full check/lint, synthetic localhost HTTPS/WSS 6/6. The 295 prior compiler runtime fingerprints were retained intact; 298 symbols, 88 groups on the identical pinned 0.0.21 compiler. The explicit selected static AWS source, regional WSS credential boundary, bounded raw recovery and Translation session, and audio selection are offline injected capability behavior. No full Windows, live provider, mTLS or audited production crypto claim.

### v0.26.0 external protection, hosted timing and accepted-body ownership

Linux exact 9,139 fresh SDK +96 independent public native, 95 focused; full check/lint, synthetic localhost HTTPS/WSS 6/6. All 298 prior compiler runtime fingerprints unchanged, 299 symbols/92 source groups. Explicit admin wire, receipt timing, caller-owned platform and injected read faults are offline bounded behavior. No full Windows, real storage/key/clock service or production TLS guarantee.

### v0.27.0 explicit Agent, safe trace and Decisions contracts

Linux exact 9,170 fresh SDK +100 independent public native, 52 combined focused; full check/lint and synthetic localhost HTTPS/WSS 6/6. All 299 prior runtime fingerprints unchanged; 306 symbols/96 source groups. Blood 0.0.21 nullable-derived decoder limits are retained and checked raw replay explicitly preserves nullable fields. Explicit diagnostics and caller-owned foreground Decisions are bounded offline verification, not Python global logger or reusable async runner identity. No full Windows/native production TLS/live provider claim.

### v0.28.0 explicit Agent, transport and runner contracts

Linux exact 9,220 fresh SDK +108 independent public native, 50 exact focused; full check/lint and synthetic localhost HTTPS/WSS 6/6. All 306 prior runtime fingerprints unchanged; 309 symbols/104 source groups. Explicit native Agent schemas/results/receipts, detailed provider failure and caller-selected WSS/timeout/observer policies are bounded offline alternatives. Automatic stream tools, Python exception identity, live provider, native production TLS and full Windows gate remain unverified.

### v0.29.0 Agent session, explicit registered functions and provider isolation

Linux exact 9,258 fresh SDK +116 independent public native, 38 exact focused and 99 regressions; full check/lint and synthetic localhost HTTPS/WSS 6/6. All 309 prior runtime fingerprints unchanged; 314 symbols/112 scope groups. Lint advice includes one mandatory test fixture Clock service-wiring false positive (removing it actually fails compiler). The offline public and loopback harnesses verify the existing frozen lock and materialized package trees without attempting a Git resolution. Historical Windows verification remains separate; no native-live production transport or provider claims.

### v0.30.0 Rich Responses progress, typed routing and exact Agent/usage wire

Linux exact 9,295 fresh SDK +122 independent public native, 37 exact focused and 201 regressions; full check/lint and synthetic localhost HTTPS/WSS 6/6. All 314 prior runtime fingerprints unchanged; 315 symbols/119 scope groups. The offline public and loopback harnesses verify the existing frozen lock and materialized package trees without attempting a Git resolution. Historical Windows verification remains separate; no native-live production transport or provider claims.

### v0.31.0 Exact remaining SDK-facing source review and focused native behavior

Linux 9,329 fresh SDK and128 independent public natives,34 new focused,154 affected existing regressions; check/lint plus6 actual synthetic localhost HTTPS/WSS. All315 prior runtime fingerprints unchanged,319 symbols/128 groups. Locked native compression, explicit stream projection, owned runner and pure synthetic PCM verified; no real device/live/production security claim. All 6,078 SDK-facing definitions reviewed, incomplete behavior remains.

### v0.32.0 Explicit sparse response snapshots and inert provider history

Linux 9,357 fresh SDK and131 independent public natives,28 new focused,97 existing regressions; full check/lint plus6 synthetic localhost HTTPS/WSS. All319 prior runtime fingerprints exact,321 symbols/131 groups. Exact literal null/sparse snapshots, explicit completed provider read history and typed compaction progress; no actual provider action, stream/eager effect, budget algorithm or live/production security claim.
