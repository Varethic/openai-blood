# Explicit native caller selection for the foreground function runner

The historical pure-function runner remains direct-only by default. An explicit
`ResponseFunctionCallerPolicy` can represent a direct/programmatic allowlist,
including an empty allowlist, or the pinned service-default omitted or null
state. These are caller-selected declarations, not permission to invoke external
hosted, browser, computer, shell or programmatic tools automatically. All handlers
are still explicitly supplied pure native callbacks. Wire metadata is captured
in the registry and durable checkpoint, so later caller mutation or restored
registry differences cannot widen selected calls. Validation checks native caller
metadata and the actual captured allowlist before argument JSON parsing and
before any sibling handler effects. Already-resolved imported history is checked
for native shape, not re-admitted or executed under a new caller policy.

Unknown replay fields, non-foreground/eager transport and hosted tool execution
remain deliberately outside this strict function-only API. The exact source
runner declares broader variants and is tracked as partial or missing until
those effects and lifecycle contracts have independently verified safe native
alternatives. No external tools or provider requests are triggered by the policy.

The candidate fixtures also cover an input registry widened after admission,
durable omitted/null/explicit policy identity and failed mismatched restore,
completed historical calls with a now-excluded caller and no new receipts,
native optional caller/async/namespace metadata including an empty program
caller ID, and duplicate policy entries rejected before dispatch. Unknown
server extension metadata is not silently replayed, so the full pinned
metadata/future-field and stream/eager caller matrix remains partial.
