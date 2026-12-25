# Pinned Agent environment event lifecycle

Two exact tests/test_agent_session_environment_reset.py declarations and exact source-derived environment schema graph (3 roots,14 nodes): eight reset count/turn/strict/direct-task and four lifecycle strict/direct-task branches. Actual GET and owned SSE reader maintain exact raw JSON, explicit null/present fields, typed reset event ID/count/environment and suspended/expired nested environment status/error. Both fixture groups passed.

Separate tests/test_agent_memory_history.py::test_agent_and_history_session_tools verifies value/null/omitted memory_store_id alias using actual persisted Agent and empty-page history-session continuation, typed native fields and raw presence, three requests and closure. Minimal pinned envelope not fabricated. Actual native third fixture passed. No real user environment reset, access or external service.
