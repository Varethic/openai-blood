# Responses

The first SDK resource is a non-streaming, text-input subset of the
[OpenAI Responses API](https://platform.openai.com/docs/api-reference/responses/create).
It exposes `openai.CreateResponse(config, request)` for the `POST /v1/responses`
operation. A caller supplies the Blood `http.Client` service; the SDK core owns
request authentication, transport errors, and endpoint configuration.

The following types are exported:

| Type | Purpose |
| --- | --- |
| `ResponseRequest` | Model, string input, optional instructions, maxOutputTokens, and store |
| `Response` | Response identifier, model, object type, optional status, output items and optional usage |
| `ResponseOutputItem` | Output item type, optional identifier/role and content where available |
| `ResponseContent` | Content type, optional text and optional refusal |
| `ResponseUsage` | Input, output and total token counts when provided |

`EncodeResponseRequest` and `DecodeResponse` expose the codec separately for
offline tests and applications that already handle transport. They fail with
`SdkError.InvalidRequest` or `SdkError.InvalidResponse`. Optional request fields
are omitted when not provided, leaving the API's defaults in effect.
`maxOutputTokens` maps to the API's `max_output_tokens` key.

## Offline example

```blood
let route = http.StubRoute.text(
    http.Method.Post,
    .Url { url: "https://example.test/v1/responses" },
    200,
    r#"{"id":"resp_mock","object":"response","model":"test-model","output":[{"type":"message","content":[{"type":"output_text","text":"Hello"}]}]}"#
)
let stub = http.ClientStubConfig.empty().with_route(move route)
let config = openai.SdkConfig { baseUrl: "https://example.test/v1", apiKey: "test-token" }
let request = openai.ResponseRequest { model: "test-model", input: "Say hello" }
let response = provide { http.Client.Stub(move stub) } {
    openai.CreateResponse(config, request)?
}
assert response.GetOutputText() == "Hello"
```

This example uses an injected stub, never a real API key or network request.
`GetOutputText()` concatenates the response's `output_text` parts within message
items, preserving order. It does not treat refusal text or non-message items
as generated text. An empty result can therefore be valid; inspect the response
status and output items as appropriate.

## Deliberate scope

This is an experimental SDK, not a full parity port of `openai-python`.
This first resource does not yet implement structured multi-item inputs,
tool-call argument parsing, images/audio, server-sent event streaming,
Realtime WebSockets, response retrieval/deletion, or the full Responses schema.
Unrecognized JSON object fields are ignored by the typed decoder to tolerate
additive server changes; they are not retained for round-trip serialization.
Network support is subject to Blood's pre-alpha HTTP and unaudited TLS stack.
Do not use it for production requests or real credentials until those risks
are resolved and live compatibility is verified.

[ResponsesTests.blood](../tests/ResponsesTests.blood) contains offline codec and mock-transport tests for the
first resource.

## Maintenance

The typed request lives in `src/Models/Request.blood`, response models in `src/Models/Response.blood`, and resource operations in `src/Resources/Responses.blood`. All share the `openai` namespace.

The resource depends only on the following Blood-native facilities:

- `str` (`trim`, `is_empty`, `push`, `contains`), `bool`, `u64`, `Vec<T>` and iteration.
- `Option<T>` (`.Some`, `.None`, `??`, `is_some`, `is_none`); `Result` from `try`.
- `@derive(std.Json)`, `@std.Json(rename: ...)`, `@std.Json(omit_empty)`,
  `std.json.encode`, `std.json.decode<T>`, and `std.json.Bad`.
- The effect `http.Client`; mock tests use `http.Method.Post`, `http.StubRoute.text`,
  the `.Url` route matcher, `http.ClientStubConfig.empty()`, `with_route`, and
  `provide { http.Client.Stub(...) }`.
- SDK core symbols `SdkConfig`, `SdkError`, and `PostJson`.
  Maintain the single base-URL convention: the configuration includes `/v1`
  and the Responses resource supplies the relative endpoint `/responses`.

The pinned upstream [Blood skill](https://raw.githubusercontent.com/anomalyco/blood/v0.0.21/skills/blood/SKILL.md)
is the syntax reference. Use the declared compiler version, inspect the
compiler diagnostics, and run the test/check/lint gates before adding further
API coverage. Do not add a second JSON or HTTP implementation.
