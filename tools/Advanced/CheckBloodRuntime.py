#!/usr/bin/env python3
"""Compare Blood/runtime API signatures used by mapped SDK subsystems; no network or credentials."""
import argparse
import json
from pathlib import Path
import subprocess

# Includes methods invoked via inferred Blood receiver types, not just literal tokens.
# Revisit these groups when adding/deleting dependencies. It is not an inventory of all Blood.
Groups = {
    "Shared Core requests, validation and detailed errors": (
        ["src/Core/Core.blood", "src/Core/Prepared.blood", "src/Core/OpenDetailed.blood", "tests/CoreTests.blood", "tests/PreparedRequestTests.blood", "tests/OpenDetailedTests.blood", "tests/InheritedDefaultsTests.blood"],
        "http.ClientRequest http.ClientRequest.new http.ClientRequest.with_bearer http.ClientRequest.with_header http.ClientRequest.with_text_body http.ClientRequest.with_json_body http.ClientRequest.with_bytes_body http.ClientRequest.with_timeout http.ClientRequest.with_max_response_bytes http.ClientBody http.ClientBodyChunk http.ClientResponse http.ClientResponse.is_ok http.ClientTimeout http.ClientError http.TimeoutPhase http.OpenedResponse http.OpenedResponse.into_parts http.ClientHeaders http.ClientHeaders.new http.ClientHeaders.get http.Client.execute http.Client.open http.Client.read_body http.Client.close_body_quiet std.text.ascii_lower_str std.bytes.validate_utf8 std.json.decode_bytes"),
    "Configuration and Azure auth/routing": (
        ["src/Core/Environment.blood", "src/Models/AzureTypes.blood", "src/Resources/AzureClient.blood", "src/Resources/AzureRouting.blood", "src/Resources/AzureRealtime.blood", "tests/ConfigTests.blood", "tests/AzureClientTests.blood"],
        "std.sys.Env std.sys.Env.var_strict std.sys.Env.var_non_empty http.ClientRequest.new http.ClientRequest.with_bearer http.ClientRequest.with_header http.WsDialConfig http.HostLookup std.text.ascii_lower_str"),
    "Safe retry, timeout and structured tasks": (
        ["src/Core/Retry.blood", "src/Core/ConcurrentRequests.blood", "src/Resources/AzureConcurrent.blood", "src/Resources/VectorStoreHelpers.blood", "tests/RetryRequestTests.blood", "tests/ConcurrentRequestTests.blood"],
        "http.is_idempotent_method http.ClientError http.ClientTimeout http.TimeoutPhase std.sys.Clock.now std.sys.Clock.wall std.sys.Clock.sleep std.tasks.Tasks std.tasks.for_n_bounded std.tasks.scope_cancelled std.tasks.CancelSource std.tasks.CancelSource.new std.tasks.CancelSource.close std.tasks.CancelToken std.rand.Rng std.rand.seeded std.num.min std.num.parse_u64 std.u64.saturating_add"),
    "Files, media multipart, transfer and Azure media": (
        ["src/Resources/MediaMultipart.blood", "src/Resources/MediaFiles.blood", "src/Resources/MediaTransfer.blood", "src/Resources/MediaDetailed.blood", "src/Resources/MediaVideos.blood", "src/Resources/AzureMedia.blood", "tests/MediaTransferTests.blood", "tests/MediaFilesTests.blood"],
        "std.bytes.of_str std.bytes.Bytes.new std.bytes.validate_utf8 std.text.from_utf8_slice http.ClientBody http.ClientRequest.with_bytes_body http.ClientRequest.with_header http.ClientResponse.text std.sys.Fs std.sys.Fs.open std.sys.Fs.read_exact_at std.sys.Fs.write_all std.sys.Fs.close_quiet std.sys.Fs.stat_fd std.sys.Fs.remove std.sys.IoError std.sys.Clock.now std.sys.Clock.sleep"),
    "Shared AI, data JSON codecs and public typed streams": (
        ["src/Models/EmbeddingJson.blood", "src/Models/DataModelRecord.blood", "src/Resources/ResponseStreaming.blood", "src/Resources/ResponseStructuredOutput.blood", "src/Resources/ChatStreaming.blood", "src/Resources/ChatStreamAccumulator.blood", "src/Resources/DataOperation.blood", "tests/EmbeddingJsonTests.blood", "tests/ResponseStreamingTests.blood", "tests/ChatStreamAccumulatorTests.blood"],
        "std.Json std.json.Token std.json.Bad std.json.Value std.json.Value.parse std.json.Value.get_view std.json.decode std.json.decode_bytes std.json.encode std.json.put_raw_or_null std.json.put_str std.json.raw_value_at std.enc.base64_decode_vec std.enc.base64_str http.SseEvent http.SseParser.new http.SseParser.step http.ClientBodyChunk http.Client.read_body http.Client.close_body_quiet"),
    "HTTP request and streaming lifecycle": (
        ["src/Resources/Advanced/PreparedCall.blood", "src/Resources/Advanced/PreparedBridge.blood"],
        "http.Client http.Client.execute http.Client.open http.Client.read_body http.Client.close_body_quiet http.OpenedResponse.into_parts http.OpenedResponse.close http.ClientHeaders.get http.ClientHeaders.append http.SseParser.new http.SseParser.step http.ClientResponse.text http.ClientResponse.json http.ClientRequest.with_timeout http.ClientRequest.with_max_response_bytes"),
    "Realtime, Live and Responses WebSockets": (
        ["src/Resources/Advanced/Sockets.blood", "src/Resources/Advanced/Socket", "src/Resources/Advanced/SocketLifecycle.blood"],
        "http.WsConn http.WsConn.connect http.WsConn.next_event http.WsConn.send_text http.WsConn.send_binary http.WsConn.close http.WsConn.abort http.WsClose.normal http.WsClosed http.WsEvent http.WsMessage std.sys.Random.bytes std.sys.Clock.sleep http.WsDialConfig http.HostLookup std.sys.TlsRoots std.sys.Net std.sys.Poll std.sys.Random"),
    "Request and response models, unions and JSON": (
        ["src/Models/Advanced/Schema", "src/Models/Advanced/Choices", "src/Models/Advanced/Variants", "src/Models/Advanced/Common.blood"],
        "std.json.Value std.json.Value.parse std.json.Value.get std.json.Value.get_view std.json.Value.encode std.json.decode std.json.encode std.Json std.NotFound std.json.Bad"),
    "Webhook verification and event dispatch": (
        ["src/Resources/Advanced/WebhookVerification.blood", "src/Resources/Advanced/TypedEvents.blood"],
        "std.crypto.HmacSha256.new std.crypto.HmacSha256.update std.crypto.HmacSha256.finish std.crypto.ct_eq std.enc.base64_decode_vec std.enc.base64_str std.mem.volatile_zero_slice std.num.parse_u64 std.sys.Clock.wall std.text.split_whitespace"),
    "Session event streaming and polling": (
        ["src/Resources/Advanced/AgentTurns.blood", "src/Resources/Advanced/RunPolling.blood", "src/Resources/Advanced/AgentResults.blood"],
        "http.SseParser.step http.Client.read_body http.Client.close_body_quiet http.OpenedResponse.close std.sys.Clock.sleep std.sys.Clock.wall std.json.Value.parse std.json.decode std.num.min std.Map.get std.Map.insert std.Map.entries std.Vec.sort_by"),
    "Pinned directory snapshots": (
        ["src/Resources/Advanced/AgentDirectory.blood", "tools/Advanced/VerifyDirectory.py"],
        "std.os.Libc std.os.DirFd std.os.DirFd.open_dir_nofollow std.os.DirFd.open_dir_at_nofollow std.os.DirFd.fstatat std.os.DirFd.open_at_bytes std.os.DirFd.close_quiet std.os.DirCursor.new std.os.DirCursor.next std.os.RawDirent std.os.AT_SYMLINK_NOFOLLOW std.os.O_RDONLY std.os.O_NONBLOCK std.os.O_CLOEXEC std.os.o_nofollow std.sys.stat_meta std.sys.stat_nlink std.sys.Fs.stat std.sys.Fs.stat_fd std.sys.Stat.file_id std.os.Fd.borrow std.Vec.read_from_borrowed_fd_upto std.os.close_quiet std.bytes.Bytes.new std.text.from_utf8_slice"),
}
# v0.12–v0.14 exact tested source slices. The std.Json trait signature covers
# from_json_at/absent; compiler show does not expose Value.from_json_at separately.
Groups.update({'Configured Core client, credentials and auth-scoped routing': (['src/Core/Core.blood',
                                                                  'src/Core/Retry.blood',
                                                                  'src/Core/SdkClient.blood',
                                                                  'src/Core/SdkProvider.blood',
                                                                  'src/Core/SdkVersion.blood',
                                                                  'tests/SdkClientTests.blood',
                                                                  'tests/SdkProviderTests.blood'],
                                                                 'std.Show http.parse_url http.Url '
                                                                 'http.is_valid_header '
                                                                 'http.ClientRequest.with_header '
                                                                 'http.ClientHeaders.get '
                                                                 'http.ClientHeaders.remove '
                                                                 'http.ClientHeaders.contains '
                                                                 'http.ClientHeaders.entries http.Client.open '
                                                                 'http.OpenedResponse.close_quiet '
                                                                 'std.sys.Env.var_strict std.sys.Clock.now '
                                                                 'std.rand.seeded'),
 'Observed/cancellable HTTP retries and bounded response reads': (['src/Core/Core.blood',
                                                                   'src/Core/Prepared.blood',
                                                                   'src/Core/RetryObservation.blood',
                                                                   'tests/HelperHeadersTests.blood',
                                                                   'tests/RetryObservationTests.blood',
                                                                   'tests/TransportCancelledTests.blood'],
                                                                  'std.Show http.Method '
                                                                  'http.CLIENT_READ_CHUNK_BYTES '
                                                                  'http.is_valid_header '
                                                                  'http.ClientRequest.with_added_header '
                                                                  'http.ClientHeaders.append '
                                                                  'http.ClientHeaders.entries '
                                                                  'http.ClientHeaders.remove '
                                                                  'http.Client.close_body '
                                                                  'http.Client.close_body_quiet '
                                                                  'http.OpenedResponse.close_quiet '
                                                                  'http.BodyHandle http.ClientError '
                                                                  'std.tasks.CancelToken '
                                                                  'std.tasks.CancelToken.is_cancelled '
                                                                  'std.tasks.scope_cancelled std.sys.Clock.now '
                                                                  'std.sys.Clock.sleep std.u64.saturating_add '
                                                                  'std.u64.saturating_sub'),
 'File/path readers, multipart upload progress and native body streaming': (['src/Resources/MediaDownload.blood',
                                                                             'src/Resources/MediaInput.blood',
                                                                             'src/Resources/MediaMultipart.blood',
                                                                             'src/Resources/MediaReaderUpload.blood',
                                                                             'src/Resources/MediaTextStream.blood',
                                                                             'src/Resources/MediaUploadSources.blood',
                                                                             'tests/MediaDownloadTests.blood',
                                                                             'tests/MediaInputTests.blood',
                                                                             'tests/MediaReaderUploadTests.blood'],
                                                                            'http.BodyHandle http.ClientBodyChunk '
                                                                            'http.ClientHeaders '
                                                                            'http.Client.read_body '
                                                                            'http.Client.close_body_quiet '
                                                                            'http.OpenedResponse.into_parts '
                                                                            'std.sys.Fs.open std.sys.Fs.stat_fd '
                                                                            'std.sys.Fs.read_exact_at '
                                                                            'std.sys.Fs.close_quiet '
                                                                            'std.sys.Fs.write_all '
                                                                            'std.sys.Fs.remove std.sys.OpenHow '
                                                                            'std.os.Fd std.path.file_name '
                                                                            'std.num.min std.u64.saturating_add '
                                                                            'std.sync.Shared std.sync.Mutex '
                                                                            'std.sync.Shared.new_mutex '
                                                                            'std.sync.Shared.with_mutex '
                                                                            'std.mem.take std.bytes.Bytes '
                                                                            'std.bytes.Bytes.new '
                                                                            'std.bytes.Bytes.push_byte '
                                                                            'std.bytes.Bytes.push_str '
                                                                            'std.bytes.Bytes.push_bytes '
                                                                            'std.bytes.Bytes.to_str '
                                                                            'std.bytes.Bytes.into_vec '
                                                                            'std.text.from_utf8_slice'),
 'Advanced Azure credentials, request options and Realtime route dispatch': (['src/Models/AzureTypes.blood',
                                                                              'src/Resources/AzureClient.blood',
                                                                              'src/Resources/AzureOptions.blood',
                                                                              'src/Resources/AzureProviderRetry.blood',
                                                                              'src/Resources/AzureRealtime.blood',
                                                                              'src/Resources/AzureRouting.blood',
                                                                              'tests/AzureOptionTests.blood',
                                                                              'tests/AzureProviderRetryTests.blood'],
                                                                             'http.ClientRequest.new '
                                                                             'http.ClientRequest.with_header '
                                                                             'http.ClientHeaders.entries '
                                                                             'http.ClientHeaders.get '
                                                                             'http.ClientHeaders.remove '
                                                                             'http.ClientHeaders.contains '
                                                                             'http.is_idempotent_method '
                                                                             'http.Client.open '
                                                                             'http.OpenedResponse.close_quiet '
                                                                             'http.WsConn.connect '
                                                                             'http.WsDialConfig '
                                                                             'std.sys.Env.var_strict '
                                                                             'std.rand.seeded std.sys.Clock.now '
                                                                             'std.sys.Clock.sleep '
                                                                             'std.sys.Clock.wall '
                                                                             'std.u64.saturating_add'),
 'Source-exact media, Common/AI and data JSON codecs': (['src/Models/CommonTypedAI1.blood',
                                                         'src/Models/CommonTypedAI10.blood',
                                                         'src/Models/CommonTypedAI11.blood',
                                                         'src/Models/CommonTypedAI12.blood',
                                                         'src/Models/CommonTypedAI2.blood',
                                                         'src/Models/CommonTypedAI3.blood',
                                                         'src/Models/CommonTypedAI4.blood',
                                                         'src/Models/CommonTypedAI5.blood',
                                                         'src/Models/CommonTypedAI6.blood',
                                                         'src/Models/CommonTypedAI7.blood',
                                                         'src/Models/CommonTypedAI8.blood',
                                                         'src/Models/CommonTypedAI9.blood',
                                                         'src/Models/DataContractCatalog.blood',
                                                         'src/Models/DataContracts.blood',
                                                         'src/Models/DataExact/Codec.blood',
                                                         'src/Models/DataExact/Shapes1.blood',
                                                         'src/Models/DataExact/Shapes10.blood',
                                                         'src/Models/DataExact/Shapes11.blood',
                                                         'src/Models/DataExact/Shapes12.blood',
                                                         'src/Models/DataExact/Shapes13.blood',
                                                         'src/Models/DataExact/Shapes14.blood',
                                                         'src/Models/DataExact/Shapes2.blood',
                                                         'src/Models/DataExact/Shapes3.blood',
                                                         'src/Models/DataExact/Shapes4.blood',
                                                         'src/Models/DataExact/Shapes5.blood',
                                                         'src/Models/DataExact/Shapes6.blood',
                                                         'src/Models/DataExact/Shapes7.blood',
                                                         'src/Models/DataExact/Shapes8.blood',
                                                         'src/Models/DataExact/Shapes9.blood',
                                                         'src/Models/MediaExactTypes.blood',
                                                         'src/Resources/CommonTypedOperations.blood',
                                                         'src/Resources/DataContractOperations.blood',
                                                         'src/Resources/DataExactOperations.blood',
                                                         'src/Resources/DataExactRequestCodec.blood',
                                                         'src/Resources/DataOperation.blood',
                                                         'src/Resources/JobValidatedOperations.blood',
                                                         'src/Resources/MediaExact.blood',
                                                         'src/Resources/PreparedDataOperations.blood',
                                                         'src/Resources/TypedDataOperations.blood',
                                                         'tests/CommonTypedAI10Tests.blood',
                                                         'tests/CommonTypedAI11Tests.blood',
                                                         'tests/CommonTypedAI12Tests.blood',
                                                         'tests/CommonTypedAI1Tests.blood',
                                                         'tests/CommonTypedAI2Tests.blood',
                                                         'tests/CommonTypedAI3Tests.blood',
                                                         'tests/CommonTypedAI4Tests.blood',
                                                         'tests/CommonTypedAI5Tests.blood',
                                                         'tests/CommonTypedAI6Tests.blood',
                                                         'tests/CommonTypedAI7Tests.blood',
                                                         'tests/CommonTypedAI8Tests.blood',
                                                         'tests/CommonTypedAI9Tests.blood',
                                                         'tests/CommonTypedOperationsTests.blood',
                                                         'tests/DataContractRouteTests.blood',
                                                         'tests/DataContractShapeTests.blood',
                                                         'tests/DataContractTests.blood',
                                                         'tests/DataExactFixtureSupport.blood',
                                                         'tests/DataExactRouteSupport.blood',
                                                         'tests/DataExactRouteTests.blood',
                                                         'tests/DataExactShapes10Tests.blood',
                                                         'tests/DataExactShapes11Tests.blood',
                                                         'tests/DataExactShapes12Tests.blood',
                                                         'tests/DataExactShapes13Tests.blood',
                                                         'tests/DataExactShapes1Tests.blood',
                                                         'tests/DataExactShapes2Tests.blood',
                                                         'tests/DataExactShapes3Tests.blood',
                                                         'tests/DataExactShapes4Tests.blood',
                                                         'tests/DataExactShapes5Tests.blood',
                                                         'tests/DataExactShapes6Tests.blood',
                                                         'tests/DataExactShapes7Tests.blood',
                                                         'tests/DataExactShapes8Tests.blood',
                                                         'tests/DataExactShapes9Tests.blood',
                                                         'tests/MediaExactAudioTests.blood',
                                                         'tests/MediaExactFileTests.blood',
                                                         'tests/MediaExactHelpers.blood',
                                                         'tests/MediaExactImageTests.blood',
                                                         'tests/MediaExactOperationTests.blood',
                                                         'tests/MediaExactVideoTests.blood'],
                                                        'std.Json std.Eq std.Clone std.json.Value '
                                                        'std.json.Value.get_view std.json.Value.is_null '
                                                        'std.json.Value.as_bool std.json.Value.as_str '
                                                        'std.json.Value.encode '
                                                        'std.json.Bad std.json.decode std.json.encode '
                                                        'std.json.object std.json.ObjectBuilder.finish '
                                                        'std.json.ObjectBuilder.push std.json.put '
                                                        'std.json.put_str std.json.raw_value_at std.Map.new '
                                                        'std.Map.lookup std.Map.entries std.Map.insert '
                                                        'std.Set.new std.Set.contains_str std.Set.insert_str_view '
                                                        'std.text.ascii_lower_str http.ClientBody '
                                                        'http.ClientResponse http.Client.open '
                                                        'http.OpenedResponse.into_parts '
                                                        'http.Client.close_body_quiet http.SseParser.new '
                                                        'http.SseParser.step'),
 'Structured Chat parsing and partial structured streams': (['src/Models/ChatPartialJson.blood',
                                                             'src/Models/ChatStructuredParsing.blood',
                                                             'src/Models/ChatStructuredStream.blood',
                                                             'src/Resources/ChatStructuredParsing.blood',
                                                             'src/Resources/ChatStructuredStream.blood',
                                                             'tests/ChatPartialJsonTests.blood',
                                                             'tests/ChatStructuredParsingTests.blood',
                                                             'tests/ChatStructuredStreamTests.blood'],
                                                            'std.Json std.Eq std.Clone std.json.Bad '
                                                            'std.json.Value std.json.Value.get_view '
                                                            'std.json.put_str '
                                                            'std.json.raw_value_at std.json.encode '
                                                            'std.json.decode std.Map.lookup std.Map.contains '
                                                            'std.Map.insert std.Vec.push '
                                                            'http.OpenedResponse.into_parts http.SseParser.new '
                                                            'http.SseParser.step http.Client.read_body '
                                                            'http.Client.close_body_quiet'),
 'Strict response and function JSON schema normalization': (['src/Resources/ResponseStrictSchema.blood',
                                                             'tests/ResponseStrictSchemaTests.blood'],
                                                            'std.Json std.json.Value std.json.Value.get_view '
                                                            'std.json.Value.encode std.json.decode '
                                                            'std.json.encode std.json.object '
                                                            'std.json.ObjectBuilder.finish '
                                                            'std.json.ObjectBuilder.push std.Map.lookup '
                                                            'std.Map.entries std.Set.contains_str '
                                                            'std.Set.insert_str_view'),
 'Advanced source-shaped wire validation and functional TypedDict codec': (['src/Models/Advanced/AgentVaults.blood',
                                                                            'src/Models/Advanced/PublicShapes.blood',
                                                                            'src/Models/Advanced/Schema/Beta14.blood',
                                                                            'src/Models/Advanced/Schema/Beta15.blood',
                                                                            'src/Models/Advanced/Schema/Beta16.blood',
                                                                            'src/Models/Advanced/Schema/Beta4.blood',
                                                                            'src/Models/Advanced/Schema/Beta6.blood',
                                                                            'src/Models/Advanced/Schema/Beta7.blood',
                                                                            'src/Models/Advanced/Schema/Beta8.blood',
                                                                            'src/Models/Advanced/Schema/BetaAgents3.blood',
                                                                            'src/Models/Advanced/Schema/Responses1.blood',
                                                                            'src/Models/Advanced/Schema/Responses11.blood',
                                                                            'src/Models/Advanced/Schema/Responses12.blood',
                                                                            'src/Models/Advanced/Schema/Responses2.blood',
                                                                            'src/Models/Advanced/Schema/Responses5.blood',
                                                                            'src/Models/Advanced/WireValidation.blood',
                                                                            'src/Resources/Advanced/WireValidationBridge.blood',
                                                                            'tests/Advanced/FunctionalTypedDictFixture.blood',
                                                                            'tests/Advanced/PublicShapesTests.blood',
                                                                            'tests/Advanced/VaultMetadataDefaultTests.blood',
                                                                            'tests/Advanced/WireValidationFixture.blood',
                                                                            'tests/Advanced/WireValidationTests.blood'],
                                                                           'std.Json std.Eq std.json.Value '
                                                                           'std.json.Value.parse '
                                                                           'std.json.Value.get_view '
                                                                           'std.json.Value.encode std.json.decode '
                                                                           'std.json.encode std.text.push_u64 '
                                                                           'std.Map.lookup std.Map.entries '
                                                                           'std.Set.new std.Set.contains_str '
                                                                           'std.Set.insert_str_view std.num.min '
                                                                           'std.bytes.Bytes.new '
                                                                           'http.Client.read_body '
                                                                           'http.Client.close_body_quiet '
                                                                           'http.OpenedResponse.into_parts'),
 'Managed Agents/Assistants lifecycle, typed SSE and delta collection': (['src/Resources/Advanced/AgentManagedStream.blood',
                                                                          'src/Resources/Advanced/AssistantDelta.blood',
                                                                          'src/Resources/Advanced/AssistantManagedStream.blood',
                                                                          'src/Resources/Advanced/AssistantStreamCollector.blood',
                                                                          'src/Resources/Advanced/EventReader.blood',
                                                                          'tests/Advanced/AgentManagedStreamTests.blood',
                                                                          'tests/Advanced/AssistantDeltaTests.blood',
                                                                          'tests/Advanced/AssistantManagedStreamTests.blood',
                                                                          'tests/Advanced/EventReaderTests.blood'],
                                                                         'std.Eq std.Json std.bytes.of_str '
                                                                         'std.crypto.sha256 std.json.Value '
                                                                         'std.json.Value.parse '
                                                                         'std.json.Value.get_view std.json.decode '
                                                                         'std.json.encode std.Map.lookup '
                                                                         'std.Map.entries std.Map.contains '
                                                                         'std.Map.insert std.Set.items_view '
                                                                         'std.Set.contains std.f64.is_finite '
                                                                         'std.num.parse_f64 std.num.parse_i64 '
                                                                         'std.num.parse_u64 std.num.min '
                                                                         'std.text.ascii_lower_str '
                                                                         'http.BodyHandle http.Client.read_body '
                                                                         'http.Client.close_body_quiet '
                                                                         'http.OpenedResponse.into_parts '
                                                                         'http.SseParser http.SseParser.new '
                                                                         'http.SseParser.step')})

