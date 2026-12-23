# Additional advanced public representations

[AdvancedPublicShapes.json](AdvancedPublicShapes.json) maps eight previously
unreconciled public names to exact module-qualified OpenAI Python source
classes or aliases at the pinned commit. These are named Blood wire types,
rather than speculative mappings based on names.

The shared Decision text, image and JSON input response records are distinct
from the similarly named request dictionaries. The transparent
`AdvSharedDecisionQuestionInputPart.Kind()` dispatches three known wire
discriminants and preserves future variants as raw JSON. JSON input data can
be inspected as an object or array of objects and explicitly validated
against the documented depth (32 containers), 10,000-value and 256-KiB
compact UTF-8 JSON bounds, rejecting duplicates. Image validation checks
wire literals without accessing remote images.

The cost quantity unit is an open string, preserving unfamiliar units.
Automation metadata is a string map; Live Decision JSON objects permit
arbitrary nested JSON values, including null. Realtime tool configuration
is a typed array of the existing canonical function/MCP union; call
`.Kinds()` to inspect variants.

Existing operation models continue using their compatible flattened types
where the upstream alias had been flattened. Named response/alias
representations add no new wire keys or required constructor arguments to
existing SDK users. Strict validation is opt-in and does not replace
server-side validation. The original transparent unions preserve raw input;
projecting a typed record may omit unknown fields. Offline tests do not
establish live-provider or complete Python runtime parity.
