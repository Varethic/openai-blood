# Explicit audio response-format compatibility

`SelectAudioFormat` selects the pinned audio decoder for omitted, null,
recognized format, unexpected string, or explicit native NotGiven marker.
All supported transcription and translation variants retain distinct native
return projections. Unexpected values select the resource's ordinary JSON
projection and return an explicit redacted fallback notice. The notice exposes
the historical `openai.audio.transcriptions` logger name and warning message
only on deliberate access. No automatic logging, Python warning side effect or
arbitrary object string coercion. Existing strict convenience methods remain
unchanged and reject unsupported request formats.

Use `ParseSelectedAudioResponse` or `ParseSelectedOpenedAudioResponse` to
explicitly parse a successful prepared raw/owned response according to this
selection. Both preserve original HTTP metadata and bytes; opened parsing
consumes and closes the handle with finite bounds and does not dispatch again.
A fallback projection does not silently rewrite a caller's requested wire
format or bypass provider validation. Translation route deprecation remains
explicit metadata as before.

The source-pinned native fixture matrix compares all thirteen supported formats,
normal/raw/owned-open parsing, exact multipart response_format presence, typed
results and direct/native task invocation. It also checks five unexpected
selector cases and the exact transcript delta followed by `[DONE]`.
This is not Python Pydantic dynamic type identity or automatic logging/warnings.
