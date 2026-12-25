# Explicit hosted timing receipts in the foreground Responses runner

Based on the pinned `tests/lib/test_runner_clock.py` and
`src/openai/lib/responses_tool_runner.py`. The existing foreground function-only
policy stays the default. A caller explicitly opts into `hostedClock` and may
supply exactly one `{"type":"clock"}` tool declaration with auto selection.
The native runner continues to reject unrelated hosted tools, stream/eager,
background, previous-response or conversation mode. This extension does not
read the local clock, schedule a reminder, execute anything on behalf of the
model, or grant additional local function authority.

The native runner validates raw reasoning deadlines/current-time reminders and
complete hosted clock pairs, including UTC Gregorian leap-day and exact lexical
fractional text, before any native function callback. Valid timestamps retain
the original text; they are not normalized or rounded. The finite 1,024-byte
lexical cap deliberately refuses extreme inputs. Call and native item IDs are
unique across known history; a result must consume a matching prior call,
multiple pending calls may complete out of order, and hosted/local call IDs
cannot collide. Boundary restoration revalidates the complete history and exact
registry. A completed hosted clock result may be a final output without local
effects, but a timing reminder alone cannot be a final answer. Existing local
function reservations, durable returned receipts and uncertain-send refusal
remain unchanged.

Six exact fresh offline native fixtures passed, including direct/native-task
replay, malformed receipt, restored boundary and out-of-order pairs. Stream/eager
lanes, Python diagnostic strings and object identity remain explicitly unmatched.
No live provider or real credentials.
