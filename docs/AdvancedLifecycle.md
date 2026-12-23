# Session lifecycle

## Recovering a WebSocket session

Use `ReceiveSocketRaw` when the difference between text, binary, a normal close
(with code and reason) and transport EOF matters. Reconnect only after the
original linear connection is closed or aborted. `ReconnectSocket` applies
the pinned recoverable close codes, up to five attempts by default, with
exponential backoff, a cap and 75–100% jitter. Its explicit callback may
abort before a new handshake, or replace the next query and allowed headers.
Every attempt builds a new authenticated WSS handshake; it never turns off
certificate verification. This is a synchronous, caller-driven helper,
not a background task or a guarantee that the server resumed session state.

`SocketSendQueue` provides bounded FIFO admission for text and binary frames.
The caller provides a validation predicate for replay eligibility. The queue
retains a definitely-unsent head for later use and reports an uncertain write
separately; it never automatically retries a possibly delivered frame. Call
`Drain()` if reconnect is cancelled, or `FlushSocket` after reconnection.
The byte limit defaults to 1 MiB, with an additional empty-frame count limit.
This API neither supplies Python's concurrent send lock nor executes tool
callbacks on received events. Offline tests do not claim live WSS interop.

## Collecting a hosted agent's final answer

Create an `AgentResultCollector` for the session ID, then pass each decoded
server event to `.Accept(event)`. It observes one root turn only. Messages
from another session or turn, subagent turns, and commentary are not final
answers. A repeated message ID replaces the earlier snapshot; the result's
messages follow their upstream output indices, not arrival order.

After the completed turn reaches an idle or terminal session boundary, call
`.Finish()`. The result exposes the typed turn and messages; `.OutputText()`
concatenates final output text, and `.Parse<T>()` checks that *every* output
text block decodes as T, returning the first decoded value. There is no
implicit execution of tools, logging of response bodies, or credential use.
If the session requires action or the turn fails, inspect the collector's
`turn`, `requiredActions`, and `.Messages()` for context. Truncated event
streams are not reported as successful. Message and byte budgets bound
retained contents.

The collector is synchronous and externally fed. It does not start,
resume, or cancel a remote turn, and is not Python's asynchronous context
manager. Offline native fixtures cover root/child session correlation,
message replacement and ordering, parsing failures, limits, and action
boundaries.
