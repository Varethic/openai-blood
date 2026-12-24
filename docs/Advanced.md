# Advanced resource bindings

This module maps the HTTP resource surface of `openai-python` at
[`3e432ed`](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73) to Blood functions.
See [the operation index](AdvancedOperations.json) for the exact Python method,
Blood function, HTTP method, path and request/result type for each binding.
Being in the index means there is an offline route test; it does not mean every
Python helper, union variant, event callback, or async mode is implemented.

## Pick the right client

All project-scoped operations use `SdkConfig`. Organization administration
operations that the upstream SDK authenticates with an organization admin key
instead require `AdminConfig { adminApiKey: ..., baseUrl: ... }`. Never pass
an admin key to a third-party provider, commit a key, or print request headers.
The SDK never silently reuses a project key as an admin key.

For example, to list containers, a caller supplies an authenticated HTTP
provider and a previously configured `cfg: openai.SdkConfig`:

```blood
let query = openai.ContainersListQuery { limit: .Some(10) }.ToQuery()?
let page = openai.ContainersList(cfg, query)?
for container in page.data { let _ = container.id }
```

REST requests enforce relative paths, encode path IDs, and use common Core
error handling. Lists also accept a `Vec<QueryParam>` if callers need query
parameters from a newer server. Request DTOs use Blood-style field names;
wire aliases retain the original JSON keys. For optional nullable inputs,
`.None` omits the field, `.Some(.None)` sends JSON null, and
`.Some(.Some(value))` supplies a value. Nested or heterogeneous schemas
represented as `std.json.Value` can carry any valid JSON shape. A received
typed top-level record is not a lossless representation of unknown extra fields.

## Uploads, events, and verification

- Skills accept one file or a list (wire names `files` and `files[]`).
  Container file creation accepts an existing file ID or an upload.
- Realtime call creation returns an SDP body as a raw HTTP response. A lone
  SDP offer uses `application/sdp`; a supplied session is encoded as a
  separately typed JSON part, not stringified a second time.
- `WebhooksVerifySignature` authenticates the original UTF-8 body with the
  signing secret (not an API key), honoring the timestamp window.
  `WebhookHeaders.FromHttp` reads the three case-insensitive HTTP headers.
  Use `WebhooksUnwrap` to verify before parsing. Its stable event envelope
  retains the nested `data` object; use the typed unwrap helper for per-event dispatch.
- `ConnectSocket` opens experimental WSS connections for Realtime,
  Translations, Live, Live sideband, or Live forks. Use `ReceiveSocketEvent`,
  `SendSocketEvent`, and always consume the linear connection with
  `CloseSocket` or `http.WsConn.abort`. The adapter uses Blood's native TLS
  and system trust roots, with no cleartext fallback. The request builder
  and event framing were checked offline; no live native TLS/WebSocket
  interoperability or automatic reconnection is claimed.
- The deprecated Assistants/Threads API is exposed for compatibility, not
  recommended for new projects; prefer Responses for new integrations.

## Verification

Tests in `tests/Advanced/` dispatch each indexed method against an in-memory
HTTP stub; none require an API key or actual service. Additional tests cover
webhook signature interoperability and timestamp bounds, optional/null
semantics, and offline WebSocket upgrade/event behavior.

## Prepared calls, pagination and streaming

Every operation has a corresponding `Prepare<Operation>` function in the index.
It performs no network I/O. On a prepared call, `.Raw()` returns status, headers
and buffered bytes; `.Open()` exposes a linear body handle; `.Decode<T>()` parses
a caller-specified JSON type. All modes share the very same request definition.
`WithQuery` appends query entries, `WithBodyFields` merges an object into a JSON
body (preserving explicit nulls), and `WithHeaders` is restricted to headers
allowed by Core. A prepared call contains credentials, so keep it in memory.

