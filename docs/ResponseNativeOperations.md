# Deep typed Responses and Conversation operations

The generated pinned response, item and event graphs are directly usable
through explicit typed entry points. Existing lightweight and raw APIs do
not change.

* `ResponseCreateParams.WithTypedInput` and its beta counterpart accept the
  complete typed input-item list. `CreateTypedResponse`,
  `RetrieveTypedResponse`, `CancelTypedResponse`, and the beta equivalents
  return a deeply typed response plus the original logical JSON.
* `CompactTypedResponse` and its beta counterpart preserve detailed usage.
  Typed Conversation item create/list/retrieve and beta input-item list
  helpers expose the pinned strict item and list shapes.
* `PaginateNativeResponseItems`, `PaginateNativeBetaResponseItems`, and
  `PaginateNativeConversationItems` use the existing bounded Core cursor.
  Stable/beta input items use the final item's ID, Conversation lists use
  the server page last_id. The pull iterator moves typed items in server
  order, retaining the corresponding original logical item JSON.
  Inspect StopReason; an explicit page limit can be increased, but unsafe
  or repeated continuations are not replayed.
* `StreamTypedResponseEvents` and `StreamTypedBetaResponseEvents` decode
  the pinned event union and return both typed and raw logical wire.
  `ResponseManagedStream.NextNative<T>` uses the linear managed owner.
  Always Finish or Close even after a failure. Invalid strict terminal
  decoding records a failure and cannot report completed.
* Typed WebSocket event encode/send/receive helpers reuse the explicit
  socket transport and validate stable/beta client discriminants. The
  typed buffer append constructors only encode bounded caller-supplied
  MediaFile bytes. No implicit file access, network send, tool execution,
  automatic replay, reconnection or multi-lane session is performed.

Strict typed decoders reject shapes outside their pinned graph. Unknown
object members are preserved in the raw logical copy, not silently guaranteed
to round-trip through typed models. Use existing raw APIs for unknown future
event types, and explicit compatible projection for supported loose response
shapes. Local mocked HTTP and offline WebSocket wire fixtures are not live
native TLS, WSS interoperability, or full Python/Pydantic behavioral parity.