# v0.15 accepted exact source slices.
Groups.update({'Core pagination metadata, rate-budget accounting and structured client tasks': (['src/Core/ClientTasks.blood',
                                                                                   'src/Core/PageCursor.blood',
                                                                                   'src/Core/PageInfo.blood',
                                                                                   'src/Core/Prepared.blood',
                                                                                   'src/Core/RateLimitBudget.blood',
                                                                                   'src/Core/RetryObservation.blood',
                                                                                   'tests/ClientTasksTests.blood',
                                                                                   'tests/CustomHeaderOmissionTests.blood',
                                                                                   'tests/ObservedTaskTests.blood',
                                                                                   'tests/RateLimitBudgetTests.blood',
                                                                                   'tests/SdkPageTests.blood'],
                                                                                  'std.Malformed std.Portable '
                                                                                  'std.enc.hex_str '
                                                                                  'std.crypto.sha256 '
                                                                                  'std.bytes.Bytes.view_of '
                                                                                  'std.bytes.Bytes.push_byte '
                                                                                  'std.bytes.Bytes.to_str '
                                                                                  'std.json.Value.get_view '
                                                                                  'std.Map.keys_view '
                                                                                  'std.Map.lookup std.Map.insert '
                                                                                  'std.Set.contains_str '
                                                                                  'std.Set.insert_str_view '
                                                                                  'std.num.max std.num.min '
                                                                                  'std.sys.Clock '
                                                                                  'std.sys.Clock.now '
                                                                                  'std.u64.saturating_add '
                                                                                  'std.u64.saturating_sub '
                                                                                  'std.tasks.Tasks '
                                                                                  'std.tasks.for_n_bounded '
                                                                                  'std.tasks.CancelSource.new '
                                                                                  'std.tasks.CancelSource.close '
                                                                                  'http.parse_url '
                                                                                  'http.ClientResponse '
                                                                                  'http.ClientHeaders.get '
                                                                                  'http.Client.read_body '
                                                                                  'http.Client.close_body_quiet'),
 'Responses and Conversations source-exact context and event models': (['src/Models/ResponseTypedContext1.blood',
                                                                        'src/Models/ResponseTypedContext10.blood',
                                                                        'src/Models/ResponseTypedContext11.blood',
                                                                        'src/Models/ResponseTypedContext12.blood',
                                                                        'src/Models/ResponseTypedContext13.blood',
                                                                        'src/Models/ResponseTypedContext14.blood',
                                                                        'src/Models/ResponseTypedContext15.blood',
                                                                        'src/Models/ResponseTypedContext16.blood',
                                                                        'src/Models/ResponseTypedContext17.blood',
                                                                        'src/Models/ResponseTypedContext18.blood',
                                                                        'src/Models/ResponseTypedContext19.blood',
                                                                        'src/Models/ResponseTypedContext2.blood',
                                                                        'src/Models/ResponseTypedContext20.blood',
                                                                        'src/Models/ResponseTypedContext21.blood',
                                                                        'src/Models/ResponseTypedContext22.blood',
                                                                        'src/Models/ResponseTypedContext23.blood',
                                                                        'src/Models/ResponseTypedContext24.blood',
                                                                        'src/Models/ResponseTypedContext25.blood',
                                                                        'src/Models/ResponseTypedContext26.blood',
                                                                        'src/Models/ResponseTypedContext27.blood',
                                                                        'src/Models/ResponseTypedContext28.blood',
                                                                        'src/Models/ResponseTypedContext29.blood',
                                                                        'src/Models/ResponseTypedContext3.blood',
                                                                        'src/Models/ResponseTypedContext30.blood',
                                                                        'src/Models/ResponseTypedContext31.blood',
                                                                        'src/Models/ResponseTypedContext32.blood',
                                                                        'src/Models/ResponseTypedContext33.blood',
                                                                        'src/Models/ResponseTypedContext34.blood',
                                                                        'src/Models/ResponseTypedContext35.blood',
                                                                        'src/Models/ResponseTypedContext4.blood',
                                                                        'src/Models/ResponseTypedContext5.blood',
                                                                        'src/Models/ResponseTypedContext6.blood',
                                                                        'src/Models/ResponseTypedContext7.blood',
                                                                        'src/Models/ResponseTypedContext8.blood',
                                                                        'src/Models/ResponseTypedContext9.blood',
                                                                        'src/Models/ResponseTypedEvents1.blood',
                                                                        'src/Models/ResponseTypedEvents10.blood',
                                                                        'src/Models/ResponseTypedEvents11.blood',
                                                                        'src/Models/ResponseTypedEvents12.blood',
                                                                        'src/Models/ResponseTypedEvents13.blood',
                                                                        'src/Models/ResponseTypedEvents14.blood',
                                                                        'src/Models/ResponseTypedEvents15.blood',
                                                                        'src/Models/ResponseTypedEvents16.blood',
                                                                        'src/Models/ResponseTypedEvents17.blood',
                                                                        'src/Models/ResponseTypedEvents2.blood',
                                                                        'src/Models/ResponseTypedEvents3.blood',
                                                                        'src/Models/ResponseTypedEvents4.blood',
                                                                        'src/Models/ResponseTypedEvents5.blood',
                                                                        'src/Models/ResponseTypedEvents6.blood',
                                                                        'src/Models/ResponseTypedEvents7.blood',
                                                                        'src/Models/ResponseTypedEvents8.blood',
                                                                        'src/Models/ResponseTypedEvents9.blood',
                                                                        'src/Resources/ResponseTypedContextMatching.blood',
                                                                        'tests/ResponseTypedContext10Tests.blood',
                                                                        'tests/ResponseTypedContext11Tests.blood',
                                                                        'tests/ResponseTypedContext12Tests.blood',
                                                                        'tests/ResponseTypedContext13Tests.blood',
                                                                        'tests/ResponseTypedContext14Tests.blood',
                                                                        'tests/ResponseTypedContext15Tests.blood',
                                                                        'tests/ResponseTypedContext16Tests.blood',
                                                                        'tests/ResponseTypedContext17Tests.blood',
                                                                        'tests/ResponseTypedContext18Tests.blood',
                                                                        'tests/ResponseTypedContext19Tests.blood',
                                                                        'tests/ResponseTypedContext1Tests.blood',
                                                                        'tests/ResponseTypedContext20Tests.blood',
                                                                        'tests/ResponseTypedContext21Tests.blood',
                                                                        'tests/ResponseTypedContext22Tests.blood',
                                                                        'tests/ResponseTypedContext23Tests.blood',
                                                                        'tests/ResponseTypedContext24Tests.blood',
                                                                        'tests/ResponseTypedContext25Tests.blood',
                                                                        'tests/ResponseTypedContext26Tests.blood',
                                                                        'tests/ResponseTypedContext27Tests.blood',
                                                                        'tests/ResponseTypedContext28Tests.blood',
                                                                        'tests/ResponseTypedContext29Tests.blood',
                                                                        'tests/ResponseTypedContext2Tests.blood',
                                                                        'tests/ResponseTypedContext30Tests.blood',
                                                                        'tests/ResponseTypedContext31Tests.blood',
                                                                        'tests/ResponseTypedContext32Tests.blood',
                                                                        'tests/ResponseTypedContext33Tests.blood',
                                                                        'tests/ResponseTypedContext3Tests.blood',
                                                                        'tests/ResponseTypedContext4Tests.blood',
                                                                        'tests/ResponseTypedContext5Tests.blood',
                                                                        'tests/ResponseTypedContext6Tests.blood',
                                                                        'tests/ResponseTypedContext7Tests.blood',
                                                                        'tests/ResponseTypedContext8Tests.blood',
                                                                        'tests/ResponseTypedContext9Tests.blood',
                                                                        'tests/ResponseTypedEvents10Tests.blood',
                                                                        'tests/ResponseTypedEvents11Tests.blood',
                                                                        'tests/ResponseTypedEvents12Tests.blood',
                                                                        'tests/ResponseTypedEvents13Tests.blood',
                                                                        'tests/ResponseTypedEvents14Tests.blood',
                                                                        'tests/ResponseTypedEvents15Tests.blood',
                                                                        'tests/ResponseTypedEvents16Tests.blood',
                                                                        'tests/ResponseTypedEvents17Tests.blood',
                                                                        'tests/ResponseTypedEvents1Tests.blood',
                                                                        'tests/ResponseTypedEvents2Tests.blood',
                                                                        'tests/ResponseTypedEvents3Tests.blood',
                                                                        'tests/ResponseTypedEvents4Tests.blood',
                                                                        'tests/ResponseTypedEvents5Tests.blood',
                                                                        'tests/ResponseTypedEvents6Tests.blood',
                                                                        'tests/ResponseTypedEvents7Tests.blood',
                                                                        'tests/ResponseTypedEvents8Tests.blood',
                                                                        'tests/ResponseTypedEvents9Tests.blood'],
                                                                       'std.Json std.Eq std.json.Bad '
                                                                       'std.json.Value std.json.Value.get_view '
                                                                       'std.json.Value.is_object '
                                                                       'std.json.Value.as_bool '
                                                                       'std.json.Value.as_str '
                                                                       'std.json.Value.encode std.json.decode '
                                                                       'std.json.encode std.json.put '
                                                                       'std.json.put_str std.json.object '
                                                                       'std.json.ObjectBuilder.finish '
                                                                       'std.Set.contains_str '
                                                                       'std.Set.insert_str_view '
                                                                       'std.Map.keys_view'),
 'Exact data pagination, bounded ingestion and polling workflows': (['src/Models/DataExactKnownFields.blood',
                                                                     'src/Models/DataExactSemanticInput.blood',
                                                                     'src/Resources/DataExactIngestion.blood',
                                                                     'src/Resources/DataExactPagerBindings.blood',
                                                                     'src/Resources/DataExactPagination.blood',
                                                                     'src/Resources/DataExactPolling.blood',
                                                                     'src/Resources/DataExactSinglePages.blood',
                                                                     'src/Resources/DataVerifiedTransport.blood',
                                                                     'src/Resources/VectorStoreHelpers.blood',
                                                                     'tests/DataExactIngestionTests.blood',
                                                                     'tests/DataExactKnownFieldsSupport.blood',
                                                                     'tests/DataExactKnownFieldsTests.blood',
                                                                     'tests/DataExactPagerBindingsTests.blood',
                                                                     'tests/DataExactPagerSupport.blood',
                                                                     'tests/DataExactPollingTests.blood',
                                                                     'tests/DataExactSinglePagesTests.blood',
                                                                     'tests/DataVerifiedTransportTests.blood',
                                                                     'tests/VectorStoreHelpersTests.blood'],
                                                                    'std.Portable std.Json std.json.Value '
                                                                    'std.json.decode std.json.encode '
                                                                    'std.tasks.Tasks std.tasks.for_n_bounded '
                                                                    'std.tasks.scope_cancelled '
                                                                    'std.tasks.CancelSource.new '
                                                                    'std.tasks.CancelSource.cancel '
                                                                    'std.tasks.CancelSource.close '
                                                                    'std.tasks.CancelToken.is_cancelled '
                                                                    'std.tasks.Cancelled std.sys.Clock '
                                                                    'std.sys.Clock.now std.sys.Clock.sleep '
                                                                    'std.time.Duration http.ClientTimeout '
                                                                    'http.ClientTimeout.default '
                                                                    'http.ClientResponse '
                                                                    'http.OpenedResponse.into_parts'),
 'Checked media request shape validation and detailed pull-stream lifecycle': (['src/Models/MediaRequestSchemas.blood',
                                                                                'src/Resources/MediaCheckedRequests.blood',
                                                                                'src/Resources/MediaDetailedStream.blood',
                                                                                'src/Resources/MediaPaging.blood',
                                                                                'src/Resources/MediaPrepared.blood',
                                                                                'src/Resources/MediaRequestValidation.blood',
                                                                                'tests/MediaCheckedRequestTests.blood',
                                                                                'tests/MediaDetailedStreamTests.blood',
                                                                                'tests/MediaPagingTests.blood',
                                                                                'tests/MediaPreparedTests.blood',
                                                                                'tests/MediaRequestSchemaTests.blood'],
                                                                               'std.Json std.json.Value '
                                                                               'std.json.Value.get_view '
                                                                               'std.json.Value.is_object '
                                                                               'std.json.Value.as_bool '
                                                                               'std.json.Value.as_str '
                                                                               'std.json.decode std.json.encode '
                                                                               'std.num.parse_i64 '
                                                                               'std.num.parse_f64 '
                                                                               'std.f64.is_finite std.Map.lookup '
                                                                               'std.Map.keys_view '
                                                                               'std.Set.insert_str_view '
                                                                               'std.tasks.CancelToken.is_cancelled '
                                                                               'http.ClientBody '
                                                                               'http.ClientResponse '
                                                                               'http.BodyHandle '
                                                                               'http.OpenedResponse.into_parts '
                                                                               'http.Client.read_body '
                                                                               'http.Client.close_body_quiet '
                                                                               'http.SseParser.new '
                                                                               'http.SseParser.step '
                                                                               'std.bytes.Bytes.new '
                                                                               'std.bytes.Bytes.push_bytes'),
 'Explicit static schema traits and lossless typed shared envelopes': (['src/Models/CommonTypedKnownFields.blood',
                                                                        'src/Models/OpenAIJsonEnvelope.blood',
                                                                        'src/Models/OpenAIJsonSchema.blood',
                                                                        'src/Resources/OpenAIJsonEnvelopeOperations.blood',
                                                                        'src/Resources/OpenAIStructuredSchema.blood',
                                                                        'tests/OpenAIJsonEnvelopeTests.blood',
                                                                        'tests/OpenAIJsonSchemaTests.blood'],
                                                                       'std.Json std.Portable std.json.Value '
                                                                       'std.json.Value.is_object '
                                                                       'std.json.Value.get_view '
                                                                       'std.json.Value.encode std.json.decode '
                                                                       'std.json.encode std.json.object '
                                                                       'std.json.ObjectBuilder.finish '
                                                                       'std.json.ObjectBuilder.push '
                                                                       'std.Map.keys_view std.Map.lookup '
                                                                       'std.Map.contains std.Map.insert'),
 'Explicit trusted adapter WebSocket lifecycle and strict Agent output schema': (['src/Resources/Advanced/AgentStrictOutput.blood',
                                                                                  'src/Resources/Advanced/SocketAdapter.blood',
                                                                                  'tests/Advanced/AgentStrictOutputTests.blood',
                                                                                  'tests/Advanced/SocketAdapterTests.blood'],
                                                                                 'std.Show '
                                                                                 'std.sync.next_unique_id '
                                                                                 'std.sync.Shared.new_mutex '
                                                                                 'std.sync.Shared.with_mutex '
                                                                                 'std.text.ascii_lower_str '
                                                                                 'std.text.from_utf8_slice '
                                                                                 'std.sys.Random.bytes '
                                                                                 'std.sys.Clock '
                                                                                 'std.sys.Clock.sleep '
                                                                                 'std.time.Duration '
                                                                                 'http.ws_parse_url http.parse_ip '
                                                                                 'http.is_private http.WsMessage '
                                                                                 'http.Url std.json.Value.parse '
                                                                                 'std.json.Value.encode '
                                                                                 'std.Map.lookup std.Vec.push'),
 'Explicit Agent typed function tools, checked presence and approval continuations': (['src/Resources/Advanced/AdvancedTypedPresence.blood',
                                                                                       'src/Resources/Advanced/AgentApprovals.blood',
                                                                                       'src/Resources/Advanced/AgentFunctionTools.blood',
                                                                                       'src/Resources/Advanced/AgentManagedStream.blood',
                                                                                       'tests/Advanced/AdvancedTypedPresenceTests.blood',
                                                                                       'tests/Advanced/AgentApprovalTests.blood',
                                                                                       'tests/Advanced/AgentFunctionToolTests.blood'],
                                                                                      'std.Json std.Eq '
                                                                                      'std.json.Value '
                                                                                      'std.json.Value.get_view '
                                                                                      'std.json.Value.parse '
                                                                                      'std.json.Value.encode '
                                                                                      'std.json.decode '
                                                                                      'std.json.encode '
                                                                                      'std.Set.contains_str '
                                                                                      'std.Set.insert_str_view '
                                                                                      'std.Map.lookup '
                                                                                      'std.Map.entries '
                                                                                      'std.crypto.sha256 '
                                                                                      'std.bytes.of_str '
                                                                                      'std.num.parse_f64 '
                                                                                      'std.f64.is_finite '
                                                                                      'http.Client '
                                                                                      'http.Client.open')})


