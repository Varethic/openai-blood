# Lazy structured Chat raw response parsing

A typed structured Chat plan now also exposes `SendRaw(config)` and
`ParseRawResponse(response)`. The former sends once, returning an inspectable
buffered response; the latter interprets that response through the original
plan's caller schema and tool policy. It neither sends a second request nor
modifies raw response bytes. HTTP status, response-byte limits and detailed
malformed-response failures remain explicit. Content-filter/length and
structured parse failures keep their existing typed semantics.

Pinned source fixtures use both recorded reference response shapes, validate
the exact parsed location values and preserved completion fields, verify
the structured-helper request marker, and parse the same response twice
without replay. Native structured tasks exercise the same transport behavior.
This is an explicit caller schema/native codec path rather than automatic
Pydantic reflection, Python raw-response class identity or live service.
