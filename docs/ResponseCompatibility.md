# Nullable and loose Responses projection

The strict API methods and generated strict wire models continue to enforce
their published response contract. Call `CreateCompatibleResponse` only when
the caller wants a loose response projection. It uses the normal vetted
stable/beta request builder, validates a JSON object response, and preserves
the original logical JSON in `CompatibleResponse.raw`.

The separate `projected` representation supplies a missing response object
marker, normalizes missing/null output to an empty array, and normalizes
missing/null message content to an empty content array. Other output items and
unknown members are retained. An explicitly wrong object marker, nonarray
output/content, or nonstring populated text remains invalid. The
`GetOutputText` property concatenates output_text strings and skips missing,
null or empty text, without changing raw wire data. `ParseAs<T>` still
requires an explicit Blood JSON codec for final structured content.

`CollectCompatibleResponseSnapshot` is the opt-in equivalent for a full
created-to-terminal SSE stream. It supplies the existing strict snapshot state
with a normalized copy of a lifecycle response or message, and delivers the
unmodified event separately to the callback. Missing/null terminal output
remains distinct from [] so the normal snapshot recovery rules apply.
Response identity, source order, limits, completion rules and handle ownership
remain checked by the existing collector; no request retry or live
authentication is added.

The native fixture exercises all six pinned nullable-output-text variants,
the standalone null-output and null-message-content projections, and the
explicit null-message-content SSE flow, both direct and through Blood's
structured native task pool. All cases run against local HTTP fixtures. This
is an explicit language-native projection, not permissive Python object
coercion, Pydantic reflection or verified live TLS.