A paginated operation's `<Operation>Next` preserves existing filters, replaces
the correct token and returns `.None` at the end. Cursor-by-item, explicit
`last_id`, `next`-as-after, and `next`-as-page releases follow the upstream
pagination class. Repeated cursors are treated as invalid responses rather
than looping. For APIs returning an unpaginated list, no next helper is exposed.

Streaming overloads for Completions and applicable Agents/Assistants methods
set the JSON streaming option and request event-stream bytes. Events are decoded
incrementally; the callback can stop early. `.Done` denotes the explicit
`[DONE]` event, not an arbitrary EOF. `.EndOfStream` denotes actual EOF.
Raw streaming alternatives remain available even for unrecognized future events.

For WebSockets, `.Responses` uses `/responses` without a beta header, while the
deprecated `.BetaRealtime` route supplies `OpenAI-Beta: realtime=v1` automatically.
`ConnectSocketWithHeaders` accepts Core's validated header subset.

## Typed models and events

The [canonical model map](AdvancedModels.json) maps a Python type's full module
name to its Blood counterpart. In addition to the method-specific DTO, you can
use a canonical model directly with `Prepare<Operation>(...).Decode<T>()`.
For example, a retrieved admin API key's `owner` is a typed record rather than
an unstructured JSON value. Top-level DTOs reflect Python's distinction between
omitted, required-nullable and optional-nullable inputs.

The [variant map](AdvancedVariants.json) lists the discriminator and number of
known cases for each supported union or named string enum. `.Kind()` returns
a typed case or an unknown future case with the original string/JSON value.
A malformed *known* case fails rather than being presented as a valid typed
object. Non-discriminated heterogeneous unions retain their JSON value to avoid
guessing. Some wire discriminators and inline string literals remain strings,
not distinct Blood enums.

`WebhooksUnwrapTyped` verifies first and then returns one of 33 pinned webhook
event types (or an unknown future case). The [socket method map](AdvancedSocketMethods.json)
covers the 70 pinned named client-command helpers. Use `Build…Event` to construct
a command without I/O or `Send…Event` for the linear socket transport. Six
`Receive…SocketEvent` helpers decode the appropriate server-event union.

The deprecated Assistants API includes bounded polling helpers for create,
thread-create-and-run, and submit-tool-outputs. They stop on `requires_action`
without running any tool and report exhaustion distinctly. The server's
`openai-poll-after-ms` hint is honored up to the caller's maximum interval.

Agents file helpers accept explicit bytes or an explicit, bounded directory selection. A
preparation or staging failure retains IDs of any already-created remote files
for caller-managed cleanup. Turn artifact selection is scoped to session,
turn, and exact path; duplicate matches and an incomplete bounded scan fail
rather than selecting the wrong file.

## Updating the upstream mapping

With Python 3.10+ and the pinned GitHub source archive (or a clean checkout),
the following read-only check renders generated files in a temporary folder and
compares all bytes with this checkout. It does not install upstream Python,
contact any service, or modify the working SDK:

```console
python tools/Advanced/Regenerate.py --source /path/to/openai-python.tar.gz --check .
```

Use `--output /new/empty/directory` instead to inspect generated output.
The pin and archive SHA-256 are explicit in the script. A new upstream pin
requires deliberate review of the new archive digest, route changes, type
unions and behavioral fixtures before integration. Handwritten secure transport,
webhook verification and lifecycle helpers are outside regeneration.

## Agent file snapshots and event subscriptions

`SelectAgentDirectory(root, destination, include, limits)` previews an explicit
absolute POSIX directory as bounded byte snapshots without sending a request.
`BetaAgentsEnvironmentsFilesPrepareDirectory` performs that same selection,
then calls the Files API; all selection finishes before any upload. Keep the
returned file IDs for cleanup. On partial upload failure the error contains
already prepared IDs. The caller must wire filesystem and native OS services;
ordinary SDK consumers do not need them.

