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
- [ ] Complete every generated resource behavior: 3,705/3,793 whole native-alternate definitions; 88 partial remain.
- [ ] All applicable behaviors verified equivalent or explicitly evidenced native alternative.
- [ ] Review every unreviewed declaration individually; no invented N/A.
- [ ] Resolve separately identified source-only capabilities (52 total, 34 fully verified, 11 partial, 4 missing, 3 unverified).

The v0.21 tested-source [evidence ledger](BehaviorEvidence.json) and
[scope audit](BehaviorScopes.md) track 3,981/6,060 SDK-facing applicable or
unknown test definitions (65.693069% conservative whole-definition floor):
6 strict equivalent, 3,975 explicit native alternate; 557 partial, 299
missing, 126 reviewed unverified, 1,097 not-reviewed. Whole repository
inventory floor: 3,981/6,404 (62.164272%); 5,107/6,422 reviewed; 18
individually justified N/A. Eleven mixed portable cases previously N/A
were returned to the denominator as partial; historical v0.20 remains
unchanged. Examples (236) and repository workflow (108) are separate.
Strict floor is 6/6,060; no total functionality or live provider claim.

**Release gate:** v0.21.0 exact source passed 9,021/9,021 fresh native SDK,
72/72 independent public consumers, 4/4 synthetic local transport, full
check/lint and 284 unchanged Blood runtime fingerprints. Native Windows
full-suite and live-provider interoperability remain separate.

## Remaining ordered work

1. [ ] Generated-case residuals: precise empty path diagnostics and
   native notice timing (42 Advanced deprecated paths, 34 Responses and
   Conversations path declarations, 12 Media deprecated path declarations).
   Preserve typed legacy APIs and add explicit field-specific diagnostics
   with direct/task pre-dispatch proof. No ambient Python warning objects
   or actual retired service request.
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
