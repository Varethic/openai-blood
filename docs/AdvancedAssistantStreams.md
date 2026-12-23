# Assistants stream lifecycle

The pinned Assistants resources remain available with their callback streaming
helpers. The optional native `AssistantManagedStream` adds linear iteration,
incremental accumulation, current snapshots and final getters for the three
source streaming operations:

- `.CreateThreadAndRun` (combined thread/run creation).
- `.CreateRun` (run creation on a known thread).
- `.SubmitToolOutputs` (an explicit caller-supplied tool output request).

The helper sets the wire `stream:true`, preserves the required Assistants
beta header, uses the prepared resource's original path, and owns its
incremental event reader. No tool or command is invoked automatically.
Closing the stream closes the response body; it does not cancel the run.

```blood
let stream = AssistantManagedStream.CreateRun(config, threadId,
    BetaThreadsRunsCreateRequest { assistantId: assistantId })?
defer stream.Close()
loop {
    let .Some(event) = stream.Next()? else { break }
    let current = stream.Snapshot()
    let textFragments = stream.LastTextDeltas()
}
let run = stream.FinalRun()?
let messages = stream.GetFinalMessages()?
let steps = stream.GetFinalRunSteps()?
```

The draining getters consume any remaining events before returning the
observed final run, messages or steps. The stream reports a run only after
a known terminal run event; `requires_action` is a terminal stream state,
not a completed run. `.ReadState()` distinguishes an explicit SSE done
marker from EOF; EOF without an observed terminal run raises an incomplete
result. Use raw snapshots and the current run's status to decide whether to
supply manual outputs, stop, or report failure. An error event is retained in
the collector and the draining helper fails with a remote error.

## Delta accumulation and snapshots

`MergeAssistantDelta` follows the pinned stream's data-merge algorithm:
append string fragments, add numeric fragments, merge nested maps, append
primitive arrays and merge object arrays by index, including repeated indexed
fragments in the first chunk. Index and discriminator fields are replaced,
not concatenated. For malformed streams the Blood implementation rejects
negative, sparse and invalid indices, duplicate keys, out-of-range integers,
non-finite numeric sums, and resource-limit violations instead of silently
shifting a sparse entry or overflowing. There are explicit byte, array,
nesting and traversal budgets.

`AssistantStreamCollector` can also consume events fed by a caller.
It correlates thread and run identities, associates interleaved message
deltas by message ID, and accumulates run-step tool-call arguments and nested
output fragments. Authoritative terminal message and step events replace
partial snapshots. `.CurrentMessage()` and `.CurrentStep()` return raw
snapshots; `.MessageSnapshots()` and `.StepSnapshots()` preserve insertion
order, raw unknown fields and the terminal flag. A partial raw snapshot
may not yet decode into the full typed model; use `.Typed()` when all
required fields are present. `.ToolCalls()` exposes the typed transparent
tool-call forms without dispatching them.

The callback conveniences remain separate; this synchronous iterator is
not Python's subclassed event-handler or background async runtime.
It uses the shared [linear SSE reader](AdvancedManagedAgents.md#shared-sse-reader-and-verification)
and requires explicit closure, including on early stop. Native isolated
fixtures exercise scalar/indexed accumulator behavior, malformed and
overflow cases, actual three prepared HTTP routes with captured request
body and headers, interleaved messages, partial and terminal tool-call
snapshots, final getters, wrong identities, remote error and incomplete EOF
with zero leaked body handles. No real credentials or external service
calls are involved.
