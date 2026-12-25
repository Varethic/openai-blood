# Parsed Agent output with retained raw result

Explicit typed
foreground projection retains the complete raw successful Agent result and a
separate typed decode result; failed/cancelled/incomplete turn reasons never
become parse errors. Existing independent final-text-part parser and immutable
strict-output schema APIs remain unchanged. Exact pinned source cases
cover creation/followup with progress and repeated parse, missing/invalid final
JSON, hosted failures, conflicting format before HTTP, local URL/root-list
parsing and six independent final-part layouts. No automatic tool invocation,
Python model identity, live provider, or production TLS claim.

An explicit native output-schema notice review preserves
raw invalid output-text membership, reports the exact redacted source field
message and offers caller-selected report/reject policy. No ambient Python
warning filter or exception context. The focused native fixture covers both
ordinary and rejected layouts in direct/native-task lanes.