Patterns support literal components, `*`, `?` (one Unicode scalar), `**`
(recursive components), and POSIX bracket classes such as `[a-z]`, `[!ab]`
and `[[]` (a literal left bracket). Reversed ranges are rejected rather
than allowing an ambiguous malformed class to broaden file selection.
No absolute includes, dot/traversal
components, hidden entries, or common credential files. Selection
never crosses filesystem devices or reads symlinks, hardlinks or special files.
Directory/file/total-byte, recursion and entry limits fail closed. Matches are
deduplicated in lexical traversal order, independent of include order. Common
secret names are filtered, not a guarantee that arbitrary files contain no
secrets. Preview and review the selection before authorizing any upload.
For explicit source-path mappings, `SelectAgentLocalFiles` snapshots the
caller-named absolute POSIX paths without interpreting them as globs.
`BetaAgentsEnvironmentsFilesPreparePaths` uploads the full checked snapshot
and `BetaAgentsEnvironmentsFilesUploadPath` uploads and stages a single file.
These path helpers reject symlink ancestors and leaves, hidden/credential
leaf names, known credential and repository metadata ancestors, hardlinks
and special files, and enforce per-file and aggregate limits. Benign hidden
storage ancestors are allowed only because the full source path is explicit;
nothing is discovered below them. They intentionally do not follow system path aliases that may be
symlinks. Use the explicit bytes APIs for other platforms or an already
approved application-owned source. All upload batches reject duplicate
and parent/child destination conflicts and one shared Idempotency-Key
across multiple file uploads before any request.
The Linux descriptor tests can run outside the SDK, without API credentials:

```console
python tools/Advanced/VerifyDirectory.py --blood /absolute/path/to/blood
```

`BetaAgentsSessionsStream` accepts text or typed messages and an explicit
idempotency key. It requires an idle session and one writer, opens the SSE
subscription **before** posting input, ignores recent duplicate deliveries,
turns from subagents do not terminate the primary turn, and closes the local
body when the caller stops. All events, including tool calls, are delivered
to the callback; no tool code runs automatically. A dry stream or disconnection
before a terminal event returns an explicit error. Stopping locally does not
cancel the remote turn.

## Untagged choices and advanced request options

The [explicit choice inventory](AdvancedChoices.json) covers the 1,308 declared
alternatives across all 327 named untagged unions in this mapping. Use the
documented `As…` method when you know which branch you need. These methods
check the selected model and required literal tag fields, never guess between
overlapping object shapes. Nineteen explicit null arms have `AsNull()`;
three upstream `object` arms deliberately stay arbitrary JSON. Unknown JSON
remains available on the original wrapper.

Every advanced endpoint has a credential-free Core plan:
`Prepare<Operation>(...).Prepared<ExpectedType>()`. Use
`WithOptions(RequestOptions { ... })` to configure a per-call timeout,
maximum response size, query, headers or additional body fields. Dispatch
with `SendDetailed(config)` to retain typed status, request ID, or raw error body;
no token from the original config is stored in the new plan.

See [session and WebSocket lifecycle](AdvancedLifecycle.md) for explicit reconnect and final-answer helpers.

## Follow Blood runtime changes

The [runtime baseline](../tools/Advanced/RuntimeBaseline.json) records 132
compiler-resolved signatures and definition hashes from the pinned Blood
version and the SDK files that use them. After installing a candidate version
and checking the new local dependency lock, run:

```console
python tools/Advanced/CheckBloodRuntime.py --blood /path/to/candidate/blood --sdk .
```

The checker does not download or install anything. It distinguishes changed
signatures, changed implementations and disappearing symbols, lists files to
review and exits nonzero when changes need attention. Use `--json` for a
machine-readable report, or `--capture /new/path.json` to record a separate
candidate after review. The list maps advanced and shared Core, configuration, Azure, retry, tasks, media, data and AI stream/codec dependencies; it is not a complete Blood API inventory. Unchanged signatures and hashes do not replace tests of behavior.
