# Architecture

openai-blood is a single Blood package named `openai`. All implemented
public SDK symbols share the `openai` namespace. The folders separate
responsibilities, not packages or network services.

## Components

| Location | Responsibility |
| --- | --- |
| [Core.blood](../src/Core/Core.blood) | SDK configuration, HTTPS base-URL and relative-path validation, authentication header, HTTP POST and SDK error mapping |
| [Request.blood](../src/Models/Request.blood) | Typed Responses input and JSON wire-field mapping |
| [Response.blood](../src/Models/Response.blood) | Typed response, output items, content and token-usage models |
| [Responses.blood](../src/Resources/Responses.blood) | Request validation and encoding, response decoding, output-text helper and the Responses operation |
| [ChatRequest.blood](../src/Models/ChatRequest.blood), [ChatResponse.blood](../src/Models/ChatResponse.blood), [ChatStored.blood](../src/Models/ChatStored.blood) | Text Chat input, choices/usage and stored-resource models |
| [ChatCompletions.blood](../src/Resources/ChatCompletions.blood), [ChatStoredCompletions.blood](../src/Resources/ChatStoredCompletions.blood) | Chat creation, retrieval, metadata updates, listing, deletion and stored message listing |
| [CoreTests.blood](../tests/CoreTests.blood) and [ResponsesTests.blood](../tests/ResponsesTests.blood) | Isolated core, codec and resource-flow verification |
| [package.blood](../package.blood), [workspace.blood](../workspace.blood), [package.lock](../package.lock) | Public package definition, development toolchain/capabilities and pinned dependency graph |

## Responses call flow

```text
Consumer
  -> openai.CreateResponse(config, request)
     -> EncodeResponseRequest: validate and encode typed input
     -> PostJson
        -> BuildRequest: validated HTTPS endpoint and headers
        -> http.Client.execute: injected transport
        <- HTTP status and response body
     <- DecodeResponse: decode and validate JSON response
  <- typed Response (GetOutputText is available to the consumer)
```

The resource supplies the relative `/responses` endpoint; the base
URL includes `/v1`. Error types distinguish invalid configuration,
invalid requests, invalid responses, transport failures and HTTP status
failures. Non-message output and refusal text are not treated as generated text.

## Trust boundaries

The SDK does not embed a model or implement OpenAI services. It builds a request
and uses the caller-provided Blood `http.Client` effect. Tests provide
`http.Client.Stub` so the same application flow can be exercised without
networking. The transport implementation is responsible for actual connections
and its security properties. Review [SECURITY.md](../SECURITY.md) before
considering live requests.

The JSON models cover the implemented subset of the Responses schema; unknown
fields are tolerated but not preserved. This is not a general-purpose schema
generator or transparent proxy. Configuration, transport, request encoding and
response decoding can be tested separately.

## Extending the SDK

Keep shared HTTP behavior in Core, API-specific operations in Resources, and
wire models in Models. Start from the official API contract, explicitly map
wire names, and add fixtures and a mock-backed resource test before adding a
public operation. Continue to use the same injected transport instead of
embedding network calls into individual resources.

For supported compiler and dependency changes, follow
[Compatibility.md](Compatibility.md). For examples of the implemented resource
and consumer use, see [Responses.md](Responses.md) and [Consumer.md](Consumer.md).

## Files and Uploads

[Files.md](Files.md) describes the typed resource and binary-safe multipart encoder. The resource uses the shared injected transport, preserving byte bodies; polling is bounded and uses the clock service.

## Expanded AI interfaces

Response and Chat streaming use the injected client's opened body handle, reading bounded chunks and closing on terminal/error/cancel paths. Structured input and heterogeneous output use typed records and retained JSON values. See [Responses expansion](ResponsesExpanded.md), [Chat streaming](ChatStreaming.md), [Conversations](Conversations.md), [Embeddings](Embeddings.md) and [Moderations](Moderations.md).

## Data and job APIs

[Data resources](DataResources.md) use typed request and response records, shared transport, explicit filters and pages. [Vector workflows](VectorWorkflows.md) combine file upload, polling and bounded task concurrency. [Data pagination](DataPagination.md) gives lazy typed cursor states and guards repeated cursors.

