# Voice sample overload and optional discriminator

`PrepareCreateVoiceSample(name, consent, file)` and `CreateVoiceSample(config, name, consent, file)` support the pinned Python audio-sample overload's omitted `type` field; the provider's documented default is audio_sample. Set `includeType: true` (or the fourth respectively fifth positional argument) to send the explicit `audio_sample` field. The existing `PrepareCreateVoice` / `CreateVoice` `.AudioSample` source continues to send that explicit discriminator. Prompt-based voice creation still uses its own required prompt type.

The file is an explicit `MediaFile` with bounded bytes and separately validated metadata; it is never inferred from a plain text path argument. See [MediaInputs.md](MediaInputs.md) and [MediaRequests.md](MediaRequests.md). The offline wire fixture confirms omission, explicit type, and identical legacy explicit-type multipart bytes. No voice generation or provider calls are performed by these tests.
