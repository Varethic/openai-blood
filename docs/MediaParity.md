# Media compatibility map

Reference: [openai-python `api.md` at 3e432ed](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/api.md). The six groups below expose 48 named upstream response/model exports and 38 named operations (including four local orchestration helpers). All 34 single-HTTP operations also have prepared buffered/unbuffered wrappers. This is **media-specific offline coverage**, not a statement that the entire SDK or a live provider is equivalent.

## Files

| Pinned Python export | Blood equivalent |
| --- | --- |
| `FileContent` | `str` through `RetrieveFileContent`; `FileContent` returns untouched bytes with response metadata |
| `FileDeleted` | `FileDeleted` |
| `FileObject` | `FileObject` |
| `FilePurpose` | `KnownFilePurpose` (`.Wire()` for request arguments) |

## Uploads

| Pinned Python export | Blood equivalent |
| --- | --- |
| `Upload` | `Upload` |
| `UploadPart` | `UploadPart` |

## ContentProvenanceChecks

| Pinned Python export | Blood equivalent |
| --- | --- |
| `ContentProvenanceCheck` | `ContentProvenanceCheck` (permissive) or `MediaStrictProvenanceCheck` (`C2pa`/`SynthId`) |

## Images

| Pinned Python export | Blood equivalent |
| --- | --- |
| `Image` | `MediaImage` |
| `ImageEditCompletedEvent` | `MediaEditedImageEvent.Completed` |
| `ImageEditPartialImageEvent` | `MediaEditedImageEvent.Partial` |
| `ImageEditStreamEvent` | `MediaEditedImageEvent` |
| `ImageGenCompletedEvent` | `MediaGeneratedImageEvent.Completed` |
| `ImageGenPartialImageEvent` | `MediaGeneratedImageEvent.Partial` |
| `ImageGenStreamEvent` | `MediaGeneratedImageEvent` |
| `ImageModel` | `KnownImageModel` |
| `ImagesResponse` | `ImagesResponse` |

## Audio

| Pinned Python export | Blood equivalent |
| --- | --- |
| `AudioModel` | `KnownAudioModel` |
| `AudioResponseFormat` | `KnownAudioResponseFormat` |
| `Transcription` | `AudioTranscription` |
| `TranscriptionDiarized` | `AudioTranscriptionDiarized` |
| `TranscriptionDiarizedSegment` | `AudioDiarizedSegment` |
| `TranscriptionInclude` | `KnownTranscriptionInclude` |
| `TranscriptionLanguage` | `MediaAudioLanguage` |
| `TranscriptionSegment` | `AudioSegment` |
| `TranscriptionStreamEvent` | `MediaTranscriptionEvent` |
| `TranscriptionTextDeltaEvent` | `MediaTranscriptionEvent.Delta` |
| `TranscriptionTextDoneEvent` | `MediaTranscriptionEvent.Done` |
| `TranscriptionTextSegmentEvent` | `MediaTranscriptionEvent.Segment` |
| `TranscriptionVerbose` | `AudioTranscriptionVerbose` |
| `TranscriptionWord` | `AudioWord` |
| `TranscriptionCreateResponse` | `TranscriptionResult` (`Json`, `Verbose`, `Diarized`, `Text` variants) |
| `Translation` | `AudioTranslation` |
| `TranslationVerbose` | `AudioTranslationVerbose` |
| `TranslationCreateResponse` | `TranslationResult` |
| `SpeechModel` | `KnownSpeechModel` |
| `Voice` | `MediaVoice` |
| `VoiceDeleted` | `MediaDeleted` |
| `VoiceConsent` | `MediaVoiceConsent` |
| `VoiceConsentDeleted` | `MediaDeleted` (same wire layout as voice deletion) |

## Videos

| Pinned Python export | Blood equivalent |
| --- | --- |
| `ImageInputReferenceParam` | `VideoInputReference.FileId` / `.ImageUrl`; use `.File` for an attachment |
| `Video` | `VideoObject` |
| `VideoCreateError` | `MediaVideoError` (`.HeaderMap()` validates typed header values) |
| `VideoModel` | `KnownVideoModel` plus wire string for other provider values |
| `VideoSeconds` | `KnownVideoSeconds` |
| `VideoSize` | `KnownVideoSize` |
| `VideoDeleteResponse` | `VideoDeleted` |
| `VideoCreateCharacterResponse` | `VideoCharacter` |
| `VideoGetCharacterResponse` | `VideoCharacter` (same wire layout) |

## Choosing strict or permissive models

- `StreamGeneratedImageEvents`, `StreamEditedImageEvents` and `StreamTranscriptionEvents` decode tagged unions. Missing branch-specific data is an error (for example, image completion without token usage or an audio segment without speaker/start/end). The simpler streaming functions return wider records convenient for incremental migration.
- `PrepareEditImageSequence`, `EditImageSequence` and `StreamEditedImageSequence` retain Python's distinction between sending one scalar upload called `image` and sending a sequence whose single repeated field is called `image[]`. Both use the same endpoint.
- `Known…` enums preserve every literal in the pinned model/format/purpose aliases. Their JSON representation and `.Wire()` are the exact pinned spelling. Ordinary request fields also accept strings so a provider's newly released identifier need not wait for an SDK update.
- `EncodeAudioChunkingChoice` produces either the bare `auto` string or a structured `server_vad` object. `EncodeSpeechVoiceChoice` produces a public voice name or a custom voice ID object. `DecodeAudioUsage` distinguishes duration accounting from token accounting.
- Plain records intentionally ignore unknown response fields. Raw wrappers preserve the original bytes if an application needs unrecognized provider fields. Typed request options omit absent values; explicitly nullable JSON can be sent with `MediaCallOptions.extraBody`.

## Verification and release checks

Check [request/wrapper behavior](MediaRequests.md), [filesystem/pagination behavior](MediaTransfer.md), [Images](Images.md), [Audio](Audio.md), [Videos](Videos.md) and [Files](Files.md). `MediaLiteralTests` checks the pinned values; `MediaVariantTests` covers every tagged family and rejects missing/incorrect data; `MediaSequenceTests` checks scalar vs repeated image parts and typed response headers. On an upstream revision, compare the pinned API exports, request parameter fields, response types, and wrapper definitions, then rerun the offline tests. Windows native runtime and live provider behavior are not established by these tests.
