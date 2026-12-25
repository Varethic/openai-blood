# Typed JSON routing order

The pinned test_request_body_routing_order.py observes root member order with
one MiB inputs in both client flavors: model, stream (when applicable),
service_tier (when present), then input/messages. Chat parse specifically
includes stream=false; Responses omission remains omission. Generated native
typed records previously serialized in declaration order. This isolated
correction applies only to SDK-owned typed Chat parse and stable/beta
Responses create/stream plans, preserving optional explicit null/false,
unknown typed wire nodes and other members; generic caller-owned raw JSON is
not reordered. The exact tests inspect actual stub request bodies for four
precise source cases in direct and structured task execution, plus exact
integer and raw-body no-rewrite regression. Python's separate mixed Unicode,
inline media, float formatting and actual HTTP Content-Length byte comparison
is not claimed by this change. The native Responses no-schema plan is the
idiomatic typed response route, not a Python dynamic parser/context identity.

Both exact focused fixtures, check, lint, regressions and integrated native gates passed.
No production transport or live provider claim.
