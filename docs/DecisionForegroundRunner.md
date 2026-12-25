# Foreground Decisions runner with explicit caller callbacks

`RunDecisionForeground` is a bounded single-invocation native alternative to
parts of the pinned `decisions_tool_runner.py` library lifecycle. The caller
supplies owned observation JSON, explicit candidate IDs/descriptions and one
done choice, an explicitly chosen handler, optional verifier, cooperative
cancel callback, metadata diagnostic callback and monotonic clock capability.
The SDK does not execute arbitrary browser, computer, shell, remote, or hosted
tools. The handler belongs to the application, which remains responsible for
its authorization and effects. Synthetic fixtures only.

Before any action, the runner validates complete raw response model/usage,
a single matching answer, finite selected choice/probability fields, the
bounded request/response tree (including duplicate keys) and candidate identity.
It preserves original response JSON extras and numeric lexical tokens without
inventing counter ranges. Diagnostics are typed stage/kind, monotonic elapsed
milliseconds, explicit candidate ID and validated usage integer tokens;
`Show` redacts diagnostic and report content. No observation, body, credential,
raw exception or description text reaches diagnostics. Attempted/completed
receipts distinguish an interrupted or failed callback from observed success.
No retry or implicit request replay; the caller supplies the idempotency-key
prefix. Done-only choices make no request and do not invent verification.

Eleven exact fresh native offline fixtures passed, covering all 19 pinned
invalid metadata/choice variants, two raw-extra/numeric cases, failed verification
and fresh observation, done-only verdicts, seven post-effect answers, four
interruption variants, exact 255 choices and five preflight refusals, missing
observation-part ordering, owned text/image parts and exact request body,
final step-limit diagnostics, and extra duplicate-choice refusal. Actual direct
and native-task lanes, one mock response per expected request, explicit fake
callbacks and body closure. Source fixture generation is deterministic.

Reusable concurrent runner admission/close, Python dynamic annotation/getter,
awaitable/exception identity, user callbacks that throw rather than return a
typed failure, and exact remaining diagnostic cancellation interleavings are
not claimed. No production TLS or live provider verification.
