# Decisions exact prompt cache request wire

Add a checked raw Decisions create planner that retains exact supplied JSON
membership after validating the pinned request graph and projecting the
ordinary typed request. This deliberately mirrors the released Agent
checked raw-wire approach: generic nested Option decoding can otherwise
collapse missing and null during reconstruction. The planner never sends
anything by itself. The four exact pinned test_decision_prompt_cache.py
requests (explicit, implicit, nulls, omitted) are deterministically generated
from the pinned source literals, verified against source hash, and exercised
as direct and structured native-task stub requests. The upstream intentionally
loose empty-usage reply is preserved raw instead of invented required usage
counts. Legacy text/image/shared breakpoint native type constructors and
shared typed fields are tested separately; exact Python module reflection
and get_type_hints identities remain language-specific and partial until
separately reviewed.

Both direct/task fixture groups, check, lint and the integrated native gate passed. No source request has been sent to an external provider or actual model/credential used.
