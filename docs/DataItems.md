# Iterating individual data and job records

Start with one of the eleven typed [data pagers](DataPagination.md), then call `.Items()` to move it into item mode. Construction performs no I/O. The iterator fetches the next page only when there are no buffered items; it does not prefetch if you stop at a limit or break out early.

```blood
let items = openai.PaginateBatches(openai.ListBatchesQuery { limit: .Some(50) }).Items()
loop {
    let candidate = items.Next(config)?
    if candidate is .Some(batch) {
        let id = batch.id
    } else { break }
}
```

Use `.Take(config, limit)` to request **at most** that many more records. Its `DataItemChunk<T>` returns the items, an optional fetch error, a cancellation flag, and whether the end has been observed. If a later page fails, items already read stay in the chunk rather than disappearing. You may retry the same cursor after a transient HTTP failure. A repeated continuation fails and seals the underlying pager. `Take(config, 0)` never fetches. When a requested limit lands exactly at a page boundary, `exhausted` can still be false: the iterator never fetches an extra page just to set the flag.

For cooperative cancellation, use `.NextCancellable(config, token)` or `.TakeCancellable(config, limit, token)`. These methods check the Blood task token before consuming each next item, even when it is already buffered. A cancelled single fetch raises `std.tasks.Cancelled`; a cancelled bounded read returns its partial items with `cancelled: true`. A request already sent is allowed to finish. Pass an active token to continue without dropping the unread records.

The iterator retains only one decoded page's unread items plus the underlying pager's cursor history. It keeps no credentials. Unlike Python's magic iteration protocol, Blood's pure iterator trait cannot itself perform HTTP: these explicit methods name the capability they require. All eleven pagers are exercised with two-page offline fixtures, including header-cursor and last-item-cursor variants.
