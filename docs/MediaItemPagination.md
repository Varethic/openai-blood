# Lazy media pagination and item iteration

Media list families expose typed factories on the shared SDK page cursor, without sending a request on construction.

| Resource | Factory | Continuation |
| --- | --- | --- |
| Files | `PaginateMediaFiles`, `PaginateExactMediaFiles` | final item ID |
| Videos | `PaginateMediaVideos`, `PaginateExactMediaVideos` | opaque response `last_id` |
| Voice consents | `PaginateMediaVoiceConsents`, `PaginateExactMediaVoiceConsents` | final item ID |

Factories accept the usual media filters and call options, returning `SdkPageCursor<DataPage<T>>`. Exact variants decode corresponding pinned DTOs. Each page retains raw JSON and safe HTTP metadata; repeated/invalid continuations stop without cross-origin redirects. The default 1,000-page allowance can be extended explicitly to at most 10,000.

```blood
let cursor = PaginateExactMediaFiles(config)?.MediaItems()
let firstTen = cursor.Take(config, 10)
let next = cursor.Next(config)?
```

`MediaItemCursor<T>` retains unread records from the current page, preserves wire order, and does not prefetch to fill a result bit. `Take` returns partial records plus any rich error; a failed page request remains available for explicit retry. `MayHaveNext` indicates buffered items or an eligible next page; such a page may still be empty. `StopReason` is More while buffered items remain, then the actual page stop reason. `IncreaseLimit` retains unread items and `Stop` discards them and seals the cursor.

`NextWithClient` and `TakeWithClient` use the configured client retry policy. `TakeCancellable` and `TakeCancellableWithClient` inspect the cancellation token and task scope before consuming items and after fetching a page. A successfully fetched page stays buffered if cancellation arrives before consumption, allowing an explicit resume. Actual in-flight HTTP interruption still depends on the transport.

Run `blood test tests/MediaItemPaginationTests.blood`. Offline fixtures verify effective options, opaque video continuation, page bounds, mid-page resume, partial failures/recovery, cancellation and cross-origin protection. See [MediaTransfer.md](MediaTransfer.md), [MediaPrepared.md](MediaPrepared.md). No credentials or open body handles are stored in the cursor.
