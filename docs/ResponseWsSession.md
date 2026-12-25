# Explicit foreground Responses WebSocket session

The native foreground lane router preserves received UTF-8 and binary JSON
frames and unknown members. A default lane and caller-registered named lanes
have finite event, byte, frame, and lane bounds. Unclaimed or detached-lane
events remain observable through the default lane but cannot complete a
different lane's create reservation. Detached IDs reserve their original
capacity until this session is closed. Malformed/overflow conditions preserve
previously queued events and then expose a distinct failure, not silent EOF.

The linear trusted socket session supports explicit create reservation and
caller-driven `Pump` / `Pop`. A typed response terminal requires a nonempty
matching response ID (and cannot match a previously completed identity); absent/null terminal responses
do not fabricate a successful result. `CompletedCreateRaw` returns original
terminal JSON only after valid completion. A finite completed-ID budget per lane prevents older stale IDs being accepted. Explicit null/mismatching lane controls and invalid empty buffer references are rejected before reservation. Definitely-unsent writes release
reservation; uncertain writes never replay and stop further admission.

This is not a background async reader, automatic reconnect/migration, steer
or input-buffer command manager, full output accumulator, or production
WebSocket/TLS guarantee. Applications explicitly close the handle and
provide trusted transport. The tests are synthetic offline only.