# Explicit native upgrade regressions exercise stable operations whose bodies
# changed in Blood 0.0.21, plus the direct simulated-clock control.
Groups.update({"Blood 0.0.21 runtime upgrade regression fixtures": (
    ["tests/BloodRuntimeUpgradeTests.blood", "tests/RateLimitBudgetTests.blood"],
    "std.Map.new std.Map.insert std.Map.get std.NotFound "
    "std.bytes.Bytes.new std.bytes.Bytes.push_bytes std.bytes.Bytes.push_str "
    "std.bytes.Bytes.into_vec std.bytes.of_str std.Vec.push "
    "std.sync.Shared std.sync.Mutex std.sync.Shared.new_mutex "
    "std.sync.Shared.with_mutex std.sync.Shared.release_mutex "
    "std.tasks.CancelSource.new std.tasks.CancelSource.close "
    "std.tasks.CancelSource.token std.tasks.CancelSource.cancel "
    "std.tasks.CancelToken.is_cancelled std.tasks.for_n_bounded std.tasks.Tasks "
    "std.sim.ClockCtrl.advance")})

# v0.16 tested feature paths and compiler-resolved runtime call sites.
Groups.update({'Explicit Bedrock SigV4 signing and cloud provider routing': (['src/Core/BedrockSigning.blood',
                                                                'src/Core/CloudProviders.blood',
                                                                'tests/CloudProviderTests.blood'],
                                                               'http.Client.open http.ClientBody '
                                                               'http.ClientHeaders.entries '
                                                               'http.ClientHeaders.get http.ClientRequest '
                                                               'http.ClientRequest.with_header '
                                                               'http.ClientResponse http.Method '
                                                               'http.OpenedResponse.close_quiet '
                                                               'http.method_name http.parse_url std.Json '
                                                               'std.Set.insert_str_view std.Set.new std.Show '
                                                               'std.Vec.sort_by std.bytes.Bytes.new '
                                                               'std.bytes.Bytes.push_byte '
                                                               'std.bytes.Bytes.push_str '
                                                               'std.bytes.Bytes.to_str std.bytes.of_str '
                                                               'std.crypto.HmacSha256.finish '
                                                               'std.crypto.HmacSha256.new '
                                                               'std.crypto.HmacSha256.update std.crypto.sha256 '
                                                               'std.enc.hex_str std.mem.volatile_zero_slice '
                                                               'std.rand.seeded std.sys.Clock.now '
                                                               'std.sys.Clock.wall std.sys.Env '
                                                               'std.text.ascii_lower_str std.text.cmp '
                                                               'std.time.Date std.time.DateTime '
                                                               'std.time.TimeOfDay std.time.Timestamp '
                                                               'std.time.parse_rfc3339 std.time.utc'),
 'Explicit workload identity exchange and scoped single refresh cache': (['src/Core/WorkloadIdentity.blood',
                                                                          'tests/WorkloadIdentityTests.blood'],
                                                                         'http.Client http.Client.execute '
                                                                         'http.ClientRequest.post '
                                                                         'http.ClientRequest.with_header '
                                                                         'http.ClientRequest.with_json_body '
                                                                         'http.ClientRequest.with_max_response_bytes '
                                                                         'http.ClientRequest.with_timeout '
                                                                         'http.ClientResponse '
                                                                         'http.ClientTimeout std.Json std.Show '
                                                                         'std.f64.is_finite '
                                                                         'std.json.ObjectBuilder.finish '
                                                                         'std.json.decode_bytes '
                                                                         'std.json.object std.num.min '
                                                                         'std.sync.Mutex std.sync.Shared '
                                                                         'std.sync.Shared.new_mutex '
                                                                         'std.sync.Shared.with_mutex '
                                                                         'std.sys.Clock.now '
                                                                         'std.sys.Clock.sleep '
                                                                         'std.tasks.PoolTasks std.tasks.Tasks '
                                                                         'std.time.Duration'),
 'Explicit guarded local-path snapshots, directory patterns and upload preflight': (['src/Resources/Advanced/AgentDirectory.blood',
                                                                                     'src/Resources/Advanced/AgentFiles.blood',
                                                                                     'src/Resources/Advanced/AgentLocalPaths.blood',
                                                                                     'tests/Advanced/AgentFilePreflightTests.blood',
                                                                                     'tests/Advanced/AgentGlobClassTests.blood',
                                                                                     'tools/Advanced/Fixtures/AgentDirectoryFixture.blood.in',
                                                                                     'tools/Advanced/Fixtures/AgentLocalPathStageFixture.blood.in'],
                                                                                    'http.Client '
                                                                                    'std.Set.contains '
                                                                                    'std.Set.insert '
                                                                                    'std.Set.new '
                                                                                    'std.bytes.Bytes.new '
                                                                                    'std.num.min '
                                                                                    'std.os.AT_SYMLINK_NOFOLLOW '
                                                                                    'std.os.DirFd '
                                                                                    'std.os.DirFd.close_quiet '
                                                                                    'std.os.DirFd.fstatat '
                                                                                    'std.os.DirFd.open_at_bytes '
                                                                                    'std.os.DirFd.open_dir_at_nofollow '
                                                                                    'std.os.DirFd.open_dir_nofollow '
                                                                                    'std.os.Libc '
                                                                                    'std.sys.Fs.stat_fd '
                                                                                    'std.sys.Fs.write '
                                                                                    'std.sys.Stat.file_id '
                                                                                    'std.sys.stat_meta '
                                                                                    'std.sys.stat_nlink '
                                                                                    'std.text.ascii_lower_str'),
 'Static typed Agent schema definitions and strict output normalization': (['src/Resources/Advanced/AgentFunctionTools.blood',
                                                                            'src/Resources/Advanced/AgentSchemaTypes.blood',
                                                                            'src/Resources/Advanced/AgentStrictOutput.blood',
                                                                            'tests/Advanced/AgentSchemaTypeTests.blood'],
                                                                           'std.Json std.json.Value '
                                                                           'std.json.Value.encode '
                                                                           'std.json.Value.get_view '
                                                                           'std.json.Value.parse '
                                                                           'std.json.decode std.json.encode'),
 'Byte-exact Webhook verification and verified typed event decode': (['src/Resources/Advanced/WebhookByteEvents.blood',
                                                                      'src/Resources/Advanced/WebhookVerification.blood',
                                                                      'tests/Advanced/WebhookBytesTests.blood'],
                                                                     'std.bytes.Bytes.into_vec '
                                                                     'std.bytes.Bytes.new '
                                                                     'std.bytes.Bytes.push_byte '
                                                                     'std.bytes.Bytes.push_str '
                                                                     'std.bytes.validate_utf8 '
                                                                     'std.crypto.HmacSha256.finish '
                                                                     'std.crypto.HmacSha256.new '
                                                                     'std.crypto.HmacSha256.update '
                                                                     'std.crypto.ct_eq '
                                                                     'std.enc.base64_decode_vec '
                                                                     'std.enc.base64_str std.json.Value '
                                                                     'std.json.decode_bytes '
                                                                     'std.mem.volatile_zero_slice '
                                                                     'std.num.parse_u64 std.sys.Clock.wall '
                                                                     'std.text.split_whitespace'),
 'Source-derived checked Advanced operation dispatch, route matching and raw body ownership': (['src/Resources/Advanced/OperationWireCatalog.blood',
                                                                                                'src/Resources/Advanced/WireValidationBridge.blood',
                                                                                                'tests/Advanced/OperationWireFixture.blood',
                                                                                                'tests/Advanced/OperationWireTests.blood'],
                                                                                               'http.Client '
                                                                                               'http.Client.close_body_quiet '
                                                                                               'http.Client.read_body '
                                                                                               'http.ClientHeaders.get '
                                                                                               'http.ClientResponse '
                                                                                               'http.Method '
                                                                                               'http.OpenedResponse '
                                                                                               'http.OpenedResponse.close_quiet '
                                                                                               'std.Json '
                                                                                               'std.Map.entries '
                                                                                               'std.Map.get '
                                                                                               'std.Map.len '
                                                                                               'std.Set.insert '
                                                                                               'std.Set.new '
                                                                                               'std.json.Value '
                                                                                               'std.json.Value.as_bool '
                                                                                               'std.json.Value.get_view '
                                                                                               'std.json.Value.parse '
                                                                                               'std.json.decode '
                                                                                               'std.text.ascii_lower_str'),
 'Media deep request/response wire validation, typed item cursors and Azure trusted socket reconnect': (['src/Models/MediaResponseSchemas.blood',
                                                                                                         'src/Resources/AzureAdaptedRealtime.blood',
                                                                                                         'src/Resources/AzureAdaptedReconnect.blood',
                                                                                                         'src/Resources/AzureMedia.blood',
                                                                                                         'src/Resources/MediaForm.blood',
                                                                                                         'src/Resources/MediaItemPagination.blood',
                                                                                                         'src/Resources/MediaRequestValidation.blood',
                                                                                                         'src/Resources/MediaResponseValidation.blood',
                                                                                                         'tests/AzureAdaptedRealtimeTests.blood',
                                                                                                         'tests/AzureMediaTests.blood',
                                                                                                         'tests/MediaItemPaginationTests.blood',
                                                                                                         'tests/MediaMultipartNullTests.blood',
                                                                                                         'tests/MediaResponseSchemaTests.blood',
                                                                                                         'tests/MediaRuntime021Tests.blood',
                                                                                                         'tests/MediaSchemaTreeTests.blood'],
                                                                                                        'http.Client '
                                                                                                        'http.Client.close_body_quiet '
                                                                                                        'http.Client.execute '
                                                                                                        'http.Client.open '
                                                                                                        'http.Client.read_body '
                                                                                                        'http.ClientHeaders.get '
                                                                                                        'http.ClientResponse '
                                                                                                        'http.OpenedResponse.close_quiet '
                                                                                                        'std.Eq '
                                                                                                        'std.Json '
                                                                                                        'std.Map.entries '
                                                                                                        'std.Set.insert '
                                                                                                        'std.Set.new '
                                                                                                        'std.Vec.pop '
                                                                                                        'std.Vec.push '
                                                                                                        'std.Vec.reverse '
                                                                                                        'std.bytes.Bytes.push_bytes '
                                                                                                        'std.bytes.Bytes.push_str '
                                                                                                        'std.json.Value '
                                                                                                        'std.json.Value.as_bool '
                                                                                                        'std.json.Value.as_str '
                                                                                                        'std.json.Value.encode '
                                                                                                        'std.json.Value.get_view '
                                                                                                        'std.json.Value.is_null '
                                                                                                        'std.json.Value.parse '
                                                                                                        'std.json.decode '
                                                                                                        'std.json.encode '
                                                                                                        'std.num.min '
                                                                                                        'std.sim.SimClock '
                                                                                                        'std.sim.SimClockStore '
                                                                                                        'std.sim.SimRandom '
                                                                                                        'std.sim.SimTapeStore '
                                                                                                        'std.sys.Clock.now '
                                                                                                        'std.sys.Clock.sleep '
                                                                                                        'std.sys.Fs.write '
                                                                                                        'std.sys.MemFs '
                                                                                                        'std.tasks.CancelToken.is_cancelled '
                                                                                                        'std.tasks.Tasks '
                                                                                                        'std.tasks.Tasks.Deterministic '
                                                                                                        'std.tasks.scope_cancelled'),
 'Exact data workflow request projection, paging polling uploads and validated prepared transport': (['src/Resources/DataContractOperations.blood',
                                                                                                      'src/Resources/DataExactOperations.blood',
                                                                                                      'src/Resources/DataExactPagination.blood',
                                                                                                      'src/Resources/DataExactPolling.blood',
                                                                                                      'src/Resources/DataExactRequestCodec.blood',
                                                                                                      'src/Resources/DataExactUploads.blood',
                                                                                                      'src/Resources/DataOperation.blood',
                                                                                                      'src/Resources/DataPreparedBridge.blood',
                                                                                                      'src/Resources/DataVerifiedPrepared.blood',
                                                                                                      'src/Resources/JobValidatedOperations.blood',
                                                                                                      'src/Resources/PreparedDataOperations.blood',
                                                                                                      'tests/DataExactDiscriminatorTests.blood',
                                                                                                      'tests/DataExactRouteSupport.blood',
                                                                                                      'tests/DataExactUploadTests.blood',
                                                                                                      'tests/DataMetadataQueryParityTests.blood',
                                                                                                      'tests/DataVerifiedPreparedTests.blood'],
                                                                                                     'http.Client '
                                                                                                     'http.Client.execute '
                                                                                                     'http.Client.open '
                                                                                                     'http.ClientRequest '
                                                                                                     'http.ClientResponse '
                                                                                                     'http.ClientResponse.is_ok '
                                                                                                     'http.ClientTimeout.default '
                                                                                                     'http.OpenedResponse '
                                                                                                     'std.Json '
                                                                                                     'std.Map.contains '
                                                                                                     'std.Map.entries '
                                                                                                     'std.Portable '
                                                                                                     'std.Vec.pop '
                                                                                                     'std.Vec.reverse '
                                                                                                     'std.json.ObjectBuilder.finish '
                                                                                                     'std.json.Value '
                                                                                                     'std.json.Value.encode '
                                                                                                     'std.json.Value.get_view '
                                                                                                     'std.json.Value.is_null '
                                                                                                     'std.json.Value.parse '
                                                                                                     'std.json.decode '
                                                                                                     'std.json.encode '
                                                                                                     'std.json.object '
                                                                                                     'std.sim.SimClock '
                                                                                                     'std.sim.SimClockStore '
                                                                                                     'std.sys.Clock.now '
                                                                                                     'std.sys.Clock.sleep '
                                                                                                     'std.tasks.CancelSource.cancel '
                                                                                                     'std.tasks.CancelSource.close '
                                                                                                     'std.tasks.CancelSource.new '
                                                                                                     'std.tasks.CancelToken.is_cancelled '
                                                                                                     'std.tasks.Tasks '
                                                                                                     'std.tasks.Tasks.Deterministic '
                                                                                                     'std.tasks.for_n_bounded '
                                                                                                     'std.tasks.scope_cancelled '
                                                                                                     'std.time.Duration'),
 'Managed Responses stream lifecycle, resumed snapshots, explicit tool bindings and schema traits': (['src/Resources/ResponseCollection.blood',
                                                                                                      'src/Resources/ResponseManagedStream.blood',
                                                                                                      'src/Resources/ResponseRegisteredTools.blood',
                                                                                                      'src/Resources/ResponseSchemaHelpers.blood',
                                                                                                      'src/Resources/ResponseSnapshot.blood',
                                                                                                      'tests/ResponseCursorParityTests.blood',
                                                                                                      'tests/ResponseManagedStreamTests.blood',
                                                                                                      'tests/ResponseRegisteredToolsTests.blood',
                                                                                                      'tests/ResponseSchemaHelpersTests.blood',
                                                                                                      'tests/ResponseSnapshotTests.blood'],
                                                                                                     'http.Client '
                                                                                                     'http.Client.close_body_quiet '
                                                                                                     'http.Client.read_body '
                                                                                                     'http.OpenedResponse.close_quiet '
                                                                                                     'http.SseEvent '
                                                                                                     'std.Eq '
                                                                                                     'std.Json '
                                                                                                     'std.Map.entries '
                                                                                                     'std.Map.get '
                                                                                                     'std.Map.insert '
                                                                                                     'std.Set.contains '
                                                                                                     'std.Set.new '
                                                                                                     'std.Vec.push '
                                                                                                     'std.json.Value '
                                                                                                     'std.json.Value.as_bool '
                                                                                                     'std.json.Value.as_str '
                                                                                                     'std.json.Value.encode '
                                                                                                     'std.json.Value.get_view '
                                                                                                     'std.json.Value.is_null '
                                                                                                     'std.json.Value.parse '
                                                                                                     'std.json.decode '
                                                                                                     'std.json.encode '
                                                                                                     'std.tasks.CancelSource.cancel '
                                                                                                     'std.tasks.CancelSource.close '
                                                                                                     'std.tasks.CancelSource.new '
                                                                                                     'std.tasks.CancelToken.is_cancelled '
                                                                                                     'std.tasks.Tasks '
                                                                                                     'std.tasks.Tasks.Deterministic '
                                                                                                     'std.tasks.for_n_bounded'),
 'Common typed pulling, buffered item order and explicit tool result matching': (['src/Models/EmbeddingJson.blood',
                                                                                  'src/Resources/ChatPullStream.blood',
                                                                                  'src/Resources/ChatStreamAccumulator.blood',
                                                                                  'src/Resources/ChatTypedToolBindings.blood',
                                                                                  'src/Resources/CommonTypedItems.blood',
                                                                                  'src/Resources/CommonTypedOperations.blood',
                                                                                  'tests/ChatPullStreamTests.blood',
                                                                                  'tests/ChatTypedToolBindingTests.blood',
                                                                                  'tests/CommonTypedItemsTests.blood',
                                                                                  'tests/CommonWireBehaviorTests.blood',
                                                                                  'tests/EmbeddingJsonTests.blood'],
                                                                                 'http.Client '
                                                                                 'http.Client.close_body_quiet '
                                                                                 'http.Client.read_body '
                                                                                 'std.Json std.Map.entries '
                                                                                 'std.Map.insert std.Map.len '
                                                                                 'std.Set.contains '
                                                                                 'std.Set.insert std.Set.new '
                                                                                 'std.Vec.pop std.Vec.reverse '
                                                                                 'std.json.Value '
                                                                                 'std.json.Value.parse '
                                                                                 'std.json.decode '
                                                                                 'std.json.encode'),
 'Bounded configurable media SSE parser and pinned typed event reader': (['src/Resources/MediaPinnedEvents.blood',
                                                                          'src/Resources/MediaSseParser.blood',
                                                                          'tests/MediaPinnedEventTests.blood',
                                                                          'tests/MediaSseParserTests.blood'],
                                                                         'http.Client '
                                                                         'http.Client.close_body_quiet '
                                                                         'http.Client.read_body '
                                                                         'http.OpenedResponse.into_parts '
                                                                         'http.SseEvent std.bytes.Bytes.clear '
                                                                         'std.bytes.Bytes.into_str '
                                                                         'std.bytes.Bytes.len '
                                                                         'std.bytes.Bytes.new '
                                                                         'std.bytes.Bytes.push_byte '
                                                                         'std.bytes.Bytes.push_bytes '
                                                                         'std.bytes.Bytes.view_of '
                                                                         'std.bytes.find_byte2 '
                                                                         'std.bytes.validate_utf8 '
                                                                         'std.json.Value std.json.Value.parse '
                                                                         'std.json.decode std.json.encode '
                                                                         'std.mem.replace std.num.parse_u64 '
                                                                         'std.tasks.Tasks '
                                                                         'std.text.from_utf8_slice')})

