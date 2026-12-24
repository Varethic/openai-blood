# Live transcript projection

The independent SDK implements the pinned OpenAI Python Live transcript grouping
policy as an explicit clock-driven state machine, without binding callbacks, a
scheduler, a network connection, or an audio device. No provider calls or audio
are needed to use the projection.

Create a `LiveTranscriptState` with a caller-supplied unique local ID prefix and
optional `LiveTranscriptOptions`. Push a `LiveTranscriptFragment` and its
nonempty event ID, or the original Live JSON event with `PushEvent`. All time
arguments are monotonic local milliseconds. `Delay(now)` gives the delay for
the next caller-owned one-shot tick, or `None` when idle. Invoke `Tick(now)` at
that deadline and consume its ordered `LiveTranscriptUpdate` snapshots. A
changed `Revision()` indicates that accepted input changed the scheduled
deadline, even when no segment has yet been emitted; unrelated, duplicate, or
empty text events do not reset it. A real `session.closed` event or explicit
`Close(now)` flushes once. Snapshots are independent owned values rather than
server conversation IDs; editing a caller's copy cannot change previous or
future SDK state.

The policy retains same-interval 50 ms settlement, user/assistant turn priority,
source timeline anchoring and reset, predecessor linkage, deduplication,
fractional timing thresholds, and bounded acknowledgment suppression. Only
public input/output transcript delta and session closure events are consumed.

Safety adaptation: callers serialize access, choose a unique prefix, provide a
monotonic finite local clock, and own timer cancellation. Inputs are validated
before changing state. The SDK limits retained input to 64 MiB and at most
1,000,000 unique events by default; callers can lower these limits. This is
intentionally not a promise of Python's unbounded memory behavior. Unicode
normalization uses Blood's Unicode tables and the pinned explicit ECMAScript
whitespace set; differences between Unicode database versions are possible.
Blood's owned snapshots are not Python frozen objects, and this explicit-clock
projection does not itself implement Python's listener registration, async
serialization, callback execution, or automatic timer scheduling.
