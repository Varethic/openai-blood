# Audio

- `CreateTranscription` and `CreateTranslation` accept a `MediaFile` and typed options. Their return variants reflect `response_format`: JSON, verbose JSON, or plain text (including SRT/VTT). Transcription additionally supports diarized JSON, word/segment timestamps, speaker labels and usage.
- `StreamTranscription` accepts a callback for incremental deltas, speaker segments and completion. It closes on success, malformed/truncated input or cancellation. The input file is still buffered in memory.
- `CreateSpeech` returns exact binary response bytes. `OpenSpeech` returns the unbuffered body handle, including SSE-formatted bytes when requested; consume it with `http.Client.read_body` and always close the handle. `BuiltinSpeechVoice("alloy")` and `CustomSpeechVoice("voice-id")` support both upstream voice encodings.
- `CreateVoice` supports prompt-based generation and audio samples. A sample requires an existing consent identifier. `DeleteVoice` does not delete a consent recording. `CreateVoiceConsent`, `RetrieveVoiceConsent`, `UpdateVoiceConsent`, `ListVoiceConsents` and `DeleteVoiceConsent` cover the consent resource. Only submit recordings with permission. Supply a cursor to retrieve subsequent list pages.

The audio test suite uses only synthetic data and an HTTP stub. It checks wire fields, structured response variants, embedded binary bytes, split SSE, content negotiation and body ownership. Run `blood test tests/MediaAudioTests.blood`. No live provider has been queried by these tests.