# v0.17 candidate groups: exact accepted source paths only; compiler resolves all new symbols at integration.
Groups.update({'Pinned retry parsing, date/numeric compatibility, timeout/observed status': (['src/Core/PinnedRetryHints.blood',
                                                                                'src/Core/Retry.blood',
                                                                                'src/Core/RetryObservation.blood',
                                                                                'tests/PinnedRetryHintTests.blood',
                                                                                'tests/CorePinnedClientTests.blood'],
                                                                               'http.parse_date_at '
                                                                               'http.ClientTimeout '
                                                                               'http.TimeoutPhase '
                                                                               'http.ClientHeaders.get '
                                                                               'std.f64.ceil '
                                                                               'std.f64.is_finite '
                                                                               'std.i64.saturating_sub '
                                                                               'std.num.parse_f64 '
                                                                               'std.num.min '
                                                                               'std.sys.Clock.wall '
                                                                               'std.sys.Clock.now '
                                                                               'std.sys.Clock.sleep '
                                                                               'std.text.ascii_lower_str '
                                                                               'std.text.decode_char '
                                                                               'std.text.is_ascii '
                                                                               'std.text.is_ascii_digit '
                                                                               'std.bytes.Bytes.new '
                                                                               'std.bytes.Bytes.push_byte '
                                                                               'std.bytes.Bytes.to_str'),
 'Pinned query serializer and scoped body/query/error handling': (['src/Core/StructuredQuery.blood',
                                                                   'src/Core/Prepared.blood',
                                                                   'tests/PinnedQueryTests.blood',
                                                                   'tests/CorePinnedClientTests.blood'],
                                                                  'std.json.Value std.json.Value.get_view '
                                                                  'std.json.encode std.json.object '
                                                                  'std.json.ObjectBuilder.push '
                                                                  'std.json.ObjectBuilder.finish '
                                                                  'std.bytes.Bytes.new '
                                                                  'std.bytes.Bytes.push_byte '
                                                                  'std.bytes.Bytes.to_str '
                                                                  'std.u64.saturating_add http.ClientRequest '
                                                                  'http.ClientHeaders http.ClientResponse '
                                                                  'std.json.decode_bytes'),
 'Workload trusted issuer retry, scoped credentials and token validation': (['src/Core/WorkloadIdentity.blood',
                                                                             'tests/WorkloadIssuerTests.blood',
                                                                             'src/Core/SdkProvider.blood'],
                                                                            'http.Client http.ClientResponse '
                                                                            'http.ClientResponse.is_ok '
                                                                            'http.ClientHeaders.get '
                                                                            'http.ClientRequest.post '
                                                                            'http.ClientRequest.with_header '
                                                                            'http.ClientRequest.with_timeout '
                                                                            'http.ClientRequest.with_max_response_bytes '
                                                                            'http.ClientRequest.with_json_body '
                                                                            'http.ClientTimeout std.Set.new '
                                                                            'std.Set.insert_str_view '
                                                                            'std.json.Value '
                                                                            'std.json.Value.get_view '
                                                                            'std.json.Value.as_str '
                                                                            'std.json.decode_bytes '
                                                                            'std.f64.is_finite '
                                                                            'std.rand.seeded '
                                                                            'std.sys.Clock.now '
                                                                            'std.sys.Clock.sleep '
                                                                            'std.u64.saturating_add '
                                                                            'std.sync.Shared.with_mutex '
                                                                            'std.sync.Shared.new_mutex '
                                                                            'std.num.min std.time.Duration '
                                                                            'http.OpenedResponse.close_quiet '
                                                                            'http.Client.open'),
 'Webhook explicit signature replay/byte integrity and redacted authenticated JSON': (['src/Resources/Advanced/WebhookVerifier.blood',
                                                                                       'src/Resources/Advanced/WebhookRedaction.blood',
                                                                                       'tests/Advanced/WebhookVerifierTests.blood',
                                                                                       'tests/Advanced/WebhookRedactionTests.blood'],
                                                                                      'std.Show std.Eq '
                                                                                      'http.ClientHeaders '
                                                                                      'http.ClientHeaders.new '
                                                                                      'http.ClientHeaders.get '
                                                                                      'http.ClientHeaders.contains '
                                                                                      'http.ClientHeaders.append '
                                                                                      'std.num.parse_i64 '
                                                                                      'std.enc.base64_decode_vec '
                                                                                      'std.crypto.HmacSha256.new '
                                                                                      'std.crypto.HmacSha256.update '
                                                                                      'std.crypto.HmacSha256.finish '
                                                                                      'std.crypto.ct_eq '
                                                                                      'std.enc.base64_str '
                                                                                      'std.mem.volatile_zero_slice '
                                                                                      'std.bytes.of_str '
                                                                                      'std.bytes.validate_utf8 '
                                                                                      'std.text.split_whitespace '
                                                                                      'std.sys.Clock.wall '
                                                                                      'std.json.Value '
                                                                                      'std.json.Value.parse '
                                                                                      'std.json.decode '
                                                                                      'std.json.decode_bytes '
                                                                                      'std.json.Value.encode '
                                                                                      'std.json.encode'),
 'Data vector batch singular discriminator compatibility and explicit create-poll': (['src/Resources/DataResponseCompatibility.blood',
                                                                                      'src/Resources/DataOperation.blood',
                                                                                      'src/Resources/DataVerifiedTransport.blood',
                                                                                      'src/Resources/DataContractOperations.blood',
                                                                                      'src/Resources/DataExactIngestion.blood',
                                                                                      'tests/DataVectorBatchCompatibilityTests.blood',
                                                                                      'tests/DataCreatePollOptionsTests.blood'],
                                                                                     'http.Client '
                                                                                     'http.ClientResponse '
                                                                                     'http.ClientResponse.is_ok '
                                                                                     'http.ClientResponse.json '
                                                                                     'std.Json '
                                                                                     'std.json.Value '
                                                                                     'std.json.decode '
                                                                                     'std.json.encode '
                                                                                     'std.json.object '
                                                                                     'std.json.ObjectBuilder.push '
                                                                                     'std.json.ObjectBuilder.finish '
                                                                                     'std.tasks.CancelToken '
                                                                                     'std.tasks.CancelToken.is_cancelled '
                                                                                     'std.tasks.CancelSource.new '
                                                                                     'std.tasks.CancelSource.close '
                                                                                     'std.tasks.Tasks '
                                                                                     'std.tasks.for_n_bounded '
                                                                                     'std.sys.Clock'),
 'Responses compatible null-output and message-content snapshot projection': (['src/Resources/ResponseCompatibility.blood',
                                                                               'tests/ResponseCompatibilityTests.blood'],
                                                                              'std.Json std.json.Value '
                                                                              'std.json.Value.get_view '
                                                                              'std.json.Value.as_str '
                                                                              'std.json.Value.is_object '
                                                                              'std.json.Value.is_null '
                                                                              'std.json.encode '
                                                                              'std.json.decode http.Client '
                                                                              'http.ClientResponse.text'),
 'Managed media polling, compatible SSE and voice sample body': (['src/Resources/MediaManagedPolling.blood',
                                                                  'src/Resources/MediaPinnedEvents.blood',
                                                                  'src/Resources/MediaVoiceSample.blood',
                                                                  'tests/MediaManagedPollingTests.blood',
                                                                  'tests/MediaCompatibleStreamTests.blood'],
                                                                 'http.Client http.ClientResponse '
                                                                 'http.Client.close_body_quiet '
                                                                 'http.Client.read_body http.ClientHeaders '
                                                                 'http.OpenedResponse '
                                                                 'http.OpenedResponse.into_parts '
                                                                 'http.SseEvent std.Json std.Clone std.Eq '
                                                                 'std.json.Value std.json.decode std.num.min '
                                                                 'std.sys.Clock std.sys.Clock.now '
                                                                 'std.sys.Clock.sleep std.tasks.CancelToken '
                                                                 'std.tasks.Tasks std.tasks.scope_cancelled '
                                                                 'std.u64.saturating_sub std.time.nanos '
                                                                 'std.text.ascii_lower_str'),
 'Explicit embedding billing scope and paused-probe state, no implicit spending': (['src/Resources/EmbeddingBilling.blood',
                                                                                    'tests/EmbeddingBillingTests.blood'],
                                                                                   'http.Client '
                                                                                   'http.Client.execute '
                                                                                   'http.ClientResponse '
                                                                                   'http.ClientResponse.json '
                                                                                   'http.ClientTimeout '
                                                                                   'std.Eq std.Show '
                                                                                   'std.enc.hex_str '
                                                                                   'std.f64.is_finite '
                                                                                   'std.json.Value '
                                                                                   'std.json.decode_bytes '
                                                                                   'std.json.encode '
                                                                                   'std.num.min '
                                                                                   'std.num.parse_u64 '
                                                                                   'std.sync.Mutex '
                                                                                   'std.sync.Shared '
                                                                                   'std.sync.Shared.new_mutex '
                                                                                   'std.sync.Shared.with_mutex '
                                                                                   'std.sync.Shared.release_mutex '
                                                                                   'std.sys.Random '
                                                                                   'std.sys.Random.bytes '
                                                                                   'std.text.ascii_lower_str '
                                                                                   'std.Map.get '
                                                                                   'std.Map.insert '
                                                                                   'std.Map.len '
                                                                                   'std.Set.insert '
                                                                                   'std.text.char_indices '
                                                                                   'std.text.scalar_at'),
 'Native synthetic loopback TLS and WSS trust, hostname, ownership and explicit private-network fixture': (['tools/Fixtures/LoopbackTransport.blood.in',
                                                                                                            'tools/VerifyLoopbackTransport.py'],
                                                                                                           'std.tasks.PoolTasks '
                                                                                                           'std.sys.Net '
                                                                                                           'std.sys.Poll '
                                                                                                           'std.sys.Clock '
                                                                                                           'std.sys.Random '
                                                                                                           'std.sys.TlsRoots '
                                                                                                           'http.HostLookup '
                                                                                                           'http.Client '
                                                                                                           'http.ClientResponse '
                                                                                                           'http.Client.open '
                                                                                                           'http.Client.close_body_quiet '
                                                                                                           'http.Client.read_body '
                                                                                                           'http.OpenedResponse.into_parts '
                                                                                                           'http.WsConn.connect '
                                                                                                           'http.WsConn.close '
                                                                                                           'http.WsConn.abort '
                                                                                                           'http.WsConn.next_event '
                                                                                                           'http.WsConn.send_text '
                                                                                                           'std.bytes.of_str '
                                                                                                           'http.Client.Reactor '
                                                                                                           'http.ClientReactorConfig.default '
                                                                                                           'http.ClientReactorConfig.with_allow_private_ips '
                                                                                                           'http.ClientReactorCtrl.open_body_count '
                                                                                                           'std.sys.TlsRoots.Test '
                                                                                                           'std.sys.TlsRoots.Test.set_pem '
                                                                                                           'std.sys.TlsRoots.Empty '
                                                                                                           'http.WsConn.is_tls')})

