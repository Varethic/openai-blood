# Explicit split-phase socket send ownership

`NewSocketReservedSendQueue` bounds total UTF-8/binary message bytes and frame
count including a reserved/outstanding write. `Begin` returns an owner and
generation ticket. `OfferNext` hands the current frame to application I/O;
`Resolve` accepts exactly one known disposition. Confirmed writes retire;
definitely unsent frames return ahead of newly queued frames. Uncertain
writes are returned separately and are never replayed by the SDK.

The application can protect the queue in its own mutex while releasing that
lock for I/O. `Drain` returns unoffered frames but retains the offered byte
charge and owner. `Seal` additionally closes future admission, including
conditional admission. A known unsent write resolving after a seal returns
separately rather than reopening a closed queue.

This is a native explicit state boundary for the pinned Python send queue
and terminal flush cases, not an automatic reader, reconnect manager, async
waiter, or callback under a lock. There is no provider traffic or hidden
replay. See [BehaviorParity.md](BehaviorParity.md) for exact source-definition
coverage and limitations.
