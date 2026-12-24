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
- [ ] Complete every generated resource behavior: 3,493/3,793 whole native-alternate definitions; 300 partial remain.
- [ ] All applicable behaviors verified equivalent or explicitly evidenced native alternative.
- [ ] Review every unreviewed declaration individually; no invented N/A.
- [ ] Resolve separately identified source-only capabilities (49 total, 31 fully verified, 11 partial, 4 missing, 3 unverified).

The v0.20 reviewed-source [evidence ledger](BehaviorEvidence.json) and
[scope audit](BehaviorScopes.md) track 3,749/6,049 SDK-facing applicable or
unknown test definitions (61.977186% conservative whole-definition floor):
6 strict equivalent, 3,743 explicit native alternate; 742 partial, 297
missing, 124 reviewed unverified, 1,137 not-reviewed. Whole repository
inventory floor: 3,749/6,393 (58.642265%); 5,067/6,422 reviewed; 29
individually justified N/A. Examples (236) and repository workflow (108)
are kept visible, separate from the SDK-facing denominator. Strict floor
is 6/6,049; no claim of total SDK functionality or live provider parity.

**Release gate:** v0.20.0 exact source passed 9,004/9,004 fresh native SDK,
69/69 independent public consumers, 4/4 synthetic local transport, full
check/lint and 284 unchanged Blood runtime fingerprints. Native Windows
full-suite and live-provider interoperability remain separate.

## Remaining ordered work

1. [ ] Generated-case residuals: exact source deprecation notices on
   Advanced Assistants/Threads and Completions (176 ordinary, 30
   streaming and 42 invalid-path warnings), native notice timing and error-result details
   (12 Media and 40 Responses/Conversations diagnostic/representation
   partials). Preserve safety/typed semantics; no pretend Python Warning
   objects, no wire-level warning or actual retired service request.
2. [ ] Portable core cross-cutting client cases, exact header/query/auth,
   retry observer and error/cancellation snapshots, native task/linear
   body closure, and configuration. Review unreviewed files, including
   X509 boundaries/security/regressions, with local synthetic fixtures.
   Do not weaken origin/credential restrictions for language parity.
3. [ ] Portable library lifecycle: Responses tool runner (strict admission,
   bounded explicit handler/receipt state, no shell or external automatic
   execution), typed stream and WebSocket accumulator/session/overflow,
   Responses queues, compaction/history, stateless Responses, and Beta
   Agents native lifecycle. Hosted or external tool effects require
   separate explicit caller authority; reproduce the observable contracts
   without enabling real external tools or provider requests.
4. [ ] AWS Bedrock and Azure/Vertex provider configurations and auth
   precedence/reconfiguration, explicit trust/signing capability and native
   tests; ambient provider credential discovery is not assumed. Keep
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
