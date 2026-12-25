# Caller-owned Computer and Browser SDK coverage backlog

Pinned reference: openai-python `3e432ed070623e8b2ea7e131d06b297ca0d36b73`.
The [behavior evidence ledger](BehaviorEvidence.json) records 71 computer
and 53 browser tests in the two principal modules. All are explicitly source-reviewed missing as
native SDK behavior; the source modules require actual driver/toolset admission,
policy, state/replay, or lifecycle. Generated action/output DTOs and the
function-only runner are not sufficient to claim these results. Additional
browser-capability/registration/zoom/control/file modules remain separately
unreviewed; example application tests remain distinct.

Suggested bounded native implementation sequence:

1. **Pure full-batch preflight**: strict native action input shape and typed
   variants; all actions/checklist/opaque output identities checked before any
   callback; detached raw wire and typed projection. Bound the result size,
   preserve distinct omitted/null/empty identifiers. No driver invocation here.
2. **Explicit Computer driver capability**: abstract caller-owned action and
   screenshot services with no installed or built-in OS driver. Require explicit
   approval, immutable action arguments, screenshot consent, cancellation,
   fail-closed capability mismatch and single-owner admission. Use only a
   counting synthetic driver in native tests. Never auto-execute model actions.
3. **Pure Browser projection**: exact bounded typed read/state records, strip
   credentials and sensitive URL components according to documented policy;
   validate selected members, observation sequence and retained refs before
   approval or dispatch. Preserve permitted only fields and detached snapshots.
4. **Explicit Browser driver capability**: separate read/navigation/action
   members and policy/confirmation callbacks; no real browser assigned by SDK.
   Test denied navigation, action refusal, only selected capabilities and
   original approved values with synthetic driver and no external requests.
5. **Native continuation integration**: use the existing durable function runner
   discipline (request/effect reservations, receipts, identity preflight,
   no uncertain replay) only with explicitly admitted driver methods and
   approved actions. Verify interruption and cleanup; never infer permission
   from model-generated arguments, tool configuration, or arbitrary code.

No actual computer/browser actions, credential access, external sites or
provider calls are necessary to verify these SDK-owned invariants. Python
subclass/reflection/coroutine cases will need explicit native adaptations or
individual documented unresolved status, not blanket N/A. This is source
review and an implementation plan, not completed parity or new score.
