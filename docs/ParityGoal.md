# OpenAI Blood SDK: durable 1:1 parity goal

**Target:** reproduce every applicable observable SDK behavior in
idiomatic Blood against the immutable official openai-python reference
[3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73).
The source inventory is the 6,422 exact test declarations plus separately
tracked source obligations, not a count of all runtime inputs or live
provider responses. Do not claim 100% behavior merely from matching route
names, matching type names or passing a different set of native tests.

## Current verified-source checkpoint

- [x] 429/429 indexed HTTP names (427 distinct verb/path pairs, two deprecated extras).
- [x] 30/30 helper names; 1,252/1,252 indexed public type references (1,216 direct +36 evidenced alternate). These are inventories, not behavior equivalence.
- [x] All 3,793 generated resource definitions reviewed and case-mapped.
- [x] Complete the current pinned generated-resource test-definition evidence stratum: 3,793/3,793 whole native-alternate definitions; zero partial. This does not settle all runtime behavior.
- [ ] All applicable behaviors verified equivalent or explicitly evidenced native alternative.
- [ ] Review every unreviewed declaration individually; no invented N/A.
- [ ] Resolve separately identified source-only capabilities (89 total, 70 fully verified, 12 partial, 4 missing, 3 unverified).

The v0.29 tested-source [evidence ledger](BehaviorEvidence.json) and
[scope audit](BehaviorScopes.md) track 4,262/6,051 SDK-facing applicable or
unknown definitions (70.434639% conservative whole-definition floor):
6 strict equivalent, 4,256 explicit native alternate; 931 partial, 504 missing, 154 reviewed unverified, 200 not reviewed.
Entire pinned repository: 4,262/6,395 (66.645817%), 6,004/6,422 reviewed;
27 individually justified Python-only N/A, unchanged v0.28 eligibility.
All 3,793 generated definitions remain verified native alternate; example (236)
and repository workflow (108) separate. Full applicable Goal remains open.

**Release gate:** exact v0.29.0 9,258/9,258 fresh native SDK,116/116 independent
public consumers,6/6 actual synthetic local transport,38 focused and99
regressions, full check/lint; 309 prior runtime fingerprints unchanged,314 in 112
source groups. No full native Windows or production/live interoperability claim.

## Remaining ordered work

1. [x] Close the exact pinned generated-case residuals for empty path
   diagnostic field/message and notice timing: 42 Advanced, 34 Responses
   and Conversations, 12 Media in the finite source inventory. Preserve
   typed legacy APIs. This does not close any unreviewed SDK behaviors.
2. [ ] Portable core cross-cutting client cases, exact header/query/auth,
   retry observer and error/cancellation snapshots, native task/linear
   body closure, and configuration. Review unreviewed files, including
   X509 boundaries/security/regressions are source-reviewed; matching
   authority and caller text decoding are now tested. Remaining exact
   cache/copy/scope/retry/transport cases need actual evidence. Do not
   weaken origin/credential restrictions for language parity. Configured Chat
   accepted-body typed read faults/no replay and explicit platform metadata now tested.
   Explicit metadata-only safe HTTP/retry trace and request-ID opt-in tested;
   actual seven trusted WSS/HTTP request-local credential isolation, bounded pure URI templates and empty token-page policy now tested. Streamed-input, arbitrary HTTP method, WebSocket/debug queue and Python global
   logger/filter cases remain explicitly partial/missing.
3. [ ] Portable library lifecycle: Responses tool runner (strict admission,
   bounded explicit handler/receipt state, no shell or external automatic
   execution). Foreground caller policy and basic pure WS projection tested;
   Bounded foreground lane routing and explicit split-phase terminal send
   seal now tested. Full reader/recovery/overflow isolation, rich accumulation,
   steer/buffer controls, stream and eager lanes remain open.
   Explicit hosted-clock foreground receipts/restore tested (stream/eager open);
   Responses queues, compaction/history, stateless Responses, and Beta
   Agents native lifecycle. Exact Agent budget/private SSE and checked nullable
   wire replay/default environment tested; 54 tool/file definitions reviewed,
   still require complete evidence. Explicit Agent typed raw output, source schema oracle, partial read observation and single-owner invocation ledger now tested. Explicit registered Agent caller-owned result stream and same logical call receipt now tested, including equivalent encoded/object args and changed input refused. Automatic stream tool submission and late pull/collection still missing. Complete foreground Responses structural preflight before sibling effects is tested. Bounded foreground Decisions with explicit
   caller-owned pure/synthetic callbacks, raw validation and receipt diagnostics
   tested; reusable concurrent admission/close and remaining cancellation lanes open. Hosted or external tool effects require
   separate explicit caller authority; reproduce the observable contracts
   without enabling real external tools or provider requests. Translation
   foreground lifecycle and explicit socket receipts now tested. The exact
   [computer/browser driver backlog](ComputerBrowserParityRoadmap.md) records
   124 reviewed missing definitions and safe synthetic-only implementation priorities.
4. [ ] AWS Bedrock and Azure/Vertex provider configurations and auth
   precedence/reconfiguration, explicit trust/signing capability and native
   tests. Three exact public synthetic Bedrock signer vectors verified;
   Explicit selected file/trusted metadata subject sources, provider selection
   and bounded static AWS sources tested; automatic credential chains and
   refresh/runtime remain open. Keep
   credential values and .env out of tests/docs/Git.
5. [ ] Portable Live transcript grouping lifecycle, schema/transform edge
   cases, native model/reflection alternatives. Independently mark only
   genuinely Python-specific assertion mechanisms N/A and document limits;
   keep mixed cases partial until all material behavior is evidenced.
6. [ ] Audit remaining examples and repo workflow separately; do not call a
   missing example application a missing SDK endpoint or blanket-exclude
   portable SDK behavior asserted by an example.
7. [ ] Assess tested native Windows/Linux and transport caveats independently.
   Local synthetic HTTPS/WSS fixture checks do not certify production TLS,
   audited crypto, mTLS or real-provider compatibility. No live calls with
   real credentials without separate explicit user authorization.

## Gate for each versioned increment

- [ ] Select exact upstream declaration(s) and source behavior, write
  failing or focused offline tests as applicable; retain full assertions.
- [ ] Implement only the scoped missing behavior; verify deterministic
  source-derived wire/model generation and public entry points.
- [ ] Validate exact candidate source hashes and named test inventory;
  whole native SDK gate freshly executes every declared test, zero
  failures/skips/refusals or unreported cache.
- [ ] Full check/lint success, independent public consumer package, four
  exact locked dependencies, compiler-resolved runtime drift check,
  synthetic localhost HTTPS/WSS where feasible.
- [ ] Recompute behavior audit and scope partition; independently verify
  route/helper/type inventories; keep unverified cases in denominator.
- [ ] Update CHANGELOG, SemVer, README, compatibility and this goal.
  Only the sole integration agent stages exact reviewed SHA paths and
  pushes authorized dev + annotated tag, never force/main/CI. Verify remote
  refs and append central Memory summary with tests, scope and limitations.

Goal completion requires every applicable source obligation and material
assertion to have verified evidence (or a documented, individually
justified language-specific boundary), plus explicit transport and OS
compatibility limits. Do not convert absent evidence into completion.
