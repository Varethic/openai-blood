# Generic prepared pagination and explicit continuation

`PreparedRequest<T>.WithPageInfo(config, info)` accepts a tagged continuation:
`.Params` merges query overrides while preserving other filters and defaults;
`.JsonBody` merges object fields through the existing validated prepared-body
options; `.Url` merges decoded/re-escaped URL query pairs and replaces the
relative path. Absolute continuation URLs must have the same HTTPS scheme,
canonical host and port and the same exact configured base-path prefix. Reject
userinfo, fragments, traversal, backslashes, malformed encodings, or a different
origin/prefix before sending. The original plan is immutable. Repeated query
values, empty values and form `+` spaces are preserved in logical form.

`NextSdkPageInfo(raw, protocol)` follows the pinned ordinary Cursor (`data[-1].id`
→ `after`), ConversationCursor (`last_id` → `after`), NextCursor (`next` →
`after`) and Token (`next` → `page`) rules. An explicit `has_more=false` or
missing/empty cursor terminates. Token pages with explicit `has_more=true` may
advance even if `data` is empty, as in the pinned upstream code. Unpaged results
stop. NextUrl is an explicit custom continuation convention rather than a claim
that every upstream endpoint returns a URL. Non-object/malformed field types are
rejected.

Create a `SdkPageCursor<T>` with a credential-free prepared page operation,
configuration, protocol, and a bounded `maxPages` (1–10,000, default 1,000). No
request is sent on construction. `Next(config)` lazily dispatches one page with
the supplied HTTP effect; `NextWithClient(client)` uses the configured SDK
client and bounded retry/default behavior. Returned `SdkPageResult<T>` contains
the native value, raw logical JSON and safe response metadata. Explicit raw
access can contain sensitive application data; never log it casually.

The cursor is bound to the exact selected origin and base path; credentials are
not stored in the cursor. It hashes accepted request URLs/JSON body content for
cycle detection, rather than retaining them in the seen set. A repeated or
unsafe continuation returns the successfully received current page with an
explicit `RepeatedCursor` or `InvalidContinuation` stop reason and **no further
request**. At `PageLimit`, the current page and safe pending plan are retained;
call `IncreaseLimit` deliberately to resume. A failed dispatch/decode preserves
the prior cursor state. `Stop` discards pending work. This provides explicit
bounded native page iteration rather than Python's unbounded implicit iteration.
Family-specific typed item iterators remain available.
