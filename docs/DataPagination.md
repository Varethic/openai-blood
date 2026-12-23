# Paging through data resources

A list function such as `ListBatches` fetches one page. To traverse the same endpoint lazily, construct a pager and call `.NextPage(config)`. Constructing it performs no I/O. Each call returns one typed page, or `.None` once exhausted. Stop calling to stop making requests. The pager stores the query and cursor history, not credentials.

```blood
let pager = openai.PaginateBatches(openai.ListBatchesQuery { limit: .Some(50) })
loop {
    let next = pager.NextPage(config)?
    if next is .Some(page) {
        for item in page.data { /* use item.id, item.status, ... */ }
    } else { break }
}
```

Each constructor accepts the same path IDs and query as its list function; the query defaults to an empty options struct.

| Endpoint family | Constructor |
| --- | --- |
| Batches | `PaginateBatches` |
| Fine-tuning jobs, events, checkpoints | `PaginateFineTuningJobs`, `PaginateFineTuningJobEvents`, `PaginateFineTuningJobCheckpoints` |
| Fine-tuning checkpoint permissions | `PaginateCheckpointPermissions` |
| Evals, runs, output items | `PaginateEvals`, `PaginateEvalRuns`, `PaginateEvalOutputItems` |
| Vector stores, attached files, batch files | `PaginateVectorStores`, `PaginateVectorStoreFiles`, `PaginateVectorStoreFileBatchFiles` |

Query filters and page size are retained across requests. Most operations use the **last item's ID** as the next `after`; checkpoint permissions use the **response's `last_id`**. Empty pages, `has_more: false`, or a missing continuation end the traversal. A failed HTTP request does not advance the cursor; the caller may retry it. A repeated cursor fails with `SdkError.InvalidResponse` and seals the pager rather than fetching indefinitely. The seen-cursor set grows with pages, not items. Non-paginated endpoints such as vector-store search and file content do not issue artificial continuation requests.
