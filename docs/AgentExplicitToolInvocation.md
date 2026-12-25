# Explicit caller-owned Agent function invocation ledger

Caller owns
an in-memory bounded ledger, registers one explicit typed argument codec,
validator and handler, and decides if/when to invoke and submit a receipt.
No automatic HTTP, external tool, model-directed executable, or retry occurs.
Exact identity and signature deduplicate repeated source calls before either
application callback; conflicting duplicates fail closed. Reserve before
application invocation, retain attempted/returned markers and typed success,
invalid arguments, handler failure or invalid output. Submission is an explicit
caller-visible value, never a hidden side effect. Optional raw validator
supports field membership/constraints beyond the static codec. Raw output must
be bounded, well-formed JSON and finite where numeric. The same typed output
conversion retains null, text, exact content parts or compact business data.
No Python annotation inference, awaitable identity, durable crash recovery,
concurrent shared ledger or automatic Agent stream dispatch is claimed.
