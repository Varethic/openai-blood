# Native typed Responses content, text format and status

The [source catalog](ResponseTypedContent.json) covers 50 additional public
module-qualified type references from the pinned upstream API index.
This includes stable/beta audio URL and file inputs, encoded and PCM format
variants, returned media and client/hosted video references, typed content
lists, prompt-cache breakpoints, text configuration and JSON Schema format,
response error/misalignment details, beta usage with token-detail records,
response/steer status and include/service-tier literals, conversation content
reexports, conversation deletion, and stable/beta input-token counts.

The native graph has 237 typed declarations: records, closed literal
enums, typed enum payloads, and transparent wire aliases. There are no
unresolved or recursive annotation fallbacks in this slice. Unrestricted
object/JSON Schema fields still intentionally use open JSON values.

## Typed audio request and response

~~~blood
let audio = std.json.decode<openai.ResponseTypedBetaResponseInputAudioContentParam>(
    r#"{"audio_url":"https://example.test/audio","type":"input_audio","format":{"sample_rate":16000,"type":"audio/pcm"},"prompt_cache_breakpoint":null}"#
)?
if audio is .BetaResponseInputAudioURLParam(input) {
    assert input.promptCacheBreakpoint is .Null
    let format = input.format ?? fail openai.SdkError.InvalidResponse
    if format is .BetaRawAudioFormatParam(pcm) {
        assert pcm.sampleRate == 16000
    }
}
let wire = openai.EncodeTypedResponseValue(audio)?
~~~

Request fields that are both optional and nullable use
DataOptionalField<T> to retain Missing, Null and Value states. Required
nullable fields use DataRequiredNullable<T>. The strict parameter codec
rejects explicit null for optional fields that are not nullable.
Returned optional fields use Option<T> and may normalize absence to
null. Discriminators are checked for nested union payloads; two arms
with the same audio discriminator are distinguished by the required
audio_url or file_id fields. Ambiguous structural unions select the
first compatible pinned arm rather than reproducing Pydantic smart
union/coercion semantics. Existing raw paths retain unknown shapes.

DecodeTypedResponseValue<T> can read a nested returned field directly
from the actual Responses retrieval result. For instance use the
ResponseTypedBetaResponseTextConfig format union and
ResponseTypedBetaResponseUsage token details on the raw beta response
object. Transparent aliases expose a typed value while retaining the
original top-level JSON list/scalar structure on the wire. Existing
lightweight request and response models remain unchanged.

## Reproduction and verification

Generate into a fresh directory using the tested generator and previous
environment catalog; no upstream Python modules are executed.

~~~sh
python tools/GenerateTypedResponses.py --archive /path/to/pinned.tar.gz --roots tools/ResponseTypedContentRoots.json --previous docs/ResponseTypedEnvironment.json --output /path/to/new-directory --label Content
~~~

The 444 generated native fixture tests verify exact wire roundtrips,
required and nonnullable field checks, literal rejection, and tagged
variant selection. Three additional native tests check actual null
versus missing audio request fields, typed audio/video and nested
errors, and typed text schema/usage decoded through the stubbed beta
Responses retrieval API. No live service, credentials, TLS behavior,
or automatic schema reflection is used or claimed.