# Verified v0.18 exact accepted source and native fixture review groups.
Groups.update({'Data pinned SDK options, bulk workflow and native request fixtures': (['src/Resources/DataDeprecations.blood',
                                                                         'src/Resources/DataSdkClient.blood',
                                                                         'tests/DataBehaviorBatchesTests.blood',
                                                                         'tests/DataBehaviorEvalsTests.blood',
                                                                         'tests/DataBehaviorFineTuningTests.blood',
                                                                         'tests/DataBehaviorFixtureSupport.blood',
                                                                         'tests/DataBehaviorVectorStoresTests.blood',
                                                                         'tests/DataSdkClientParityTests.blood',
                                                                         'tests/DataVectorPollBehaviorTests.blood',
                                                                         'tests/DataVectorUploadConcurrencyTests.blood'],
                                                                        'http.Client http.ClientResponse '
                                                                        'http.ClientResponse.json '
                                                                        'http.ClientRequest '
                                                                        'http.ClientHeaders '
                                                                        'http.OpenedResponse '
                                                                        'http.OpenedResponse.into_parts '
                                                                        'http.Client.read_body '
                                                                        'http.Client.close_body_quiet '
                                                                        'std.Json std.json.Value '
                                                                        'std.json.decode std.json.encode '
                                                                        'std.json.decode_bytes '
                                                                        'std.tasks.for_n_bounded '
                                                                        'std.tasks.PoolTasks '
                                                                        'std.tasks.CancelToken '
                                                                        'std.tasks.CancelToken.is_cancelled '
                                                                        'std.sync.Shared.with_mutex '
                                                                        'std.sim.ClockCtrl.advance '
                                                                        'std.sys.Clock.now '
                                                                        'std.sys.Clock.sleep '
                                                                        'std.sys.Clock.wall'),
 'Media client reader upload and pinned generated wire/poll/Azure fixtures': (['src/Resources/MediaClientUpload.blood',
                                                                               'tests/AzureBehaviorParityTests.blood',
                                                                               'tests/MediaClientUploadTests.blood',
                                                                               'tests/MediaGeneratedBehaviorHelpers.blood',
                                                                               'tests/MediaGeneratedBehaviorTests.blood',
                                                                               'tests/MediaImageBehaviorParityTests.blood',
                                                                               'tests/MediaManagedPollParityTests.blood'],
                                                                              'http.Client http.ClientBody '
                                                                              'http.ClientBody.default_content_type '
                                                                              'http.ClientRequest '
                                                                              'http.ClientHeaders '
                                                                              'http.ClientResponse '
                                                                              'http.OpenedResponse.into_parts '
                                                                              'http.Client.read_body '
                                                                              'http.Client.close_body_quiet '
                                                                              'std.Json std.Eq std.sys.Fs '
                                                                              'std.sys.Fs.open '
                                                                              'std.sys.Fs.stat_fd '
                                                                              'std.sys.Fs.close_quiet '
                                                                              'std.sys.IoError std.sys.Clock '
                                                                              'std.path.file_name '
                                                                              'std.num.min std.tasks.Tasks '
                                                                              'std.tasks.PoolTasks '
                                                                              'std.tasks.for_n_bounded '
                                                                              'std.Set.new '
                                                                              'std.Set.insert_str_view '
                                                                              'std.json.Value '
                                                                              'std.json.decode '
                                                                              'std.json.encode'),
 'Immutable native media attachment extraction and exact JSON array/object preservation': (['src/Resources/MediaAttachments.blood',
                                                                                            'tests/MediaAttachmentTests.blood'],
                                                                                           'std.Eq std.Json '
                                                                                           'std.json.Value '
                                                                                           'std.json.Value.is_array '
                                                                                           'std.json.Value.is_object '
                                                                                           'std.json.object '
                                                                                           'std.json.ObjectBuilder.push '
                                                                                           'std.json.ObjectBuilder.finish '
                                                                                           'std.buf.new '
                                                                                           'std.buf.push '
                                                                                           'std.Vec.push '
                                                                                           'std.Vec.reverse '
                                                                                           'std.Vec.pop '
                                                                                           'std.Set.new '
                                                                                           'std.Set.insert_str_view '
                                                                                           'std.json.decode '
                                                                                           'std.json.encode'),
 'Responses exact native cursor, typed event and operation graph': (['src/Resources/ResponseNativeCursor.blood',
                                                                     'src/Resources/ResponseNativeEventOperations.blood',
                                                                     'src/Resources/ResponseNativeOperations.blood',
                                                                     'tests/ResponseNativeCursorTests.blood',
                                                                     'tests/ResponseNativeEventOperationsTests.blood',
                                                                     'tests/ResponseNativeOperationsTests.blood'],
                                                                    'std.Json std.json.Value std.json.decode '
                                                                    'std.json.encode std.json.decode_bytes '
                                                                    'std.enc.base64_str std.Vec.reverse '
                                                                    'std.Vec.pop http.Client '
                                                                    'http.ClientResponse '
                                                                    'http.ClientResponse.text '
                                                                    'http.OpenedResponse '
                                                                    'http.OpenedResponse.into_parts '
                                                                    'http.Client.read_body '
                                                                    'http.Client.close_body_quiet'),
 'Advanced source-derived path/positive request behavior and native task predispatch': (['tests/Advanced/PathValidation1Tests.blood',
                                                                                         'tests/Advanced/PathValidation2Tests.blood',
                                                                                         'tests/Advanced/PathValidation3Tests.blood',
                                                                                         'tests/Advanced/PathValidation4Tests.blood',
                                                                                         'tests/Advanced/PathValidation5Tests.blood',
                                                                                         'tests/Advanced/PathValidation6Tests.blood',
                                                                                         'tests/Advanced/PathValidation7Tests.blood',
                                                                                         'tests/Advanced/PathValidation8Tests.blood',
                                                                                         'tests/Advanced/PinnedAdvancedPositiveHelpers.blood',
                                                                                         'tests/Advanced/PinnedPositiveBehavior1Tests.blood'],
                                                                                        'std.tasks.Tasks '
                                                                                        'std.tasks.PoolTasks '
                                                                                        'std.tasks.for_n_bounded '
                                                                                        'std.Json std.Eq '
                                                                                        'std.json.Value '
                                                                                        'std.json.Value.get_view '
                                                                                        'std.json.Value.parse '
                                                                                        'std.json.decode '
                                                                                        'std.json.decode_bytes '
                                                                                        'std.json.encode '
                                                                                        'std.num.parse_f64 '
                                                                                        'std.f64.is_finite '
                                                                                        'std.Set.new '
                                                                                        'std.Set.insert_str_view '
                                                                                        'std.bytes.of_str '
                                                                                        'std.text.from_utf8_slice '
                                                                                        'http.Client '
                                                                                        'http.ClientResponse '
                                                                                        'http.ClientResponse.text '
                                                                                        'http.OpenedResponse.into_parts '
                                                                                        'http.Client.read_body '
                                                                                        'http.Client.close_body_quiet '
                                                                                        'http.ClientHeaders.get'),
 'Common generated typed route fidelity, strict chat snapshot and explicit lazy embedding body': (['src/Models/ChatStructuredParsing.blood',
                                                                                                   'src/Resources/ChatStructuredStream.blood',
                                                                                                   'src/Resources/CommonTypedOperations.blood',
                                                                                                   'src/Resources/EmbeddingLazyParse.blood',
                                                                                                   'tests/ChatStructuredStreamTests.blood',
                                                                                                   'tests/CommonGeneratedFixtureSupport.blood',
                                                                                                   'tests/CommonGeneratedPinnedTests.blood',
                                                                                                   'tests/CommonPinnedFidelityTests.blood'],
                                                                                                  'http.CLIENT_DEFAULT_MAX_RESPONSE_BYTES '
                                                                                                  'http.CLIENT_READ_CHUNK_BYTES '
                                                                                                  'http.Client '
                                                                                                  'http.Client.read_body '
                                                                                                  'http.Client.close_body_quiet '
                                                                                                  'http.ClientHeaders '
                                                                                                  'http.ClientResponse '
                                                                                                  'http.OpenedResponse.into_parts '
                                                                                                  'std.json.decode_bytes '
                                                                                                  'std.json.Value.kind '
                                                                                                  'std.json.Value.at_view '
                                                                                                  'std.json.Value.as_f64 '
                                                                                                  'std.json.Value.get_view '
                                                                                                  'std.json.Value '
                                                                                                  'std.json.decode '
                                                                                                  'std.json.encode '
                                                                                                  'std.Json '
                                                                                                  'std.num.min '
                                                                                                  'std.u64.saturating_add '
                                                                                                  'std.tasks.for_n_bounded '
                                                                                                  'std.tasks.PoolTasks'),
 'Advanced explicit fileless encoded multipart and optional attachment route compatibility': (['src/Resources/Advanced/AttachmentCompatibility.blood',
                                                                                               'src/Resources/Advanced/EncodedMultipart.blood',
                                                                                               'tests/Advanced/AttachmentCompatibilityTests.blood',
                                                                                               'tests/Advanced/EncodedMultipartParityTests.blood'],
                                                                                              'http.Client '
                                                                                              'http.ClientBody '
                                                                                              'http.ClientResponse '
                                                                                              'http.ClientResponse.json '
                                                                                              'http.OpenedResponse.into_parts '
                                                                                              'http.Client.read_body '
                                                                                              'http.Client.close_body_quiet '
                                                                                              'std.json.Value '
                                                                                              'std.json.Value.as_str '
                                                                                              'std.json.Value.parse '
                                                                                              'std.json.encode '
                                                                                              'std.json.decode_bytes '
                                                                                              'std.json.object '
                                                                                              'std.json.ObjectBuilder.push '
                                                                                              'std.json.ObjectBuilder.finish '
                                                                                              'std.Set.new '
                                                                                              'std.Set.insert_str_view '
                                                                                              'std.Set.contains_str '
                                                                                              'std.u64.saturating_add '
                                                                                              'std.bytes.of_str '
                                                                                              'std.text.from_utf8_slice'),
 'Exact source fixture mock HTTP dispatch, response handle tracking and native clock/tasks': (['tests/Advanced/AttachmentCompatibilityTests.blood',
                                                                                               'tests/Advanced/EncodedMultipartParityTests.blood',
                                                                                               'tests/Advanced/PathValidation1Tests.blood',
                                                                                               'tests/Advanced/PathValidation2Tests.blood',
                                                                                               'tests/Advanced/PathValidation3Tests.blood',
                                                                                               'tests/Advanced/PathValidation4Tests.blood',
                                                                                               'tests/Advanced/PathValidation5Tests.blood',
                                                                                               'tests/Advanced/PathValidation6Tests.blood',
                                                                                               'tests/Advanced/PathValidation7Tests.blood',
                                                                                               'tests/Advanced/PathValidation8Tests.blood',
                                                                                               'tests/Advanced/PinnedAdvancedPositiveHelpers.blood',
                                                                                               'tests/Advanced/PinnedPositiveBehavior1Tests.blood',
                                                                                               'tests/CommonGeneratedFixtureSupport.blood',
                                                                                               'tests/CommonGeneratedPinnedTests.blood',
                                                                                               'tests/CommonPinnedFidelityTests.blood',
                                                                                               'tests/DataBehaviorBatchesTests.blood',
                                                                                               'tests/DataBehaviorEvalsTests.blood',
                                                                                               'tests/DataBehaviorFineTuningTests.blood',
                                                                                               'tests/DataBehaviorFixtureSupport.blood',
                                                                                               'tests/DataBehaviorVectorStoresTests.blood',
                                                                                               'tests/MediaGeneratedBehaviorHelpers.blood',
                                                                                               'tests/MediaGeneratedBehaviorTests.blood',
                                                                                               'tests/MediaImageBehaviorParityTests.blood'],
                                                                                              'http.Client.Stub '
                                                                                              'http.ClientStubConfig '
                                                                                              'http.ClientStubConfig.empty '
                                                                                              'http.ClientStubConfig.with_route '
                                                                                              'http.ClientStubCtrl '
                                                                                              'http.ClientStubCtrl.requests '
                                                                                              'http.ClientStubCtrl.request_count '
                                                                                              'http.ClientStubCtrl.open_body_count '
                                                                                              'http.ClientStubCtrl.clear_routes '
                                                                                              'http.ClientStubCtrl.add_route '
                                                                                              'http.StubRoute.ok '
                                                                                              'http.StubRoute.text '
                                                                                              'std.sys.Clock.Live '
                                                                                              'std.tasks.PoolTasks '
                                                                                              'std.tasks.for_n_bounded')})

