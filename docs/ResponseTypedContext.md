# Native Responses and Conversations context graphs

[ResponseTypedContext.json](ResponseTypedContext.json) maps 28 pinned
upstream references to concrete native Blood declarations. Fourteen were
previously unreconciled API-index references: beta compaction, response,
context input-item, input, steer input/content/required input, beta item
list; stable context input-item, input, steer input/content/required
input; and Conversation item list. Ten earlier group-based alternate
representations now have dedicated typed declarations. The remaining
four roots deepen existing stable Response, CompactedResponse,
ResponseInputItem and ResponseOutputItem support.

The graph contains 866 emitted records, closed literal enums,
tagged/structural unions and transparent sequence or object types, as
well as 705 explicitly documented structurally and semantically
compatible nested definitions reused within the graph. These aliases
are not additional model declarations. The generator reports zero
unresolved annotation fallbacks. User-controlled JSON/schema fields
remain open JSON when the source schema is open.

Native records expose source-declared nested fields, including response
output content, typed tool definitions and calls, steer input, usage and
compaction details, beta agent messages, and conversation items. Typed
request fields preserve required, nullable, omitted and optional
nonnullable distinctions. Response records accept missing optional
fields and may canonicalize them to JSON null on re-encoding; use raw
operations when the exact provider payload or unknown fields matter.

~~~blood
let input = std.json.decode<openai.ResponseTypedResponseInput>(
    r#"[{"content":"hello","role":"user"}]"#
)?
let body = openai.EncodeTypedResponseValue(input)?
assert body.is_array()
~~~

For overlapping discriminators or untagged record alternatives, the
codec rejects an explicitly incompatible discriminator, prefers a
candidate that can roundtrip the logical JSON exactly (object key order
is not significant), then prefers the candidate with the most matching
declared top-level fields. Remaining ties use pinned ordering. Native
literal and nested required-field checks still apply. This is a
source-informed union policy, not a claim to duplicate Pydantic's
runtime-specific smart-union or coercion behavior. Closed unions reject
unknown arms; the separate raw API remains available for future
provider payloads.

Computer actions, environment declarations, tool payloads and beta agent
structures are wire data only, not local execution commands.

## Reproducibility

~~~sh
python tools/GenerateTypedResponses.py --archive /path/to/pinned.tar.gz --roots tools/ResponseTypedContextRoots.json --previous docs/ResponseTypedEnvironment.json --previous docs/ResponseTypedContent.json --previous docs/ResponseTypedTools.json --output /path/to/new-directory --label Context --reuse-literals --score-ambiguous --deduplicate --semantic-deduplicate
~~~

The generator's earlier Environment, Content and Tools invocation modes
reproduce all 45 released generated files byte-for-byte. The optional
semantic deduplication mode only applies to this newer graph and
subsequent callers that explicitly select it. It reuses nested closed
literal domains, checks semantic source role for untagged equivalent
records, and reduces unrestricted anonymous string unions to their
actual open string type.

There are 1,559 generated native tests split across 33 focused files,
each with at most 48 tests. They check logical roundtrips, determinism,
required fields, presence and null constraints, allowed literal values
and distinct discriminators. For overlapping discriminators, fixtures do
not assume a unique variant when multiple source alternatives legally
accept the same wire object. Tests preserve array order, field presence,
null and all logical values. No live endpoint or secret is used.