### Advanced resources (v0.5.0)

Advanced resources and records are grouped under `src/Resources/Advanced` and `src/Models/Advanced`. `docs/AdvancedOperations.json` maps exact upstream operations to public bindings. Socket services are injectable and fail closed without a trusted adapter.

### Media expansion (v0.6.0)

Media DTOs and explicit tagged variants are under Models; Resources handles multipart, incremental event streams, file transfer and bounded pagination. Prepared media plans offer typed, buffered raw and owned response streams. The exact pinned operation inventory and checker validate method-name coverage without making runtime semantics claims.

### Advanced and Responses expansion (v0.7.0)

AdvancedCall captures prepared transport state, and explicit next-page functions preserve filters and cursors. Responses top-level shape/event DTOs are source-mapped; unknown nested content can stay dynamic. Socket services remain injectable; no native TLS/WebSocket production support is implied.

### Shared prepared behavior and clients (v0.8.0)

`PreparedRequest<T>` contains no credential; inject config at send time. Its raw/open modes, typed errors, explicit retries and bounded structured-concurrent helpers use the same validated Core request builder. Chat/data facades reuse prepared paths; Azure has a separate explicit auth and routing boundary. `std.sys.Env` is injected only when the caller opts into environment configuration.

### Source-mapped types, helpers and provider adapters (v0.9.0)

The Advanced schema catalog models canonical Python source shapes using Blood records and open union/literal wrappers. Explicit typed constructors and discriminant validators are tested independently; some nested shapes remain dynamic to preserve data. Agent file snapshots and event helpers bound selection, polling, body ownership and cancellation. Azure handshake planning is separate from connecting to a live service.

### v0.10.0 shared detailed behavior

AdvancedCall can convert to a credential-free PreparedRequest for generic
options and typed errors. OpenDetailed returns an owned successful response
without draining and bounds inspection of non-success bodies. Structured
Response parsing and untagged Embedding codecs accept explicit caller schemas
and preserve wire semantics. Retry/reconnect remain explicit and bounded.

### v0.11.0 request defaults and alias fidelity

Prepared options allow explicit suppression of safe inherited defaults without
mutating the caller configuration or removing required endpoint/credential
headers and explicit values. Named nested Responses codecs and source-mapped
Data aliases are validated through wire fixtures. The optional offline field
auditor compares the pinned Python source attributes' serialized aliases,
not merely same-named members.

### v0.12.0 response metadata and input lifecycles

Prepared requests may return typed values alongside redacted response metadata
and rate-limit fields. Logical nested query replacement/encoding and opt-in
custom headers retain the same authenticated HTTPS boundary. Separate generated
source-mapped environment/public/common models provide stricter wire codecs.
The media input and download facades bound byte/descriptor/reader operations,
respect body ownership and do not clobber destination files.

### v0.13.0 configured client and strict source-derived contracts

The additive `SdkClient` copies configuration and dispatches prepared operations
with compatible connect/read defaults, bounded retries, accurate SDK identity
headers and explicit region selection. Cross-origin credential carryover is
rejected unless a new credential is explicitly supplied. Existing direct APIs
remain compatible; unsafe mutation replay is not enabled automatically.

Strict Common and Responses native models complement convenient open records.
The opt-in advanced and data wire-contract registries validate the declared
pinned annotation graph before typed projection, retaining raw JSON and field
presence without hidden fetching or executing Python. Media typed/reader/upload
facades preserve owned body lifetimes and explicit acknowledged progress.

### v0.14.0 scoped authentication, observers and strict lifecycle helpers

`SdkProviderClient` retains an immutable endpoint and injects separate bearer or
admin credential authority for each attempted send. Explicit refresh and retry
honor replay safety. Observed configured sends report typed redacted retry and
completion events and check cooperative cancellation without replaying a handed
out body. The strict JSON Schema normalizer is shared by explicit native parse
and stream helpers. Managed Agent/Assistant readers retain linear lifecycle,
manual action correlation and ordered typed/raw snapshots. Exact data-native
models and audited wire catalogs complement the permissive original interfaces.
