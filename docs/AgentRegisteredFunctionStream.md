# Explicit registered Agent foreground function stream

Focused native v0.29 candidate. A single explicit,
caller-bound tool may be resolved only from an observed, validated root
turn and matching function item/action. Next never invokes the caller;
ResolvePending is the opt-in caller action. Closing immediately after a
raw event never runs a tool. The bounded invocation ledger retains the exact
receipt before submission, deduplicates logical turn/call IDs even across
item and requires-action frames, and derives distinct stable tool result keys
from caller-supplied input key plus exact session/turn/call identity. The
existing manual Agent stream API remains unchanged. A repeated logical call
with validated equivalent JSON text/object argument representation retains the
first immutable receipt; changed or unvalidated conflicting arguments fail
closed before another callback or result POST.

Only exact 400 invalid_request_error / Unknown pending tool call: <id>
race permits up to three same-key repeat requests, with 100/300/600ms delays.
Other errors retain source details and no implicit replay. Ambiguous delivery
requires a distinct caller-controlled retry of the same immutable receipt;
cancellation preserves resolved data and blocks new dispatch.
No detached automatic tools, model-directed external effects, new capability,
production credentials, durable crash recovery or Python object identity.

The generator independently extracts ten exact synthetic frame cases and eight
argument/result duplicate combinations. Native focused fixtures exercise
creation with initial root event, duplicate calls and exact output,
known-pending retry versus unrelated 400, raw early close, nonstreaming
preflight and actual caller-controlled typed output. Some rootless source
creation cases deliberately cannot authorize a function until root identity
is observed.
