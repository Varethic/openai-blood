# Source-pinned Advanced deprecation metadata

`AdvancedRouteDeprecation("client.beta.threads.runs.create")` returns the
precise operation and message on the currently pinned source, before argument
validation or dispatch. `AdvancedDeprecatedOperation` is the typed inventory;
`AdvancedCall.DeprecationNotice()` returns the matching metadata for a
constructed plan. Explicit lookup is useful even when an empty path ID will
be rejected. Notice values are not request fields or headers, do not affect
retry or route semantics, and are never logged automatically. Conversion to a
generic `PreparedRequest<T>` retains the HTTP contract, not Advanced metadata;
inspect the original call or lookup before conversion.

The source extractor selects final runtime Sync/Async API resource method
implementations rather than overloads or wrapper classes, verifies equal lane
messages, rejects ambiguous categories/messages, and records 24 deprecated
operations (five Assistants, eighteen Threads family, and Completions). The
fixture generators check all 248 pinned warning declarations through 40
ordinary, seven stream, and nineteen path groups with direct/native-task
lanes. These are explicit native notice alternatives, not Python warning
object/filter/stacklevel identity or evidence of the availability of a retired
API. No live provider requests are needed.

All 248 pinned warning assertions now have an explicit operation/message
fixture, but the 42 generated invalid-ID definitions remain conservatively
partial pending field-specific native diagnostic details. No prior warning
credit is inferred from the existing typed InvalidRequest alone.
