# Explicit bounded raw server-sent event decoder

`NewRawSdkSseDecoder()` provides a raw frame reader over caller-supplied
byte chunks and offset, preserving optional event names and IDs, metadata-only
frames, multiline data, UTF-8 and persistent event identity. Use `Step` repeatedly
until the input offset is exhausted; `Finish` validates any final partial line,
discards undelivered data (no invented event), and resets buffers. `Abort`
explicitly clears state. `Pending` reports byte counts and presence, not payload.
The existing `NewBoundedSdkSseParser` retains its tested media defaults,
normalized `message` event, metadata suppression and strict incomplete EOF.

The default caps remain 16 MiB per line, 32 MiB per event, and 8 KiB metadata.
An explicit raw-only limit up to 128 MiB per line/event supports the pinned
64 MiB+1 payload without accepting unlimited allocation. Limits are caller
controlled, finite, and oversize or malformed input fails closed. The raw
retry value is bounded native signed `i64`, not an arbitrary Python integer.
The decoder does not perform HTTP I/O or automatically drain a connection;
transport ownership, deadline, cancellation, custom callback/decoder and
precise Unicode error location semantics are separately audited.

`VisitRawSdkSseFrames` uses a caller-owned `http.OpenedResponse` and the
existing bounded detailed media read and cancellation lifecycle. A typed
callback receives frames one by one; its false return closes the body without
reading another frame, an explicit finite event limit fails closed, and an
invalid limit closes the incoming ownership handle. Raw `[DONE]` is data, not
an automatic sentinel in this API. Exact ten source frame variants and early
stop were tested through actual injected opened HTTP responses in direct and
structured-task lanes, separately from the pure decoder tests. This does not
establish HTTP/1.1 asynchronous DONE-tail drain/connection reuse or live service
interoperability.
