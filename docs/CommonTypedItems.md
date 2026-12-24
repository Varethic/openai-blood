# Common typed cursor items

`CommonTypedCursorPager<T>.Items()` consumes an existing typed pager (including
its original prepared route, filters, headers, query and timeout) and yields
`CommonTypedCursorItems<T>`. The convenience constructors
`ListTypedChatCompletionItems(params)` and
`ListTypedChatCompletionMessageItems(id, params)` use the strict Chat request
and response models. They do not make a request until a row is needed.

```blood
let items = ListTypedChatCompletionItems(params)?
loop {
    let .Some(completion) = items.NextCompletion(config)? else { break }
    let _ = completion
}
```

`NextMessage(config)` is the corresponding typed stored-message operation.
Generic `Next(config, getId)` supports other compatible cursor pages with an
explicit function selecting the final item ID. It follows the existing page
cursor semantics, including `has_more: false`, absent `has_more`, an empty
page, and repeated cursor rejection. It yields each pending row in source order
and does not prefetch the next page. An item cursor owns unread rows from its
current page; construct a fresh cursor to start over.

`Take(config, limit, getId, stopped)` returns a `CommonTypedItemBatch<T>` with
at most `limit` rows. A cancellation predicate is evaluated before each row
and before every new fetch; `cancelled` and `error` report the stop condition
without discarding already returned rows. Cancellation is cooperative and does
not interrupt an already-dispatched HTTP call. `exhausted` becomes true only
after actual exhaustion has been observed; returning exactly `limit` records
does not trigger another request just to determine it. A zero limit performs
no HTTP call. A later transient failure may be retried by calling `Next` again
with the same cursor; no failed page is silently skipped. A repeated cursor
is a protocol failure and should not be retried blindly.

These are native, explicit-ownership adapters for the pinned Python's lazy
cursor iteration; Python generator, `async for`, and event-loop identity are
not claimed. All tests use offline HTTP fixtures.
