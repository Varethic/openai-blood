# Pinned Agents default environment and wire replay

The deterministic source generator extracts exact synthetic inputs, responses
and replay variants from the pinned Python tests without executing upstream.
Six fresh native fixture tests passed: inherited/explicit-none creation,
three hosted environment variants (ordinary and checked strict response),
retrieved text and JSON-schema Agent snapshots, the streamed omission/new event,
three update presence/clear cases and nullable typed constructor/rejection
checks. Direct and actual native-task lanes compare the exact request body,
protected beta header, raw response field presence, typed projection and
owned body closure. No environment or skill is executed.

Blood 0.0.21's derived `std.Json` decoding of `Option<Option<T>>` was observed
in native tests to collapse an explicit wire `null` to the outer `None`.
Explicit typed construction with `.Some(.None)` encodes `null` correctly.
Existing typed helpers therefore remain unchanged. For caller-owned retrieved
JSON, `PrepareBetaAgentsSessionsCreateWire` and `PrepareBetaAgentsUpdateWire`
validate the pinned request graph, project its native DTO, apply the existing
path/config/header guards, and preserve the original JSON text; those APIs
reject duplicate keys and unknown fields by default (explicit checked options
may opt into future fields). This fixes the tested null-loss replay/clear
case without weakening the generic codec or silently changing its semantics.
Use an explicitly constructed typed request for new known fields, or the
checked wire API where raw nullable membership must be retained. Caller obtains
raw JSON through explicit access and must protect sensitive data.

Native snapshots preserve exact omitted versus null keys rather than emulate
Python `model_fields_set`, object identity, or `to_dict` reflection. No live API
or provider execution. Regenerate source fixtures with
`tools/GenerateAgentDefaultEnvironmentFixtures.py` against the pinned archive.
