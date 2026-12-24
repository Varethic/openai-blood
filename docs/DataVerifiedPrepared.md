# Verified prepared data calls

Use a stock `DataOperation<T>` when the original typed route and basic query/body/header options are sufficient. `PrepareVerified()` adds the shared Core `RequestOptions` and structured-query interface without losing the pinned logical operation or weakening the opt-in request/response contract.

```blood
let catalog = openai.LoadPinnedDataContracts()?
let base = openai.PrepareExactListFineTuningJobs(openai.DataExactJobListParams {})?.PrepareVerified()
let call = base.WithStructuredQuery(std.json.decode<std.json.Value>(r#"{"metadata":{"team":"example"},"after":null}"#)?)?
let checked = call.WithOptions(openai.RequestOptions {
    omitDefaultQuery:["limit"],
    timeout:.Some(http.ClientTimeout {total_ms:30_000}),
})?
let records = checked.Send(config,catalog)?
```

The wrapper is a credential-free immutable-copy description. Core request options, including extra object fields, query/header overrides, omission of inherited defaults and explicitly permitted custom headers, structured query root replacement, and timeout/body-size controls, are applied before validation. Caller-specific options override initial verification transport settings. Structured query root replacement (including a null root used to omit a default) preserves typed job-list metadata semantics: typed null or an empty map omits all inherited metadata members; a populated map replaces them. An explicit raw query value `metadata=null` is a deliberate provider extension, not typed null. The adapter uses the same Core omission and root transforms as HTTP request construction, then checks the actual logical path, merged query and final JSON body against the pinned data contract. `Validate` performs this work without dispatching. Host, credential, and method/path overrides remain prohibited by the existing fixed-operation/Core rules.

The stricter verified adapter also checks **wire location**: these data-group GET/DELETE methods do not accept a body, and known write-request fields cannot be supplied in query parameters in place of JSON body members. The pinned nested data-group query is bracket-form metadata; a known query root in an unsupported nested format is rejected instead of treating it as a different logical property. Byte/text payload replacement is not a verified data JSON request, and an explicit incompatible Content-Type is rejected. A JSON request body with the ordinary implicit JSON media type is accepted. Unknown provider extension fields use the caller's `DataContractOptions` policy. This validation is explicit and does not change permissive `DataOperation` or `PreparedRequest` behavior.

## Response handling

- `Send` returns a `DataModelRecord<T>` containing a checked native value, the logical provider JSON, and safe response metadata.
- `SendRawVerified` returns the same checked record **alongside** the full original buffered HTTP response, including exact bytes and headers. There is no second send. The buffer and headers can contain private application data and are exposed only by this explicit raw call.
- `OpenRequestVerified` checks the outgoing request but does **not** assert full response-schema validation for an unread body. It uses the existing detailed open transport, closes failed HTTP bodies, and transfers a successful linear body handle to the caller, who must close it under the same provider.
- `SendWithRetry` validates the effective prepared call before using the explicit existing retry policy. Contract/typed-decode failures are not retried, and no mutating request is retried by default.
- `RunVerifiedDataCalls` dispatches bounded independent calls, joins already-running work, leaves input-order outcomes, and can stop queued dispatch on cancellation or a prior failure. It does not promise remote cancellation or rollback.

All calls preserve the original contract name and do not provide a path/method override that could borrow another operation's response schema. Normal Core validation and secure header override rules still apply. Service-dependent constraints, arbitrary JSON Schema, Python runtime coercion, live transport, and Python event-loop behavior are outside the guarantee. Native fixture tests use only offline HTTP stubs and simulated clock/task services.
