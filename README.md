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

- [Advanced source-mapped models and helpers](docs/Advanced.md), [common AI type crosswalk](docs/CommonAITypeCoverage.md), [Responses collection](docs/ResponseCollection.md), [prepared Responses](docs/ResponsePreparedOperations.md), [Azure Realtime](docs/AzureRealtime.md) and [Azure media](docs/AzureMedia.md).

- [Structured Responses](docs/ResponseStructuredOutput.md), [detailed opened responses](docs/OpenDetailed.md), [advanced lifecycle](docs/AdvancedLifecycle.md), [data item iterators](docs/DataItems.md), [data wire records](docs/DataModelRecords.md), [job schemas](docs/JobSchemas.md), [Azure behavior](docs/AzureBehavior.md) and [type coverage audit](docs/TypeCoverage.md).
- [Inherited default omission](docs/InheritedDefaults.md), [nested Response shapes](docs/ResponseNestedAdditionalShapes.md), [data wire-shape audit](docs/DataShapeAudit.md), and the expanded [Blood runtime drift baseline](tools/Advanced/RuntimeBaseline.json).
These resources are implemented for development with isolated mock validation.
The SDK does not claim full parity with the Python SDK or production readiness.

## Project layout

- `src/Core/`: configuration, transport, and SDK errors.
- `src/Models/`: request and response model definitions.
- `src/Resources/`: endpoint operations and codec helpers.
- `tests/`: offline unit and integration tests.
- `docs/`: resource guides and dependency license notices.

## Development

