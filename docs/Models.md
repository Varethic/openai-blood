# Models

The Models resource implements the three HTTP operations exposed by the official OpenAI Python SDK: list, retrieve and delete a fine-tuned model. Tests are offline, not live provider calls.

| Operation | Blood API | HTTP |
| --- | --- | --- |
| List | ListModels(config) -> ModelList | GET /models |
| Retrieve | RetrieveModel(config, modelId) -> Model | GET /models/{model} |
| Delete | DeleteModel(config, modelId) -> ModelDeleted | DELETE /models/{model} |

All functions require the injected http.Client service and can fail with SdkError. The configured base URL includes the API version (/v1). Model IDs are encoded as a path segment; whitespace-only, control characters, ambiguous percent escapes and relative traversal are rejected before transport. A slash within a provider's model ID is percent-encoded rather than interpreted as another URL path component.

Model includes id, objectType, created (Unix seconds), ownedBy and optional shutdownDate, with explicit JSON key mapping. ModelList includes objectType and data. ModelDeleted includes id, objectType and deleted. Unknown wire fields are tolerated; malformed JSON or invalid object type is rejected. The list is a single returned collection, not an automatic network paginator.

DeleteModel represents a destructive upstream operation. Only use it deliberately with a fine-tuned model you are authorized to delete. The SDK does not call it automatically. All deletion tests use a controlled mock.

The following fixture exercises the actual resource entrypoint without using credentials or network:

```blood
test "ListModelsExample" {
    let route = http.StubRoute.text(http.Method.Get, .Url { url: "https://example.test/v1/models" }, 200, r#"{"object":"list","data":[{"id":"sample","object":"model","created":1,"owned_by":"tester"}]}"#)
    let stub = http.ClientStubConfig.empty().with_route(move route)
    let config = openai.SdkConfig { baseUrl: "https://example.test/v1", apiKey: "example-fixture" }
    provide { http.Client.Stub(move stub) } {
        let models = openai.ListModels(config)?
        assert models.data[0].id == "sample"
    }
}
```

Reference: [official Models resource](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/resources/models.py) and [Model schema](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/model.py). This independent SDK is not an official OpenAI distribution.
