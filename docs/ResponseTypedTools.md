# Native Responses tool, replay and update unions

The [typed tool catalog](ResponseTypedTools.json) traces 12 pinned source
roots, including ten additional previously unreconciled public API-index
references: stable/beta context tool parameters and computer-action lists,
beta computer actions, replay tools, MCP error variants, tool definitions,
tool update and entry unions. The response tool-choice aliases are also
represented as native Blood unions (string options and object variants).

This graph emits 186 native records, literals, tagged/structural unions
and transparent aliases, and explicitly records 89 equivalent nested
source definitions using the same ordered wire fields, required/nullable
semantics, and nested type structure. Distinct public roots keep their
own native declarations. Identical anonymous closed literal domains are
reused across catalogs; these are not counted as new model declarations.
The graph has no unresolved or recursive annotation fallbacks.

A tool definition and a replay tool are distinct upstream unions. A typed
update can be a replacement or incremental change; the nested entries
are typed definition/reference variants, not unchecked JSON wrappers.
Context tool parameters correctly preserve required nullable parameters
and strict fields, and optional nullable description/allowed-callers
fields separately preserve missing versus null.

~~~blood
let tool = std.json.decode<openai.ResponseTypedResponseContextToolParam>(
    r#"{"name":"lookup","parameters":null,"strict":null,"type":"function"}"#
)?
if tool is .FunctionToolParam(fnTool) {
    assert fnTool.parameters is .Null
    assert fnTool.strict is .Null
}
let wire = openai.EncodeTypedResponseValue(tool)?
~~~

These are wire codecs only. Computer actions, shells, tools, environment
definitions and update payloads are data; decoding or encoding them does
not execute anything or authorize local/system operations. User-supplied
schemas and unrestricted JSON objects remain dynamic.

For a discriminated union the type discriminator and nested required
fields are checked. Where a discriminator overlaps or an untagged union
contains multiple valid record arms, the codec selects the compatible
arm with the most matching top-level declared fields, breaking ties in
pinned order. This avoids choosing a less-specific shape solely because
it appeared first. It does not claim full Pydantic smart-union scoring,
coercion, validation or reflection. Raw operations preserve future
unknown payloads independently of these closed typed codecs.

## Regeneration and fixtures

The optional generator settings reduce repeated native definitions;
without these settings the Environment and Content generation commands
produce byte-identical output to their earlier releases.

~~~sh
python tools/GenerateTypedResponses.py --archive /path/to/pinned.tar.gz --roots tools/ResponseTypedToolsRoots.json --previous docs/ResponseTypedEnvironment.json --previous docs/ResponseTypedContent.json --output /path/to/new-directory --label Tools --reuse-literals --score-ambiguous --deduplicate
~~~

319 generated native tests cover exact wire roundtrips, required keys,
optional nonnullable properties and closed literals. Four additional
fixtures verify nested tool update payloads and ambiguous matching,
required nullable function arguments, the typed choice/context function
on the actual stubbed stable Responses creation route, and data-only
computer action parsing. No live credentials or API requests are used.
