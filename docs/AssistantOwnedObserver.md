# Explicit owned Assistant observation

Source pin: openai-python `3e432ed070623e8b2ea7e131d06b297ca0d36b73`.
The historical Assistants surface remains source-compatible and is not a
live-service availability claim. The two pinned callback definitions in
`tests/test_httpx2.py` distinguish accepted-body read failures from exceptions
raised by user callbacks in the same stream.

`VisitObservedAssistantRun` uses the existing managed reader, enables detailed
read timeout phases, and closes its accepted body on all outcomes. It
calls the user timeout callback only for a genuine reader timeout; the
separate failure callback receives the source and optional phase. A caller
event callback returns an explicit `Result<bool,PreparedFailure>`: true
continues, false stops, and Err preserves that native typed failure in the
report without treating it as a read timeout. The returned bounded collector
snapshot retains already-observed state. A report never displays its raw
contents by default. No replay, remote cancel, automatic tool handling, or
live request is added.

The pinned HTTPX2 tests parameterize real error classes and Python exception
identity. Blood native read timeout vs generic protocol/decode transport error
is an explicit alternate; the legacy reader intentionally groups the latter
two error families, and cannot claim the entire first upstream definition.
The second hook test's exception cause/object identity is Python-specific;
the equivalent portable behavior is source-specific typed failure, exactly
one hook/error notice and no timeout notice, including native structured task
lanes. Existing default stream behavior remains unchanged.
