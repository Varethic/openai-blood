# Agent domain error event entrypoints

The pinned test_agents_error_events.py declaration has four creation/follow and
named/unnamed cases, in both Python client flavors. Existing released budget
fixtures already preserve typed errors, but not this exact error, unknown
future event, warning and idle four-frame sequence. This additional exact
native test uses the published one-frame stub body and exact source-derived
budget payloads, preserves all event IDs/raw fields, validates the typed error,
unknown kind, budget and idle classifications, checks one HTTP request and
closes the owned body after exactly four reads, directly and through actual
native structured tasks. No event dispatch or provider action is performed.

Exact focused fixture, check, lint and integrated native gate passed.
