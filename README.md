# openai-blood

An experimental, independently implemented OpenAI API client written in
[Blood](https://github.com/anomalyco/blood) for Varethic. Inspired by the public
API surface of the [OpenAI Python SDK](https://github.com/openai/openai-python),
not a port of its source or an official OpenAI distribution.

## Current scope

- SDK core: configuration, endpoint construction, bearer-token request headers,
  HTTP operations, and typed transport/API errors.
- Responses: typed text-input request, typed output/usage decoding and a helper
  that extracts text in response order. See [Responses.md](docs/Responses.md).

- Models: list, retrieve and delete operations; see [Models.md](docs/Models.md).
- Chat Completions: text creation and incremental SSE streaming, retrieval, metadata update,
  listing, stored message listing and deletion. See [ChatCompletions.md](docs/ChatCompletions.md).

- Files, Uploads/Parts and content provenance checks: multipart and binary methods; see [Files.md](docs/Files.md).

- Expanded stable and beta Responses, [Conversations](docs/Conversations.md), [Responses SSE and structured requests](docs/ResponsesExpanded.md), [Chat streaming](docs/ChatStreaming.md), [Embeddings](docs/Embeddings.md) and [Moderations](docs/Moderations.md).

- [Batches, Fine-tuning, Evals and Vector Stores](docs/DataResources.md), [vector ingestion workflows](docs/VectorWorkflows.md) and [lazy data pagers](docs/DataPagination.md).

- [Advanced API resources](docs/Advanced.md): 318 REST bindings, webhook verification and injectable socket adapters; see the operation catalog and limitations.

- [Images](docs/Images.md), [Audio](docs/Audio.md), [Videos](docs/Videos.md), [media transfer](docs/MediaTransfer.md) and [media request options](docs/MediaRequests.md). All 429 pinned named REST operations have concrete bindings (427 distinct routes); [operation coverage](docs/OperationCoverage.json) is separate from behavioral parity.

- [Expanded typed Responses SSE events](docs/ResponseTypedEvents.md), [socket adapter](docs/ResponseSockets.md), and [source-mapped shape catalog](docs/ResponseShapeCatalog.md). Advanced prepared/raw/open and pagination workflows are described in [Advanced](docs/Advanced.md).

- [Configuration](docs/Configuration.md), [prepared requests and detailed errors](docs/PreparedRequests.md), [retry](docs/Retry.md), [concurrency](docs/ConcurrentRequests.md), [advanced Chat](docs/ChatAdvanced.md), [Chat stream events](docs/ChatStreamEvents.md), [common preparations](docs/CommonPrepared.md), [data variants](docs/DataVariants.md) and [Azure REST](docs/Azure.md).

These resources are implemented for development with isolated mock validation.
The SDK does not claim full parity with the Python SDK or production readiness.

## Project layout

- `src/Core/`: configuration, transport, and SDK errors.
- `src/Models/`: request and response model definitions.
- `src/Resources/`: endpoint operations and codec helpers.
- `tests/`: offline unit and integration tests.
- `docs/`: resource guides and dependency license notices.

## Development

This repository uses Blood 0.0.20. Follow the upstream
[installation guide](https://github.com/anomalyco/blood#get-started) for a
supported machine and read the [Blood skill](https://raw.githubusercontent.com/anomalyco/blood/v0.0.20/skills/blood/SKILL.md).
Native Windows support is experimental; use a supported development environment
to run the toolchain if necessary.

From this repository's root:

```sh
blood pkg lock
blood test
blood check
blood lint
```

Tests use in-memory HTTP stubs and known fixtures. No production API connection
or real credentials are needed. Follow the offline example in
[Responses.md](docs/Responses.md) to try the API without networking.

The SDK's root `package.blood` declares the `openai` package.
`workspace.blood` pins the development compiler and supplies transitive
capability grants. The package can also be consumed in someone's own Blood
workspace; see [Consumer.md](docs/Consumer.md) for a verified local dependency
example.

Verification: Blood 0.0.20 on Linux with Clang 19 has passed 1356/1356 isolated
SDK tests, `blood check` and two independent consumer tests.
`blood lint` exited zero with no SDK warnings (upstream dependency advisories
only). A one-off Responses smoke used an external certificate-validating HTTPS
test adapter; this is not a shipped transport and does not verify native Blood
TLS or other live API operations. Native Windows execution remains unverified.
See [Compatibility.md](docs/Compatibility.md) for dependency notes.

## Security and limitations

Blood is pre-alpha; its TLS and cryptography libraries are unaudited, and
upstream explicitly warns against production use. Treat this SDK as a local
development prototype. Do not use a real API key until the transport security
and live compatibility have been independently verified.

Keep credentials outside source control and never put keys into tests, logs,
commit messages, or shared memory. If a production-safe transport is eventually
provided, direct requests send their selected input to the configured API;
review what you send and its data-retention settings. Set `store` explicitly
when needed. This SDK does not imply that API usage is free.

## Planned phases

1. Verify the core and non-streaming Responses using isolated tests and the
   pinned compiler; refine errors and validation.
2. Expand typed Responses operations and support streaming only after the
   underlying transport behavior can be tested reliably.
3. Add API resources incrementally (for example, models, embeddings, files, and
   other OpenAI endpoints), then pagination, retries, and advanced tool support
   where supported by Blood.
4. Consider Realtime and production use only after the language, transport and
   security constraints have been addressed.

Do not assume features are implemented until corresponding code and tests exist.

## Project documentation

- [Architecture](docs/Architecture.md) - SDK components and request flow.
- [Parity matrix](docs/Parity.md) - pinned upstream API, public types and open compatibility work.
- [Contributing](CONTRIBUTING.md) - development workflow and test expectations.
- [Security policy](SECURITY.md) - credential handling and private reporting.
- [Changelog](CHANGELOG.md) - unreleased changes and verified baseline.

## License and attribution

Licensed under the [Apache License, Version 2.0](LICENSE), matching the
[official OpenAI Python SDK's license](https://github.com/openai/openai-python/blob/main/LICENSE).
Credit and thanks to OpenAI and the [openai-python contributors](https://github.com/openai/openai-python)
for their API reference implementation. This project is independently written in
Blood; it is neither the official SDK nor endorsed by OpenAI. OpenAI's names
and marks are used to identify the API, not to claim affiliation.

See [NOTICE](NOTICE). Blood v0.0.20 and its dependencies retain their own terms:
the [Blood MIT license](docs/Licenses/Blood/LICENSE),
[third-party notices](docs/Licenses/Blood/THIRD-PARTY-NOTICES.md), and
[Unicode license](docs/Licenses/Blood/UNICODE-LICENSE.txt) are preserved from
the upstream release. They are not relicensed by this SDK.