# v0.19 actual source and native case areas.
Groups.update({'Explicit safe redirect following': (['src/Core/RedirectPolicy.blood', 'tests/RedirectPolicyTests.blood'],
                                      'http.resolve_location http.url_text http.same_origin http.redirects_to_get '
                                      'http.is_redirect http.is_idempotent_method http.ClientHeaders.new '
                                      'http.ClientHeaders.entries http.Client.open http.OpenedResponse.close_quiet '
                                      'std.sys.Clock.now std.u64.saturating_add'),
 'Bedrock provenance copies and retry summary': (['src/Core/BedrockCopies.blood',
                                                  'src/Core/CloudProviders.blood',
                                                  'src/Core/RetryObservation.blood',
                                                  'src/Core/RetrySummaries.blood',
                                                  'tests/BedrockCopyTests.blood',
                                                  'tests/RetrySummaryParityTests.blood'],
                                                 'http.parse_url http.Client.open std.json.Value std.json.encode '
                                                 'std.json.decode std.sys.Clock.now std.tasks.PoolTasks '
                                                 'std.tasks.for_n_bounded'),
 'Native bounded live transcript grouping': (['src/Resources/Advanced/LiveTranscript.blood',
                                              'tests/Advanced/LiveTranscriptTests.blood'],
                                             'std.f64.floor std.f64.ceil std.f64.is_finite '
                                             'std.text.char_start_before std.text.is_alphanumeric std.text.lower '
                                             'std.text.push_byte std.text.push_char std.text.replace '
                                             'std.text.scalar_len std.text.char_indices std.text.decode_char '
                                             'std.mem.take std.num.parse_f64 std.num.parse_u64'),
 'Loose embedding and deferred raw Chat projection': (['src/Resources/ChatLazyParse.blood',
                                                       'src/Resources/ChatPullStream.blood',
                                                       'src/Resources/ChatSinglePassTools.blood',
                                                       'src/Resources/LooseEmbeddingWire.blood',
                                                       'tests/ChatLazyPinnedTests.blood',
                                                       'tests/ChatPinnedToolDeltaTests.blood',
                                                       'tests/ChatSinglePassPinnedTests.blood',
                                                       'tests/LooseEmbeddingPinnedTests.blood',
                                                       'tests/PinnedModelWireBehaviorTests.blood'],
                                                      'std.bytes.load_u32_le std.f32.from_bits std.f32.is_finite '
                                                      'std.enc.base64_decode_vec std.json.Value '
                                                      'std.json.ObjectBuilder.finish std.json.decode std.json.encode '
                                                      'std.tasks.for_n_bounded'),
 'Typed Response request graph and pure function execution ledger': (['src/Models/ResponseTypedRequests1.blood',
                                                                      'src/Models/ResponseTypedRequests10.blood',
                                                                      'src/Models/ResponseTypedRequests2.blood',
                                                                      'src/Models/ResponseTypedRequests3.blood',
                                                                      'src/Models/ResponseTypedRequests4.blood',
                                                                      'src/Models/ResponseTypedRequests5.blood',
                                                                      'src/Models/ResponseTypedRequests6.blood',
                                                                      'src/Models/ResponseTypedRequests7.blood',
                                                                      'src/Models/ResponseTypedRequests8.blood',
                                                                      'src/Models/ResponseTypedRequests9.blood',
                                                                      'src/Resources/ResponseFunctionRunner.blood',
                                                                      'src/Resources/ResponseTypedRequestPlans.blood',
                                                                      'tests/PinnedResponseFixtureHelpers.blood',
                                                                      'tests/PinnedResponseResource10Tests.blood',
                                                                      'tests/PinnedResponseResource1Tests.blood',
                                                                      'tests/PinnedResponseResource2Tests.blood',
                                                                      'tests/PinnedResponseResource3Tests.blood',
                                                                      'tests/PinnedResponseResource4Tests.blood',
                                                                      'tests/PinnedResponseResource5Tests.blood',
                                                                      'tests/PinnedResponseResource6Tests.blood',
                                                                      'tests/PinnedResponseResource7Tests.blood',
                                                                      'tests/PinnedResponseResource8Tests.blood',
                                                                      'tests/PinnedResponseResource9Tests.blood',
                                                                      'tests/ResponseFunctionRunnerTests.blood',
                                                                      'tests/ResponseTypedRequests10Tests.blood',
                                                                      'tests/ResponseTypedRequests1Tests.blood',
                                                                      'tests/ResponseTypedRequests2Tests.blood',
                                                                      'tests/ResponseTypedRequests3Tests.blood',
                                                                      'tests/ResponseTypedRequests4Tests.blood',
                                                                      'tests/ResponseTypedRequests5Tests.blood',
                                                                      'tests/ResponseTypedRequests6Tests.blood',
                                                                      'tests/ResponseTypedRequests7Tests.blood',
                                                                      'tests/ResponseTypedRequests8Tests.blood',
                                                                      'tests/ResponseTypedRequests9Tests.blood'],
                                                                     'std.Json std.json.Value std.json.decode '
                                                                     'std.json.encode std.json.ObjectBuilder.finish '
                                                                     'http.Client.Stub http.ClientStubCtrl.requests '
                                                                     'http.ClientStubCtrl.open_body_count '
                                                                     'std.tasks.PoolTasks std.tasks.for_n_bounded'),
 'Exact Advanced specialized and positive wire behavior': (['tests/Advanced/PinnedAdvancedSpecialFixture.blood',
                                                            'tests/Advanced/PinnedAdvancedSpecialSourceTests.blood',
                                                            'tests/Advanced/PinnedAdvancedStreamFixture.blood',
                                                            'tests/Advanced/PinnedAdvancedStreamSourceTests.blood',
                                                            'tests/Advanced/PinnedPositiveBehavior2Tests.blood',
                                                            'tests/Advanced/PinnedPositiveBehavior3Tests.blood',
                                                            'tests/Advanced/PinnedPositiveBehavior4Tests.blood'],
                                                           'http.Client.Stub http.ClientStubCtrl.requests '
                                                           'http.ClientStubCtrl.open_body_count std.tasks.PoolTasks '
                                                           'std.tasks.for_n_bounded std.json.Value std.json.encode '
                                                           'std.json.decode'),
 'Azure inspect and media lifecycle': (['src/Resources/AzureInspection.blood',
                                        'tests/AzureInspectionCases.blood',
                                        'tests/AzureInspectionGeneratedTests.blood',
                                        'tests/MediaFileLifecycleTests.blood',
                                        'tools/CheckMediaStaticContracts.py',
                                        'tools/GenerateAzureInspectionTests.py'],
                                       'std.sys.Env std.sys.Fs.stat_fd std.os.Fd.borrow std.tasks.PoolTasks '
                                       'std.tasks.for_n_bounded http.Client.Stub http.ClientStubCtrl.requests')})

# v0.20 exact source-tested call-site areas; no new runtime names.
Groups.update({'Explicit pinned Media deprecation notice and task/error lanes': (['src/Resources/MediaPlan.blood',
                                                                    'src/Resources/MediaPlanFiles.blood',
                                                                    'src/Resources/MediaPlanImages.blood',
                                                                    'src/Resources/MediaPlanAudio.blood',
                                                                    'src/Resources/MediaPlanVideos.blood',
                                                                    'src/Resources/MediaDeprecations.blood',
                                                                    'tests/MediaDeprecationTests.blood',
                                                                    'tests/MediaGeneratedBehaviorTests.blood',
                                                                    'tests/MediaGeneratedBehaviorHelpers.blood'],
                                                                   'http.Client.Stub http.ClientStubConfig.empty '
                                                                   'http.ClientStubCtrl.open_body_count '
                                                                   'http.ClientStubCtrl.request_count '
                                                                   'http.ClientStubCtrl.requests http.StubRoute.text '
                                                                   'http.StubRoute.ok '
                                                                   'http.OpenedResponse.close_quiet std.bytes.of_str '
                                                                   'std.json.decode std.json.encode '
                                                                   'std.tasks.PoolTasks std.tasks.for_n_bounded '
                                                                   'std.sys.Clock.Live'),
 'Advanced complete ordinary fixture and explicit stream value presence': (['src/Models/Advanced/AgentSessions.blood',
                                                                            'src/Models/Advanced/BetaThreads.blood',
                                                                            'src/Models/Advanced/Completions.blood',
                                                                            'src/Resources/Advanced/AgentSessions.blood',
                                                                            'src/Resources/Advanced/BetaThreads.blood',
                                                                            'src/Resources/Advanced/Completions.blood',
                                                                            'tests/Advanced/AdvancedStreamPresenceTests.blood',
                                                                            'tests/Advanced/PinnedAdvancedPositiveHelpers.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior1Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior2Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior3Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior4Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior5Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior6Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior7Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior8Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior9Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior10Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior11Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior12Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior13Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior14Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior15Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior16Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior17Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior18Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior19Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior20Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior21Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior22Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior23Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior24Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior25Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior26Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior27Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior28Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior29Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior30Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior31Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior32Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior33Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior34Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior35Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior36Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior37Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior38Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior39Tests.blood',
                                                                            'tests/Advanced/PinnedPositiveBehavior40Tests.blood'],
                                                                           'http.Client http.Client.Stub '
                                                                           'http.ClientHeaders.new '
                                                                           'http.ClientStubCtrl.open_body_count '
                                                                           'http.ClientStubCtrl.request_count '
                                                                           'http.ClientStubCtrl.requests '
                                                                           'std.json.Value.parse std.json.decode '
                                                                           'std.json.encode std.json.Bad '
                                                                           'std.tasks.PoolTasks '
                                                                           'std.tasks.for_n_bounded'),
 'Source-pinned recorded Chat completion and SSE snapshots': (['tests/PinnedChatCompletionSnapshots.blood',
                                                               'tests/PinnedChatStreamingSnapshots.blood',
                                                               'tests/PinnedChatSnapshotSupport.blood',
                                                               'tests/PinnedChatEdgeSnapshots.blood'],
                                                              'http.Client http.Client.Stub '
                                                              'http.ClientStubConfig.empty '
                                                              'http.ClientStubCtrl.open_body_count '
                                                              'http.ClientStubCtrl.request_count '
                                                              'http.ClientStubCtrl.requests http.StubRoute.text '
                                                              'std.Json std.json.Value std.json.decode '
                                                              'std.json.encode std.json.raw_value_at')})

