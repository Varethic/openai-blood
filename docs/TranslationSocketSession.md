# Foreground Realtime Translation session

`PrepareTranslationSocket` and `OpenTranslationSocket` are explicit
OpenAI-only, trusted-adapter entry points for the pinned Realtime Translation
route. The plan validates a bounded model and rejects `intent` and ambiguous
model overrides before transport. Use typed `defaultQuery` for query values;
Core deliberately refuses query-bearing base URLs. Provider-specific Azure
and Bedrock client types are not accepted by this entry point.

The linear `TranslationSocketSession` sends typed-known commands; one
`session.close` moves the session to finishing and repeated finish calls do
not send another frame. Later input is rejected. `Next` retains both original
raw JSON (future fields included) and a native typed event. An incomplete
`session.closed` event fails validation without finishing or discarding later
frames. Only a complete typed terminal finishes; EOF cannot count as success.
No failed or uncertain write is automatically replayed.

`DrainTranslationSocket` consumes the handle, performs a single finish,
invokes the caller's bounded event visitor and closes once. It returns the
original work issue and separate cleanup issue rather than masking one with
the other. Count and transport deadline are finite. Cancellation is
cooperative at frame boundaries; a trusted adapter must enforce its own
transport deadline. This is not the Python background reader/close worker,
async context exception machinery, automatic credential-refresh/reconnect or
unbounded default frame size. No production/native provider socket is used
by these tests.
