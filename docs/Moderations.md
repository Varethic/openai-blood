# Moderations

`CreateModeration(config, request)` calls **POST /v1/moderations**. It supports text, a text batch, and a mixed list of typed text/image inputs. For an image, use an image URL or a data URL. The SDK sends the provided reference to the configured service; it does not download image references itself.

```blood
let result = openai.CreateModeration(config, openai.ModerationRequest {
    model: .Some("omni-moderation-latest"),
    input: .Multimodal { values: [
        .Text { value: "Example caption" },
        .ImageUrl { url: "https://example.test/image.png" },
    ] },
})?
for item in result.results {
    let flagged = item.flagged
    let score = item.categoryScores.violence
    // The application decides how to use these signals.
    let _ = flagged
    let _ = score
}
```

`ModerationResponse` contains the request ID, model and results. Each result includes a flag, typed indicators and scores for the thirteen pinned categories, and optional arrays of applicable input kinds (text/image). Illicit flags may be omitted or null in the response. Older compatible services may omit the entire applicable-input-types field. Unknown future categories are not exposed by this typed model.

The endpoint performs classification only. Applications should establish their own moderation thresholds and policies; the SDK does not infer that a particular outcome is safe or unsafe for a caller's specific use.

Four native offline tests cover single/batch/multimodal input wire encodings, request validation, all category fields, malformed responses and actual SDK-to-stub HTTP transport. No image retrieval, real API request, or API credentials were used.

Reference: [pinned request schema](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/moderation_create_params.py), [result schema](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/types/moderation.py).