Groups.update({'Advanced explicit runtime deprecation notices': (['src/Resources/Advanced/PreparedCall.blood', 'src/Resources/Advanced/Deprecations.blood', 'src/Resources/Advanced/BetaAssistants.blood', 'src/Resources/Advanced/BetaThreads.blood', 'src/Resources/Advanced/Completions.blood', 'tests/Advanced/AdvancedDeprecationNoticeTests.blood', 'tests/Advanced/PinnedAdvancedStreamSourceTests.blood', 'tests/Advanced/PathValidation2Tests.blood', 'tests/Advanced/PathValidation3Tests.blood'], 'std.Json std.Eq std.json.Value.parse std.json.decode std.json.encode http.Client http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Configured unit-result response handling': (['src/Core/SdkClient.blood', 'src/Resources/ResponseTypedRequestPlans.blood', 'tests/ClientDiscardTests.blood', 'tests/PinnedResponseFixtureHelpers.blood'], 'http.Client http.Client.read_body http.Client.close_body_quiet http.ClientStubCtrl.requests http.ClientStubCtrl.open_body_count http.ClientStubCtrl.request_count std.sys.Clock std.json.Value.parse'), 'Explicit raw SSE optional metadata and owned traversal': (['src/Resources/MediaSseParser.blood', 'src/Resources/RawSseTransport.blood', 'tests/RawSdkSseParityTests.blood', 'tests/RawSseTransportTests.blood'], 'std.bytes.Bytes.new std.bytes.Bytes.clear std.bytes.Bytes.push_byte std.bytes.Bytes.push_bytes std.bytes.Bytes.into_str std.bytes.Bytes.len std.bytes.validate_utf8 std.bytes.find_byte2 std.text.from_utf8_slice std.num.parse_i64 std.num.parse_u64 std.mem.replace std.tasks.CancelToken std.tasks.CancelToken.is_cancelled std.tasks.Tasks std.tasks.for_n_bounded http.Client http.Client.read_body http.Client.close_body_quiet http.OpenedResponse.into_parts http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count http.Client.Stub std.json.Value.parse')})

Groups.update({'Exact pinned path parameter diagnostics': (['src/Core/PathParameterDiagnostics.blood', 'src/Resources/Advanced/PathDiagnostics.blood', 'src/Resources/MediaPathDiagnostics.blood', 'src/Resources/ResponsePathDiagnostics.blood', 'tests/PathParameterDiagnosticsTests.blood', 'tests/Advanced/PathValidation1Tests.blood', 'tests/Advanced/PathValidation2Tests.blood', 'tests/Advanced/PathValidation3Tests.blood', 'tests/Advanced/PathValidation4Tests.blood', 'tests/Advanced/PathValidation5Tests.blood', 'tests/Advanced/PathValidation6Tests.blood', 'tests/Advanced/PathValidation7Tests.blood', 'tests/Advanced/PathValidation8Tests.blood', 'tests/MediaGeneratedBehaviorTests.blood', 'tests/PinnedResponseResource1Tests.blood', 'tests/PinnedResponseResource2Tests.blood', 'tests/PinnedResponseResource3Tests.blood', 'tests/PinnedResponseResource4Tests.blood', 'tests/PinnedResponseResource5Tests.blood', 'tests/PinnedResponseResource6Tests.blood', 'tests/PinnedResponseResource7Tests.blood', 'tests/PinnedResponseResource8Tests.blood', 'tests/PinnedResponseResource9Tests.blood', 'tests/PinnedResponseResource10Tests.blood'], 'std.Json std.Eq std.json.decode std.tasks.Tasks std.tasks.for_n_bounded http.Client http.Client.Stub http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count'), 'Protected credential aliases and redacted issuer validation': (['src/Core/Core.blood', 'src/Core/ClientMetadata.blood', 'src/Core/CloudProviders.blood', 'src/Core/WorkloadIdentity.blood', 'tests/ClientMetadataTests.blood', 'tests/CloudProviderTests.blood', 'tests/WorkloadIssuerTests.blood'], 'std.text.ascii_lower_str std.text.replace http.is_valid_header http.ClientHeaders.entries http.ClientHeaders.remove http.ClientHeaders.get_all http.ClientHeaders.get std.json.Value.get_view std.json.Value.as_str std.json.decode_bytes std.Set.new std.Set.insert_str_view std.f64.is_finite std.Show'), 'Legacy Assistants first interval and terminal polling': (['src/Resources/Advanced/RunPolling.blood', 'tests/Advanced/RunPollingTests.blood'], 'http.ClientHeaders.get std.num.parse_u64 std.num.min std.sys.Clock std.sys.Clock.sleep std.time.Duration std.sim.ClockCtrl.peek_ns std.sim.ClockCtrl.sleeps http.Client.Stub http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.tasks.Tasks std.tasks.for_n_bounded')})

Groups.update({'Foreground Responses function caller admission and checkpoint identity': (['src/Resources/ResponseFunctionRunner.blood', 'tests/ResponseFunctionCallerPolicyTests.blood'], 'std.Json std.Eq std.json.Value.get_view std.json.Value.parse std.json.decode std.json.encode std.tasks.Tasks std.tasks.for_n_bounded http.Client.Stub http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count'), 'Bounded caller-fed Responses WebSocket projection and immutable numeric snapshots': (['src/Resources/ResponseWsAccumulator.blood', 'tests/ResponseWsAccumulatorTests.blood'], 'std.Json std.Eq std.json.Value.parse std.json.Value.encode std.json.decode std.json.encode std.json.ObjectBuilder.finish std.Map.new std.Map.lookup std.Map.insert std.Set.new std.Set.insert_str_view std.Set.contains std.text.cmp'), 'Explicit buffered response compatibility encoding and number bounds': (['src/Core/BufferedResponseCompatibility.blood', 'tests/BufferedResponseCompatibilityTests.blood'], 'std.bytes.Bytes.new std.bytes.Bytes.len std.bytes.Bytes.push_byte std.bytes.Bytes.into_str std.text.from_utf8_slice std.text.ascii_lower_str std.json.Value.parse std.json.Value.get_view std.json.decode std.json.encode std.Set.new std.Set.insert_str_view std.tasks.Tasks std.tasks.for_n_bounded'), 'Exact public synthetic Bedrock signature vectors and buffered framing': (['src/Core/BedrockSigning.blood', 'tests/PinnedBedrockSigningTests.blood'], 'http.ClientRequest.new http.ClientRequest.with_header http.ClientRequest.with_bytes_body http.ClientHeaders.entries http.ClientHeaders.get_all std.crypto.sha256 std.crypto.HmacSha256.new std.enc.hex_str std.text.ascii_lower_str'), 'Native socket upgrade diagnostics and local rejection validation': (['src/Resources/Advanced/SocketOpenDiagnostics.blood', 'src/Resources/Advanced/SocketAdapter.blood', 'src/Resources/Advanced/Sockets.blood', 'tests/Advanced/SocketOpenDiagnosticsTests.blood', 'tools/Fixtures/LoopbackTransport.blood.in'], 'http.WsConnError http.WsError http.FetchError http.WsConn.connect http.WsConn.abort http.WsDialConfig http.ClientHeaders.get_all http.ClientHeaders.entries std.Show std.Eq std.text.ascii_lower_str'), 'Explicit workload host authority and bounded native text encoding': (['src/Core/WorkloadHostAuthority.blood', 'src/Core/NativeResponseText.blood', 'tests/WorkloadIssuerTests.blood'], 'std.text.ascii_lower_str std.bytes.Bytes.new std.bytes.Bytes.push_byte std.bytes.Bytes.to_str std.text.from_utf8_slice std.num.min http.ClientResponse http.Client.Stub std.tasks.Tasks std.tasks.for_n_bounded http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count')})

Groups.update({'Foreground Responses lane routing, bounded retired IDs and explicit create preflight': (['src/Resources/ResponseWsSession.blood', 'tests/ResponseWsSessionTests.blood', 'src/Resources/Advanced/SocketAdapter.blood'], 'http.WsMessage std.json.Value std.json.Value.get_view std.json.Value.as_str std.json.Value.encode std.json.ObjectBuilder.push std.json.ObjectBuilder.finish std.bytes.of_str std.text.from_utf8_slice std.Map.new std.Map.lookup std.Map.insert std.Map.contains std.Set.new std.Set.insert_str_view std.Set.contains std.Set.len std.mem.replace std.Vec.push std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Split-phase socket reservations and terminal sealing with native task ownership': (['src/Resources/Advanced/SocketSendReservation.blood', 'tests/Advanced/SocketSendReservationTests.blood'], 'http.WsMessage std.mem.take std.sync.next_unique_id std.sync.Shared.new_mutex std.sync.Shared.release_mutex std.sync.Shared.share std.sync.Shared.with_mutex std.tasks.PoolTasks std.tasks.for_n_bounded std.sys.Clock.Live std.sys.Clock.sleep std.time.Duration std.Vec.push std.Vec.reserve'), 'Explicit fixed workload subject metadata plans and bounded chosen filesystem mount': (['src/Core/WorkloadSubjectSources.blood', 'tests/WorkloadSubjectSourcesTests.blood', 'src/Core/WorkloadIdentity.blood'], 'std.sys.Fs std.sys.Fs.open std.sys.Fs.read_exact_at std.sys.Fs.stat_fd std.sys.Fs.close_quiet std.sys.Fs.write std.sys.MemFs std.text.from_utf8_slice std.bytes.of_str std.json.Value.parse std.json.Value.get_view std.json.Value.as_str http.ClientRequest.get http.ClientRequest.with_timeout http.ClientRequest.with_max_response_bytes http.ClientRequest.with_header http.ClientResponse.is_ok http.ClientHeaders.new http.Client.Stub std.sync.Shared.new_mutex std.sync.Shared.with_mutex std.Show'), 'Native exact OpenAPI dump compact bytes and explicit optional presence': (['tests/PinnedOpenapiDumpTests.blood'], 'std.Json std.json.encode std.json.object std.json.ObjectBuilder.push std.json.ObjectBuilder.finish std.json.Value.encode std.text.repeat')})

# v0.25 explicit provider, socket and audio compatibility source/test scope.
Groups.update({'Explicit provider selection and selected static credentials': (['src/Core/SdkProviderSelection.blood', 'tests/SdkProviderSelectionTests.blood'], 'std.sys.Env std.sys.EnvMap.from std.sys.Env.Fixed std.sys.Env.Empty std.Show std.Eq http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.open_body_count'), 'Regional HTTP and separately scoped WebSocket routing': (['src/Core/SdkRegionalSocketRouting.blood', 'tests/SdkRegionalSocketRoutingTests.blood'], 'http.ws_parse_url std.json.Value std.json.Value.encode std.json.decode std.json.encode http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.open_body_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Explicit selected Bedrock static profile and foreground environment authority': (['src/Core/BedrockStaticSources.blood', 'src/Core/BedrockSigning.blood', 'tests/BedrockStaticSourcesTests.blood'], 'std.sys.Env std.sys.EnvMap.from std.sys.Env.Fixed std.sys.Env.Empty std.sys.Fs std.sys.Fs.open std.sys.Fs.stat_fd std.sys.Fs.read_exact_at std.sys.Fs.close_quiet std.sys.Fs.write std.sys.MemFs std.text.from_utf8_slice std.text.ascii_lower_str std.Map.new std.Map.lookup std.Map.insert std.Set.new std.Set.insert_str_view http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.sim.SimClockStore std.sim.SimClock'), 'Explicit raw socket recovery receipt with finite original frame bounds': (['src/Resources/Advanced/SocketRecoveryReceipt.blood', 'tests/Advanced/SocketRecoveryReceiptTests.blood'], 'http.WsMessage std.Show std.Malformed std.text.from_utf8_slice std.bytes.of_str std.json.encode std.Vec.push std.tasks.PoolTasks std.tasks.for_n_bounded std.sim.SimClock std.sim.SimClockStore std.sim.SimRandom std.sim.SimTapeStore'), 'Foreground typed Translation socket lifecycle and raw event retention': (['src/Resources/Advanced/TranslationSocketSession.blood', 'tests/Advanced/TranslationSocketSessionTests.blood'], 'http.WsMessage std.json.Value std.json.Value.parse std.json.decode std.tasks.CancelToken std.tasks.CancelToken.is_cancelled std.tasks.scope_cancelled std.tasks.CancelSource.new std.tasks.CancelSource.token std.tasks.CancelSource.cancel std.tasks.CancelSource.close std.tasks.PoolTasks std.tasks.for_n_bounded std.Show'), 'Explicit audio response projection and owned deferred parsing': (['src/Resources/MediaAudioFormatCompatibility.blood', 'tests/MediaAudioFormatCompatibilityTests.blood'], 'http.ClientResponse http.ClientResponse.is_ok http.OpenedResponse http.OpenedResponse.into_parts http.Client.close_body_quiet http.Client.Stub http.ClientStubCtrl.open_body_count std.text.from_utf8_slice std.tasks.CancelToken std.tasks.Tasks std.tasks.PoolTasks std.tasks.for_n_bounded std.bytes.of_str std.Show')})

# v0.26 exact native source and test scopes.
Groups.update({'Pinned administrator external storage typed provider and external key lifecycle': (['src/Resources/Advanced/ExternalStorageProviderProjection.blood', 'tests/Advanced/PinnedAdminExternalProtectionTests.blood', 'tests/Advanced/PinnedAdminExternalProtectionFixture.blood'], 'std.Show std.Eq std.json.Value std.json.Value.get_view std.json.Value.as_str std.json.Value.encode std.json.decode http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.open_body_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Explicit foreground hosted clock lexical timing receipts and bounded restoration': (['src/Resources/ResponseFunctionRunner.blood', 'src/Resources/ResponseRunnerHostedTiming.blood', 'tests/ResponseRunnerHostedTimingTests.blood'], 'std.json.Value std.json.Value.as_str std.Map.new std.Map.lookup std.Map.insert std.Set.new std.Set.contains_str std.Set.insert_str_view std.tasks.PoolTasks std.tasks.for_n_bounded http.Client.Stub http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count'), 'Caller-owned platform diagnostic snapshot and explicit HTTP header projection': (['src/Core/SdkPlatformMetadata.blood', 'src/Core/SdkClient.blood', 'src/Core/Core.blood', 'tests/SdkPlatformMetadataTests.blood'], 'std.Show std.text.ascii_lower_str http.ClientHeaders.get http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.open_body_count std.sys.Clock.Live std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Configured Chat accepted-body read faults redacted prepared inspection and no replay': (['src/Resources/ChatOwnedStream.blood', 'src/Resources/Advanced/EventReader.blood', 'tests/ChatOwnedStreamReadFaultTests.blood'], 'std.Show std.text.ascii_lower_str http.Client http.ClientError http.RequestError http.TimeoutPhase http.ClientBodyChunk http.Client.read_body http.Client.close_body_quiet http.ClientHeaders.get http.ClientHeaders.new http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.open_body_count std.sync.Shared.new_mutex std.sync.Shared.with_mutex std.tasks.PoolTasks std.tasks.for_n_bounded')})

# v0.27 tested exact Agent and conditional trace/decision scopes. Capture only after native gates.
Groups.update({'Explicit Agent budget foreground raw typed boundary and owned synthetic frame observation': (['src/Resources/Advanced/AgentBudgetObservation.blood', 'tests/Advanced/PinnedAgentBudgetTests.blood', 'tests/Advanced/PinnedAgentBudgetFixture.blood'], 'std.Show std.crypto.sha256 std.bytes.of_str std.Map.new std.Map.lookup std.Map.insert std.Map.len std.json.Value.get_view std.json.Value.as_str std.json.Value.encode http.Client http.BodyHandle.mint http.BodyHandle.parts http.BodyHandle.unpack http.next_client_issuer http.OpenedResponse.into_parts http.OpenedResponse.new http.Client.open http.Client.read_body http.Client.close_body http.Client.execute_all http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.sync.Shared.new_mutex std.sync.Shared.with_mutex std.sync.Shared.share std.sync.Shared.release_mutex std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Checked Agent nullable exact wire replay and explicit typed null construction': (['src/Resources/Advanced/AgentWireReplay.blood', 'tests/Advanced/PinnedAgentDefaultEnvironmentTests.blood', 'tests/Advanced/PinnedAgentDefaultEnvironmentFixture.blood'], 'std.Json std.Show std.json.Value.parse std.json.Value.get std.json.Value.get_view std.json.Value.encode std.json.encode std.json.decode http.Client.Stub http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Explicit metadata-only trace sink and retry observer': (['src/Core/SdkSafeTrace.blood', 'tests/SdkSafeTraceTests.blood'], 'std.Show std.f64.is_finite http.method_name http.Client http.ClientError http.Client.open http.Client.read_body http.Client.close_body http.Client.execute_all http.ClientHeaders.get http.ClientHeaders.new http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.sync.Shared.new_mutex std.sync.Shared.with_mutex std.sys.Clock.Live std.sim.SimClockStore std.sim.SimClock std.tasks.Tasks.Deterministic std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Bounded foreground Decisions owned raw answer and explicit caller callbacks with receipt diagnostics': (['src/Resources/Advanced/DecisionForegroundRunner.blood', 'tests/Advanced/PinnedDecisionRunnerTests.blood', 'tests/Advanced/PinnedDecisionRunnerFixture.blood'], 'std.Show std.Json std.Eq std.json.Value std.json.Value.parse std.json.Value.get std.json.Value.get_view std.json.Value.as_str std.json.Value.encode std.json.encode std.json.decode std.Set.new std.Set.insert std.num.parse_f64 std.f64.is_finite std.sys.Clock.now std.sys.Clock.Live std.u64.saturating_sub http.ClientBody.len http.Client.execute http.Client.open http.Client.read_body http.Client.close_body http.Client.execute_all http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.tasks.Tasks std.tasks.scope_cancelled std.tasks.PoolTasks std.tasks.for_n_bounded std.sync.Shared.new_mutex std.sync.Shared.with_mutex std.sync.Shared.release_mutex')})

# v0.28 exact additive source scopes; resolve after native validation.
Groups.update({'Explicit Agent typed raw output and source-derived schema comparison': (['src/Resources/Advanced/AgentParsedOutput.blood', 'tests/Advanced/PinnedAgentOutputTests.blood', 'tests/Advanced/PinnedAgentOutputFixture.blood', 'tests/Advanced/PinnedAgentOutputSchemaParityTests.blood'], 'std.Json std.Show std.json.Value std.json.Value.parse std.json.Value.get_view std.json.Value.encode std.json.decode std.json.encode http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Explicit bounded Agent function invocation ledger': (['src/Resources/Advanced/AgentExplicitToolInvocation.blood', 'tests/Advanced/PinnedAgentExplicitToolTests.blood'], 'std.Json std.Show std.Map.new std.Map.lookup std.Map.insert std.Map.len std.json.Value.parse std.json.Value.encode std.json.encode std.json.decode std.crypto.sha256 std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Agent retained partial result and actual accepted stream observation': (['src/Resources/Advanced/AgentBudgetObservation.blood', 'tests/Advanced/PinnedAgentCollectionTests.blood', 'tests/Advanced/PinnedAgentCollectionFixture.blood'], 'http.Client http.BodyHandle.mint http.BodyHandle.parts http.BodyHandle.unpack http.next_client_issuer http.Client.open http.Client.read_body http.Client.close_body http.Client.execute_all http.OpenedResponse.new http.OpenedResponse.into_parts http.ClientStubCtrl.open_body_count http.ClientStubCtrl.request_count std.sync.Shared.new_mutex std.sync.Shared.with_mutex std.sync.Shared.share std.sync.Shared.release_mutex std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Explicit trusted same-origin WSS handshake redirect': (['src/Resources/Advanced/SocketSameOriginRedirect.blood', 'tests/Advanced/PinnedSocketRedirectTests.blood'], 'std.Show http.parse_url http.resolve_location http.url_text std.sys.Clock.now std.sim.ClockCtrl std.sim.ClockCtrl.advance std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Accepted Assistant stream observer failure origin and closure': (['src/Resources/Advanced/AssistantOwnedObserver.blood', 'tests/Advanced/PinnedAssistantObserverTests.blood'], 'http.Client http.ClientError http.TimeoutPhase http.BodyHandle.mint http.BodyHandle.parts http.BodyHandle.unpack http.next_client_issuer http.Client.read_body http.Client.close_body http.OpenedResponse.into_parts http.OpenedResponse.new http.ClientStubCtrl.open_body_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Explicit SDK decimal timeout metadata': (['src/Core/SdkClient.blood', 'tests/PinnedReadTimeoutMetadataTests.blood'], 'http.ClientHeaders.get http.ClientStubCtrl.requests std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Complete Responses function runner validation before caller effects': (['src/Resources/ResponseFunctionRunner.blood', 'tests/PinnedRunnerServerPreflightTests.blood'], 'std.json.Value.parse std.json.Value.get_view http.ClientStubCtrl.clear_requests http.ClientStubCtrl.request_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Detailed provider issuer and API failure origin': (['src/Core/SdkProvider.blood', 'src/Core/WorkloadDetailedCalls.blood', 'src/Core/WorkloadIdentity.blood', 'tests/PinnedWorkloadTransportFailureTests.blood'], 'http.ClientError http.ClientStubCtrl.on http.ClientStubCtrl.requests http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.sync.Shared.with_mutex std.tasks.PoolTasks std.tasks.for_n_bounded')})

# Actual v0.29 source/test call sites; prior groups remain byte-identical.
Groups.update({'Agent nullable session update and raw response projection': (['src/Resources/Advanced/AgentSessionWire.blood', 'tests/Advanced/PinnedAgentSessionStateTests.blood', 'tests/Advanced/PinnedAgentSessionStateFixture.blood'], 'std.json.Value.parse std.json.Value.get_view std.json.object std.json.ObjectBuilder.push std.json.ObjectBuilder.finish std.json.decode http.ClientStubCtrl.requests http.ClientStubCtrl.open_body_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Advanced actual token continuation and empty page policies': (['src/Resources/Advanced/Pagination.blood', 'src/Core/PageInfo.blood', 'tests/Advanced/PinnedAgentTokenPageTests.blood'], 'std.json.Value.parse std.json.Value.get_view std.Map.lookup std.Vec.push http.ClientStubCtrl.requests http.ClientStubCtrl.request_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Usage cost family preflight and exact vault metadata query': (['src/Resources/Advanced/UsageCostsQuery.blood', 'src/Models/Advanced/OrganizationUsage.blood', 'tests/Advanced/PinnedUsageAndVaultQueriesTests.blood'], 'std.buf.len std.json.encode std.json.Value.parse std.json.Value.get_view http.ClientStubCtrl.request_count http.ClientStubCtrl.requests std.tasks.PoolTasks std.tasks.for_n_bounded'), 'File processing terminal and bounded monotonic wait': (['src/Resources/MediaManagedPolling.blood', 'tests/PinnedFileProcessingTests.blood', 'tests/MediaManagedPollingTests.blood'], 'std.sys.Clock.sleep std.sim.ClockCtrl.peek_ns std.sim.ClockCtrl.sleeps std.tasks.CancelSource.new std.tasks.CancelSource.share std.tasks.CancelSource.token std.tasks.CancelSource.close std.tasks.CancelToken.is_cancelled http.ClientStubCtrl.open_body_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Explicit registered Agent stream immutable receipts': (['src/Resources/Advanced/AgentRegisteredFunctionStream.blood', 'src/Resources/Advanced/AgentExplicitToolInvocation.blood', 'src/Resources/Advanced/AgentFunctionTools.blood', 'src/Resources/ResponseTypedContextMatching.blood', 'tests/Advanced/PinnedAgentRegisteredFunctionTests.blood', 'tests/Advanced/PinnedAgentRegisteredFunctionFixture.blood'], 'std.json.encode std.json.Value.parse std.json.Value.get_view std.json.Value.len std.buf.get std.crypto.sha256 std.enc.hex_str std.Map.lookup std.Map.insert std.Vec.reverse std.Vec.pop std.tasks.scope_cancelled std.tasks.CancelToken.is_cancelled std.sys.Clock.sleep std.time.nanos http.ClientStubCtrl.set_default_reply http.ClientStubCtrl.clear_routes http.ClientStubCtrl.requests http.ClientStubCtrl.open_body_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Pure bounded URI template interpolation and dot guard': (['src/Core/PathTemplate.blood', 'tests/PinnedPathTemplateTests.blood', 'tests/PinnedPathTemplateFixture.blood'], 'std.bytes.Bytes.new std.bytes.Bytes.push_byte std.bytes.Bytes.len std.bytes.Bytes.to_str std.text.ascii_lower_str std.Map.lookup std.Map.len std.json.Value.encode'), 'Request-owned provider HTTP and trusted socket concurrent authorization': (['src/Resources/Advanced/ProviderSocket.blood', 'src/Core/SdkProvider.blood', 'src/Resources/Advanced/SocketAdapter.blood', 'tests/Advanced/PinnedProviderSocketIsolationTests.blood', 'tools/Fixtures/ExternalParityV29.blood.in'], 'std.sync.Shared.new_mutex std.sync.Shared.share std.sync.Shared.with_mutex std.sync.Shared.release_mutex std.sys.Clock.Live std.sys.Clock.sleep http.Client.open http.ClientStubCtrl.requests http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count http.ClientHeaders.get std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Pinned append and indexed delta exact cases': (['src/Resources/Advanced/AssistantDelta.blood', 'tests/Advanced/PinnedStreamingDeltaSemanticsTests.blood'], 'std.json.Value.parse std.json.Value.get_view std.json.Value.encode std.Map.new std.Map.lookup std.Map.insert std.num.parse_u64 std.Vec.push std.buf.get')})

# Pinned v0.30 behavior source scopes, retained previous runtime definitions.
Groups.update({'Lazy Conversation item cursor exact follow-up': (['tests/PinnedConversationLazyCursorTests.blood', 'tools/Fixtures/ExternalParityV30.blood.in'], 'http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count http.StubRoute.text std.tasks.for_n_bounded std.tasks.PoolTasks'), 'Bounded rich Responses WebSocket inert indexed progress': (['src/Resources/ResponseWsAccumulator.blood', 'tests/PinnedRichProgressTests.blood', 'tests/PinnedRichToolIdentityTests.blood', 'tools/Fixtures/ExternalParityV30.blood.in'], 'std.Map.new std.Map.lookup std.Map.insert std.Set.new std.Set.contains std.Set.insert_str_view std.Vec.push std.Vec.sort_by std.json.Value std.json.Value.parse std.json.Value.encode std.json.Value.get_view std.json.Value.as_str std.json.Value.is_array std.json.Value.len std.json.object std.json.ObjectBuilder.push std.json.ObjectBuilder.finish std.num.parse_u64 std.bytes.of_str'), 'Usage and Admin key/subagent checked raw response shapes': (['tests/Advanced/PinnedUsageWireTests.blood', 'tests/Advanced/PinnedUsageWireFixture.blood'], 'http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.clear_routes http.ClientStubCtrl.add_route http.ClientStubCtrl.open_body_count http.StubRoute.text std.json.Value.get_view std.json.Value.at_view std.json.Value.len std.tasks.for_n_bounded std.tasks.PoolTasks'), 'Explicit Agent error and spend source event boundaries': (['tests/Advanced/PinnedAgentErrorEventTests.blood', 'tests/Advanced/PinnedAgentSpendControlTests.blood'], 'http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.open_body_count http.StubRoute.ok http.StubRoute.text http.ClientHeaders.new http.ClientHeaders.set std.sync.Shared.new_mutex std.sync.Shared.share std.sync.Shared.with_mutex std.sync.Shared.release_mutex std.json.decode std.json.Value.parse std.tasks.for_n_bounded std.tasks.PoolTasks'), 'Computed per-Agent message output text': (['src/Resources/Advanced/AgentMessageText.blood', 'tests/Advanced/PinnedAgentMessageTextTests.blood', 'tools/Fixtures/ExternalParityV30.blood.in'], 'std.json.encode std.json.decode std.json.Value.parse std.json.Value.get_view std.Vec.push'), 'Typed request ordered routing without generic raw rewrite': (['src/Core/TypedRoutingBody.blood', 'src/Resources/ChatStructuredParsing.blood', 'src/Resources/ResponseTypedRequestPlans.blood', 'tests/PinnedTypedRoutingBodyTests.blood', 'tools/Fixtures/ExternalParityV30.blood.in'], 'std.Set.new std.Set.insert_str_view std.json.object std.json.ObjectBuilder.push std.json.ObjectBuilder.finish std.json.Value.encode std.json.Value.parse std.json.Value.get std.json.Value.get_view std.json.Value.at_view std.json.Value.as_bool std.json.Value.as_str std.json.decode http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.open_body_count std.tasks.for_n_bounded std.tasks.PoolTasks'), 'Checked Decisions exact nullable prompt-cache replay': (['src/Resources/Advanced/DecisionWireReplay.blood', 'tests/Advanced/PinnedDecisionCacheTests.blood', 'tests/Advanced/PinnedDecisionCacheFixture.blood', 'tools/Fixtures/ExternalParityV30.blood.in'], 'std.json.Value.parse std.json.Value.get std.json.encode std.json.decode std.bytes.of_str http.Client.Stub http.ClientStubCtrl.requests http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count http.StubRoute.text std.tasks.for_n_bounded std.tasks.PoolTasks')})

Groups.update({'Terminal literal escaped percent and nested path refusal': (['src/Core/Core.blood', 'tests/Advanced/PinnedSafetyCaseTests.blood', 'tests/CoreTests.blood', 'tools/Fixtures/ExternalParityV31.blood.in'], 'std.bytes.Bytes.new std.bytes.Bytes.push_byte std.bytes.Bytes.to_str http.Client http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count'), 'Vault credential redacted display and exact wire': (['src/Resources/Advanced/VaultCredentialRedaction.blood', 'tests/Advanced/PinnedEnvironmentCredentialsTests.blood', 'tests/Advanced/PinnedCredentialWireFixture.blood', 'tools/Fixtures/ExternalParityV31.blood.in'], 'std.Show std.json.Value.parse std.json.decode std.json.encode http.Client http.ClientStubCtrl.requests std.sync.Shared.new_mutex std.sync.Shared.with_mutex std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Owned raw stream legacy event projection and result preservation': (['src/Resources/SdkStreamProjection.blood', 'tests/PinnedStreamModesTests.blood', 'tools/Fixtures/ExternalParityV31.blood.in'], 'std.json.Value.is_null std.json.Value.as_bool std.json.Value.is_array std.json.Value.is_object std.json.Value.as_f64 std.json.Value.get_view std.json.ObjectBuilder.finish std.json.object http.Client.read_body http.Client.close_body_quiet http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.tasks.Tasks std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Foreground runner owned typed text outputs and admitted compaction hints': (['src/Resources/ResponseFunctionRunner.blood', 'tests/PinnedRunnerOwnedOutputTests.blood', 'tools/Fixtures/ExternalParityV31.blood.in'], 'std.buf.new std.buf.push std.json.object std.json.ObjectBuilder.finish std.json.Value.as_i64 std.json.encode std.json.decode http.Client http.ClientStubCtrl.requests'), 'Explicit caller-owned native PCM and WAV synthesis': (['src/Resources/PcmCapture.blood', 'tests/PinnedPcmCaptureTests.blood', 'tools/Fixtures/ExternalParityV31.blood.in'], 'std.mem.replace std.bytes.of_str std.f64.is_finite std.tasks.for_n_bounded std.tasks.PoolTasks'), 'Locked native gzip and deflate decoding and owned failure close': (['tests/PinnedCompressedResponseTests.blood'], 'http.Client.Decompress std.compress.gzip.compress std.compress.deflate.deflate_zlib http.Client.read_body http.Client.close_body_quiet http.ClientHeaders.set http.ClientStubCtrl.open_body_count'), 'Realtime encoded offer content type ownership and explicit retry': (['src/Resources/Advanced/RealtimeEncodedHeaders.blood', 'tests/Advanced/PinnedRealtimeOfferRetryTests.blood', 'tools/Fixtures/ExternalParityV31.blood.in'], 'http.is_valid_header std.text.ascii_lower_str http.Client http.ClientHeaders.set http.ClientStubCtrl.requests std.sys.Clock std.tasks.PoolTasks'), 'Pinned compaction triggers SVG tools and structured query wire': (['tests/PinnedCompactionTriggerTests.blood', 'tests/PinnedSvgAndToolConstructorTests.blood', 'tests/PinnedNativeHttpAdapterCases.blood'], 'std.json.Value.parse std.json.Value.get std.json.decode std.json.encode http.Client http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.tasks.PoolTasks std.tasks.for_n_bounded'), 'Exact Agent environment and sideband event transport': (['tests/Advanced/PinnedEnvironmentEventsTests.blood', 'tests/Advanced/PinnedAgentStoreToolTests.blood', 'tests/Advanced/PinnedSidebandEventTests.blood', 'tests/Advanced/PinnedRealtimeReferenceInputsTests.blood'], 'std.json.Value.parse std.json.Value.get_view std.json.decode std.json.encode http.WsMessage http.ClientStubCtrl.open_body_count std.tasks.for_n_bounded std.tasks.PoolTasks')})

# v0.32 exact source scopes; preserve all previous compiler symbol definitions.
Groups.update({'Explicit visible compatible sparse response snapshot projection and bounded ownership': (['src/Resources/ResponseVisibleSnapshot.blood', 'tests/PinnedNullOutputSupport.blood', 'tests/PinnedNullOutputCases.blood', 'tools/Fixtures/ExternalParityV32.blood.in'], 'http.OpenedResponse http.OpenedResponse.is_ok http.OpenedResponse.header http.OpenedResponse.into_parts http.Client.close_body_quiet http.SseEvent http.Client.Stub http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count std.Map.new std.Map.lookup std.Map.insert std.json.Value.is_null std.json.Value.as_str std.json.encode std.tasks.scope_cancelled std.tasks.CancelSource.new std.tasks.CancelSource.cancel std.tasks.CancelSource.token std.tasks.CancelSource.close std.tasks.for_n_bounded std.tasks.PoolTasks'), 'Explicit provider-completed read history admission and replay': (['src/Resources/ResponseRunnerHostedRead.blood', 'src/Resources/ResponseFunctionRunner.blood', 'tests/PinnedHostedReadSupport.blood', 'tests/PinnedHostedReadCases.blood'], 'std.json.Value.as_i64 std.json.Value.as_f64 std.json.Value.as_bool std.json.Value.as_str std.json.Value.is_null std.json.Value.is_array std.json.Value.is_object std.f64.is_finite std.Set.new std.Set.insert_str_view std.json.encode std.json.decode std.tasks.for_n_bounded std.tasks.PoolTasks http.ClientStubCtrl.request_count http.ClientStubCtrl.open_body_count'), 'Compaction progress exact SSE snapshot and trusted binary socket': (['tests/PinnedCompactionProgressTests.blood'], 'http.WsMessage http.SseEvent http.Client.Stub http.StubRoute.ok http.ClientHeaders.set std.sync.Shared.new_mutex std.sync.Shared.with_mutex std.bytes.of_str std.json.encode std.json.decode std.tasks.for_n_bounded std.tasks.PoolTasks')})

def collect(compiler, sdk):
    symbols=sorted({n for _, (_, group) in Groups.items() for n in group.split()})
    res=subprocess.run([compiler, "--json", "show", "--sig", *symbols], cwd=sdk, capture_output=True, text=True)
    try:
        report=json.loads(res.stdout)
    except (ValueError, OSError) as e:
        raise SystemExit("Blood could not describe this checkout; run blood check first.") from e
    found={x["name"]: {"signature":" ".join(x["text"].split()), "definitionHash":x["hash"]} for x in report.get("items", [])}
    version=subprocess.check_output([compiler, "-V"], cwd=sdk, text=True).strip()
    return {"format":1,"compiler":version,"symbols":{n:found.get(n) for n in symbols},
            "areas":{name:{"files":paths,"symbols":syms.split()} for name,(paths,syms) in Groups.items()}}
def compare(before, after):
    changes=[]
    for name in sorted(before['symbols'].keys() | after['symbols'].keys()):
        old=before['symbols'].get(name);new=after['symbols'].get(name)
        if old==new: continue
        if old is None: tag='newly resolved'
        elif new is None: tag='removed or unresolvable'
        elif old['signature']!=new['signature']:tag='signature changed'
        else:tag='definition changed (signature unchanged)'
        areas={g for matrix in (before,after) for g,x in matrix['areas'].items() if name in x['symbols']}
        files=sorted({p for matrix in (before,after) for g,x in matrix['areas'].items() if g in areas for p in x['files']})
        changes.append({"symbol":name,"change":tag,"before":old,"after":new,"areas":sorted(areas),"review":files})
    return changes
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blood",default="blood")
    parser.add_argument("--sdk",type=Path,default=Path(__file__).resolve().parents[2])
    parser.add_argument("--baseline",type=Path,default=Path(__file__).with_name("RuntimeBaseline.json"))
    parser.add_argument("--capture",type=Path,help="Write a new candidate baseline; existing files are never overwritten")
    parser.add_argument("--json",action="store_true",help="Output machine-readable changes")
    args=parser.parse_args()
    actual=collect(args.blood,args.sdk.resolve())
    if args.capture:
        missing = [n for n, definition in actual["symbols"].items() if definition is None]
        if missing:
            raise SystemExit("Do not capture unresolved symbols: " + ", ".join(missing))
        with args.capture.open("x",encoding="utf-8") as f:
            json.dump(actual,f,indent=2,ensure_ascii=False); f.write("\n")
        print(f"Captured {len(actual['symbols'])} symbols for {actual['compiler']}")
        return
    base=json.loads(args.baseline.read_text())
    changes=compare(base,actual)
    if args.json:
        print(json.dumps({"baselineCompiler":base["compiler"],"candidateCompiler":actual["compiler"],"changes":changes},indent=2))
    else:
        print(f"{base['compiler']} -> {actual['compiler']}: {len(changes)} change(s), {len(actual['symbols'])} symbols checked")
        for row in changes:
            print(row["symbol"]+": "+row["change"]+"; review "+", ".join(row["review"]))
    if changes: raise SystemExit(1)
if __name__=="__main__":
    main()
