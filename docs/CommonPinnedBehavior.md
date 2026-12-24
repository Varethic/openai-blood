# Common API behavior fixtures

Source reference: openai-python commit
[`3e432ed070623e8b2ea7e131d06b297ca0d36b73`](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73).

The reproducible Common resource inventory covers 96 upstream test
declarations across Chat Completions (including stored messages), Embeddings,
Moderations and Models. `tools/GenerateCommonBehaviorFixtures.py` verifies the
exact pinned archive SHA-256, reads calls and literal parameters by AST (without
importing/executing the Python SDK), deduplicates 24 unique argument cases and
emits 12 native fixture labels. The JSON inventory records each original test
definition and mode. It is a mapping, not a test-run certificate.

With an independently obtained copy of that pinned upstream archive:

```sh
python tools/GenerateCommonBehaviorFixtures.py --upstream-archive /path/to/openai-python-pinned.tar.gz --repo . --check
blood test -k PinnedCommonGenerated --engine native --all-reaching
blood test -k PinnedContentFilter --engine native --all-reaching
blood test -k PinnedEmbedding --engine native --all-reaching
blood test -k PinnedChatModeration --engine native --all-reaching
```

The fixtures use explicit local HTTP stubs and synthetic responses; they do not
call a real API, charge funds or require credentials. They compare the exact
upstream request arguments after JSON/query encoding, typed JSON response,
buffered body or owned streaming handle behavior, diagnostics where relevant,
and typed pre-network rejection of empty required path parameters. Native
structured tasks re-run the same portable behavior; Python coroutine,
httpx/aiohttp, class identity and automatic coercion behavior are not simulated.
The source's loose/strict/async parametrizations are distinct from Blood's
explicit typed/raw/open operations. General parity counts are reported
separately in [BehaviorParity.md](BehaviorParity.md).

## Schema-exact list and lazy embedding responses

The schema-exact Chat list methods forward integer limits, including zero, to
the provider rather than applying the older convenience methods' positive-limit
guard. Structured query merging replaces logical metadata roots: omitted
metadata retains defaults; explicit null, an empty object or a replacement map
retires inherited metadata members before query serialization. Legacy
convenience methods retain their stricter validation.

Use the same credential-free `TypedEmbeddingPlan` to parse a previously
buffered or opened response:

- `plan.ParseRawResponse(response)` parses the buffered response without
  sending a second request or altering its bytes.
- `plan.ParseOpenedResponse(move opened)` consumes and closes an owned HTTP
  body, including failure paths; the byte limit and detailed response errors
  remain explicit.
- Both honor the original request's omitted-vs-explicit encoding preference,
  even if extra JSON overrides the actual wire field later. Implicit base64
  vectors become numeric values, explicit encodings are not normalized.
  Malformed/nonfinite encoded vectors remain rejected by strict Blood codecs.

## Parsed Chat content-filter/length errors

Both non-streamed and parsed streamed failures retain a typed completion
whenever the accumulated response is representable by the strict final model.
For incomplete sibling choices or malformed tool/audio state the streamed
error continues to carry no strict completion; the SDK will not invent
finish reasons or fields to fabricate one. The typed error's display string
does not expose any retained response content. Moderation stream fixtures test
raw moderation updates, latest non-null accumulated moderation, final usage,
and ordered content events.
