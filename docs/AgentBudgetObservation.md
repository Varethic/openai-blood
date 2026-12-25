# Explicit native Agents budget observation

Based on the pinned `tests/test_agents_budget_events.py`. The caller opts into
bounded foreground observation using `ObserveCreatedAgentBudget`,
`ObserveExistingAgentBudget` or `ObserveAgentBudgetTurn`. Existing strict
`AgentManagedStream` behavior is unchanged. The observer retains raw warning
IDs and exact creation-versus-existing feed duplicate behavior, rejects
conflicting duplicate payloads, and keeps the result collector's typed terminal
outcome. A malformed or contradictory private budget snapshot can be delivered
as raw data but cannot bind or end a result. Foreign-session limits do not
end the root result. The follow-up variant retains the safe preflight and
open-before-send order and explicit idempotency policy. No automatic tool
submission, replay, host operation, or unbounded subscription is added.

Nine fresh native fixture tests passed, including all 34 source-derived event
scenario combinations in direct and actual native-task lanes, typed warning
and error projection, caller-created/follow boundary read counts, the extra
contradictory identity guard, and exact nonstreaming raw creation with one POST
and no event-version header. One synthetic SSE frame per owned body read
measures the actual limit boundary and close, not coalesced transport reads.
The fixtures compare exact raw payloads without claiming Python exception or
object identity. No live transport, credentials, or production TLS claim.
Strict typed model APIs and custom error handling remain unchanged.

Regenerate synthetic source fixtures with `tools/GenerateAgentBudgetFixtures.py`
against the repository's pinned upstream archive.
