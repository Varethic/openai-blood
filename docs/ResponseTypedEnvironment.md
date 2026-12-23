# Native typed Responses environment and tool references

These additive codecs represent 29 pinned public Responses type references:
beta container configuration/network policy/domain-secret records, local and
inline skill records, skill and tool references, provider-defined hosted
tool references, stable/beta tool choices, and beta namespace search output.
The [machine-readable source catalog](ResponseTypedEnvironment.json) maps
each public reference and every generated record/literal/union to its
pinned upstream definition.

Unlike the earlier shallow shape views, these models use native Blood
records, closed literal enums, typed arrays/maps, and native enum payloads
for each union arm. For example, a decoded container has a typed network
policy union; an allowlist policy contains typed domain-secret records;
a skill list contains typed skill-reference or inline-skill payloads.
A namespace search result contains function/custom tool variants, and a
custom tool's text or grammar format is also a native union.

~~~blood
let config = std.json.decode<openai.ResponseTypedBetaContainerAuto>(
    r#"{"type":"container_auto","memory_limit":"4g","network_policy":{"type":"disabled"}}"#
)?
if config.networkPolicy is .Some(policy) {
    if policy is .BetaContainerNetworkPolicyDisabled(disabled) {
        assert disabled.wireType is .Disabled
    }
}
let wire = openai.EncodeTypedResponseValue(config)?
~~~

Use the generic EncodeTypedResponseValue and DecodeTypedResponseValue
bridges to compose these values with existing dynamic response/request
fields, including the typed tool choice with the beta Responses creation
entry point. The existing SDK interfaces remain unchanged. These codecs
only model wire data. They never execute a tool, activate a skill, read
the local filesystem, make a network call, or populate a domain secret.

Closed literals and required fields are validated by native JSON decoding,
including nested discriminator checks. Unknown future wire shapes can
still be retained by the original dynamic operations. Optional returned
properties may be normalized to null when decoded and re-encoded; they
do not claim exact Python model-fields-set semantics. Request records and
future typed slices use distinct parameter schemas where appropriate.
Open-ended JSON Schema and object fields remain dynamic by design.
Ambiguous structural unions choose the first compatible pinned arm in
source order; Python/Pydantic smart-union, coercion and reflection
semantics are not claimed.

## Reproduction and verification

The source archive is the pinned public commit
3e432ed070623e8b2ea7e131d06b297ca0d36b73. The generator parses Python
source via its AST without importing or executing upstream modules.
It writes only to a new/empty directory.

~~~sh
python tools/GenerateTypedResponses.py --archive /path/to/pinned.tar.gz --roots tools/ResponseTypedEnvironmentRoots.json --output /path/to/new-directory --label Environment
~~~

The catalog contains 74 native model declarations including nested
literal and union nodes. There are no unresolved annotation or recursive
fallbacks in this environment slice; intentionally open JSON fields
remain explicit. Fixtures cover exact wire roundtrips for every record,
literal and union, closed literal rejection, every required-key
rejection, nested policy/skills/tool union composition, and the actual
stubbed beta Responses HTTP route. No credentials, live API requests,
or native TLS behavior are used or verified.
