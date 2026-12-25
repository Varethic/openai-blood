# Pinned usage and project/subagent wire behavior

Four exact offline native tests manually preserve the actual pinned
test_usage_cache_write.py (direct/task, completions/decisions, 73/0/null/omitted),
test_usage_completion_window.py (costs/completions, all three returned windows,
opaque next cursor, grouped bracket parameters and explicit null versus missing),
test_project_api_key_status.py (three strict retrieves, query true/false/omission,
one list query, admin credential selection and exact response presence), and
test_subagent_usage.py (three strict retrieves plus one list, beta header, exact
five token values and null/omitted distinction). All records, credentials,
origins and HTTP replies are synthetic. The two strict paths project from the
same checked response, never resend to inspect raw fields. The fixture catalog
is an exact subgraph of the published operation wire catalog, regenerated using
the existing renderer and pinned source hashes. No upstream code executes.
No production implementation changed for these fixtures.

All four exact native fixture groups, check, lint and integrated gate passed. Python class identity and fields_set adapt to typed DTO and original validated raw members. No live provider or registry action.