This repository uses Blood 0.0.21. Follow the upstream
[installation guide](https://github.com/anomalyco/blood#get-started) for a
supported machine and read the [Blood skill](https://raw.githubusercontent.com/anomalyco/blood/v0.0.21/skills/blood/SKILL.md).
The official Windows x86-64 compiler has verified minimal VM and native smokes;
full native SDK execution on Windows remains unverified. See
[the portable Windows probe](docs/Blood021WindowsProbe.md).

From this repository's root:

```sh
blood pkg fetch --offline
blood check
blood lint
python tools/TestNativeShards.py --repo . --blood blood --report-dir ../openai-blood-native-gate --chunk 160
```

The offline fetch assumes the exact locked dependencies are available locally;
fetch the reviewed pinned packages first on a fresh machine. Choose a new report
directory for each exact-name native gate to avoid large unfiltered discovery.
Tests use in-memory HTTP stubs and known fixtures. No production API connection
or real credentials are needed. Follow the offline example in
[Responses.md](docs/Responses.md) to try the API without networking.

The SDK's root `package.blood` declares the `openai` package.
`workspace.blood` pins the development compiler and supplies transitive
capability grants. The package can also be consumed in someone's own Blood
workspace; see [Consumer.md](docs/Consumer.md) for a verified local dependency
example.

Verification (v0.32.0): Blood 0.0.21 on Linux x86-64 with Clang 19.1.7 passed
9,357/9,357 native offline SDK tests (all fresh, exact-name discovery/execution
shards) and 131/131 independent external consumer tests. Check and lint exited 0; lint reports 192 advice
items, no warnings/errors. Type-specific fixtures and committed-source coverage
are not live service compatibility tests. A one-off Responses smoke used an
external certificate-validating HTTPS test adapter; this is not a shipped
transport and does not verify native Blood TLS or other live API operations.
Windows x86-64: portable compiler VM/native probes 1/1 each, isolated SDK source check and 2/2 native external codec/HTTP-stub consumer tests passed. Three additional independent public Common pull-reader, cursor and typed-tool tests passed natively on a reviewed v0.15.1-source Common overlay. Three additional exact isolated Response compatibility tests passed natively on the reviewed Windows portable toolchain. New isolated reviewed Windows subsets: Data61, Media87+7, Responses10 and Advanced9 native cases passed. Additional exact isolated Windows v0.19 subsets: Core17+45, Common67, Advanced36+39+19 and Media5+6. The complete Windows native SDK regression suite remains unverified.
See [Compatibility.md](docs/Compatibility.md) and the [0.0.21 migration audit](docs/Blood021Upgrade.md).

New [Agent budget observation](docs/AgentBudgetObservation.md), [checked Agent wire replay](docs/AgentDefaultEnvironmentFixture.md), [explicit safe diagnostics](docs/SdkSafeTrace.md) and [bounded foreground Decisions](docs/DecisionForegroundRunner.md) are verified offline with actual native direct/task and public consumer fixtures.
New [parsed Agent output](docs/AgentParsedOutput.md), [partial observation](docs/AgentPartialObservation.md), [source-exact schema oracle](docs/AgentOutputSchemaParity.md), [explicit invocation receipts](docs/AgentExplicitToolInvocation.md), [same-origin WSS redirect](docs/SocketSameOriginRedirect.md), [Assistant observer](docs/AssistantOwnedObserver.md), [read timeout metadata](docs/ReadTimeoutHeaderFormat.md), [detailed workload failure](docs/WorkloadDetailedCalls.md) and [runner structural preflight](docs/RunnerServerPreflight.md) are verified with native direct/task fixtures.
New [checked Agent session update](docs/AgentSessionWire.md), [explicit registered function stream](docs/AgentRegisteredFunctionStream.md), [empty page policies](docs/AdvancedTokenPageBehavior.md), [cost query](docs/UsageCostsQuery.md), [file processing](docs/PinnedFileProcessing.md), [pure URI template](docs/PathTemplate.md), [request-owned provider socket](docs/ProviderSocket.md), and [delta cases](docs/PinnedStreamingDeltaSemantics.md) are covered by native and independent public offline fixtures.
New [rich Responses progress](docs/RichResponsesProgress.md), [typed routing wire](docs/TypedRequestRouting.md), [Conversation cursors](docs/PinnedConversationLazyCursor.md), [usage fields](docs/PinnedUsageWire.md), [Agent message text](docs/AgentMessageText.md), [error events](docs/PinnedAgentErrorEvents.md), [spend controls](docs/PinnedAgentSpendControl.md) and [Decisions checked wire](docs/DecisionWireReplay.md) have exact native offline tests.
New [Safety escaped path and credential isolation](docs/PinnedSafetyCases.md), [environment credentials and redacted display](docs/PinnedEnvironmentCredentials.md), [compaction IDs](docs/PinnedCompactionTriggerIDs.md), [environment events and history tools](docs/PinnedEnvironmentEvents.md), [Live sideband](docs/PinnedLiveSideband.md), [locked compression](docs/PinnedCompressedResponses.md), [native HTTP adapter](docs/PinnedNativeHttpAdapter.md), [Realtime encoded offer](docs/PinnedRealtimeOfferRetry.md), [legacy/events stream projection](docs/PinnedStreamProjection.md), [owned runner output](docs/PinnedRunnerOwnedOutputs.md), [synthetic PCM](docs/PinnedPcmCapture.md), and [small wire cases](docs/PinnedSmallWireCases.md) have exact native offline verification.
New [visible sparse/null Responses snapshots](docs/ResponseVisibleSnapshot.md), [explicit provider-completed read history](docs/ResponseRunnerHostedRead.md) and [compaction progress](docs/PinnedCompactionProgress.md) have exact native offline verification.

New [strict admin external protection](docs/AdminExternalProtection.md), [hosted timing receipts](docs/ResponseRunnerHostedTiming.md), [explicit platform metadata](docs/SdkPlatformMetadata.md) and [owned configured Chat streams](docs/ChatOwnedStream.md) are covered by direct/native-task and independent public mock gates.

New [provider selection](docs/SdkProviderSelection.md), [regional WebSocket routing](docs/SdkRegionalSocketRouting.md), [eligible static Bedrock sources](docs/BedrockStaticSources.md), [raw recovery receipts](docs/SocketRecoveryReceipt.md), [Translation sessions](docs/TranslationSocketSession.md), and [audio projections](docs/MediaAudioFormatCompatibility.md) are explicitly bounded offline-tested capability APIs.

New typed [response metadata and query options](docs/ClientMetadata.md),
[shared model types](docs/CommonSharedTypes.md), [Responses environment models](docs/ResponseTypedEnvironment.md),
[advanced public shapes](docs/AdvancedPublicShapes.md), [media input](docs/MediaInputs.md) and
[managed downloads](docs/MediaDownloads.md) extend these offline-tested interfaces.

The additive [SDK client](docs/SdkClient.md), [strict Common AI codecs](docs/CommonTypedAI.md),
[typed Responses content](docs/ResponseTypedContent.md) and [tools](docs/ResponseTypedTools.md),
[advanced wire validation](docs/AdvancedWireValidation.md), [data contracts](docs/DataContracts.md),
[upload progress](docs/MediaUploadProgress.md) and [media shape audit](docs/MediaShapeAudit.md)
provide additional typed/lossless and bounded workflow options without replacing the convenient APIs.

The [explicit credential provider](docs/SdkProvider.md) and [retry observation](docs/RetryObservation.md)
provide rotation, scoped admin keys, and cancellation/callback options. [Strict schema](docs/ResponseStrictSchema.md),
[structured Chat parsing](docs/ChatStructuredParsing.md), [managed Agents](docs/AdvancedManagedAgents.md),
[Assistants streams](docs/AdvancedAssistantStreams.md), [exact data models](docs/DataExactModels.md),
and [Azure client options](docs/AzureOptions.md) extend the stable typed/prepared surface.

New [native Responses context graph](docs/ResponseTypedContext.md) and
[event graph](docs/ResponseTypedEventGraph.md), [explicit schema composition](docs/OpenAIJsonSchema.md),
[Common wire metadata audit](docs/CommonShapeAudit.md), [exact data workflows](docs/DataVerifiedWorkflows.md),
[checked media requests](docs/MediaRequestValidation.md), and
[protected pagination](docs/PageCursor.md), [shared rate limit budget](docs/RateLimitBudget.md)
and [configured structured tasks](docs/ClientTasks.md) extend offline-tested behavior.
- [Vertex and Bedrock provider clients](docs/CloudProviders.md), [SigV4 signing](docs/BedrockSigning.md), and [explicit workload identity](docs/WorkloadIdentity.md): origin-bound caller-provided credentials, signed or bearer requests, and bounded token exchange/cache via trusted transports.
- [Advanced operation wire contracts](docs/AdvancedOperationValidation.md), [typed Agent schema](docs/AdvancedAgentSchemaTypes.md), [byte webhook payloads](docs/WebhookBytePayloads.md), [managed Responses lifecycle](docs/ResponseManagedLifecycle.md), and [typed Responses schemas and registered tools](docs/ResponseSchemaTraits.md).
- [Typed Chat pull streams](docs/ChatPullStreams.md), [tool bindings](docs/ChatTypedToolBindings.md), [lazy Common item cursors](docs/CommonTypedItems.md), and [native Common codec audit](docs/CommonNativeShapeAudit.md).
- [Checked media response contracts](docs/MediaResponseValidation.md), [bounded media SSE](docs/MediaPinnedEvents.md), [media item pagination](docs/MediaItemPagination.md), [adapted Azure Realtime](docs/AzureAdaptedRealtime.md), and [exact data upload](docs/DataExactUploads.md) / [verified prepared transport](docs/DataVerifiedPrepared.md).

- [Pinned Core behavior](docs/PinnedCoreBehavior.md), [loose Responses projection](docs/ResponseCompatibility.md), [managed media polling](docs/MediaManagedPolling.md), [verified Data contracts](docs/DataContracts.md), [webhook behavior](docs/WebhookBehavior.md), and the explicit [embedding billing pause coordinator](docs/EmbeddingBilling.md) extend source-tested behavior without enabling live actions.
- [Synthetic local native HTTPS/WSS test](docs/LocalTransportVerification.md): six fresh native cases covering trusted local HTTPS/WSS, wrong-host/untrusted-root failure, frame/close, rejected upgrades and redirect refusal. No live provider or audited production cryptographic claim.
- [Foreground Responses WebSocket lanes](docs/ResponseWsSession.md), [split-phase socket send reservations](docs/SocketSendReservation.md), [explicit workload subject sources](docs/WorkloadSubjectSources.md), [native JSON dump fixtures](docs/NativeJsonDumpsParity.md) and [independent public consumer gate](docs/Consumer.md): explicitly bounded native alternatives.
- [Behavioral parity evidence](docs/BehaviorParity.md) and [scope partition](docs/BehaviorScopes.md): 6,204/6,422 reviewed; 4,350/6,395 complete equivalent or alternate (68.021892%). SDK-facing: **4,350/6,051 (71.888944%)**, 1,008 partial, 557 missing, 136 reviewed unverified, zero not reviewed; all 6,078 SDK-facing definitions reviewed incl 27 justified N/A, +20 whole definitions, unchanged denominator. All 3,793 generated definitions alternate, zero partial. See [durable 1:1 goal checklist](docs/ParityGoal.md). Conservative whole-definition floor, not estimated SDK functionality.
- [Typed native Responses requests](docs/ResponseTypedRequestOperations.md), [explicit pure-function Responses runner](docs/ResponseFunctionRunner.md), [Live transcript grouping](docs/LiveTranscript.md), [Azure configuration inspection](docs/AzureInspection.md), [retry summaries](docs/RetrySummaries.md), [raw Chat snapshots](docs/ChatRawSnapshot.md) and [loose embedding wire](docs/LooseEmbeddingWire.md) describe the reviewed v0.19 behavior.
- [Data exact generated behavior](docs/DataBehaviorVerification.md), [Media exact arguments](docs/MediaGeneratedBehavior.md), [bounded upload](docs/MediaClientUpload.md), [attachment extraction](docs/MediaAttachments.md), [native Response operations](docs/ResponseNativeOperations.md), [Common pinned behavior](docs/CommonPinnedBehavior.md), [fileless multipart](docs/EncodedMultipart.md) and [explicit attachment compatibility](docs/AttachmentCompatibility.md) document reviewed v0.18 corrections and fixtures.

The complete source-qualified public index reconciliation has separate verified
direct and alternate ledgers in [TypeCoverage.md](docs/TypeCoverage.md).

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

## Compatibility status and remaining work

- Pinned operation declarations: **429/429** named REST methods (427 unique
  method/path pairs; two extra deprecated compatibility bindings).
- Pinned generated helper declarations: **30/30** names (29 unique bindings).
- Exact source inventories: [HTTP methods](docs/OperationCoverage.json) and
  [composite helpers](docs/HelperCoverage.json). Check a committed revision
  with `pwsh ./tools/CheckOperationCoverage.ps1 -Ref HEAD` and
  `pwsh ./tools/CheckHelperCoverage.ps1 -Ref HEAD` from the repository root.
- Model mapping: [advanced canonical models](docs/AdvancedModels.json),
  [Responses shapes](docs/ResponseShapeCatalog.md), and
  [common AI public type crosswalk](docs/CommonAITypeCoverage.md).
  Counts measure mapped names/definitions, not field-level equivalence. The updated [type audit](docs/TypeCoverage.md) identifies 1,216 distinct direct named mappings and 36 verified alternate representations across all 1,252 pinned references, with zero unreconciled names. This is complete index reconciliation, not 1:1 Python field or behavior parity. The exact direct mapping can be checked with `pwsh ./tools/CheckTypeBindings.ps1 -Ref HEAD`. The [alternate inventory](docs/AlternateTypeBindings.json) and offline `tools/CheckTypeCrosswalk.py` verify canonical pinned references and actual declaration/evidence.

Remaining: exhaustive nested shape and cross-field semantic parity; Python-specific
reflection/model coercion, async/context-manager behavior, and complete
stream lifecycle equivalence. Provider clients intentionally require explicit
trusted credential/transport effects; automatic cloud credential discovery,
native certificate provisioning and full legacy provider APIs are not
claimed. Audited native TLS/WebSocket and broader Windows and live-provider
testing remain unverified.
Use the pinned [parity checklist](docs/Parity.md) for per-operation detail.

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

See [NOTICE](NOTICE). Blood v0.0.21 and its dependencies retain their own terms:
the [Blood MIT license](docs/Licenses/Blood/LICENSE),
[third-party notices](docs/Licenses/Blood/THIRD-PARTY-NOTICES.md), and
[Unicode license](docs/Licenses/Blood/UNICODE-LICENSE.txt) are preserved from
the upstream release. They are not relicensed by this SDK.
