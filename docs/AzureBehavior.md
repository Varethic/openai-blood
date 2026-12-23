# Azure errors, retries, and concurrent requests

These APIs reuse the SDK's own `PreparedFailure`, `OpenAIRetryPolicy`, `ConcurrentRequestOptions` and `RequestOutcome<T>` types. They perform **no implicit retry** on ordinary sends. See also [Azure setup](Azure.md), [Azure media](AzureMedia.md) and [Azure Realtime](AzureRealtime.md).

| Need | Versioned Azure client |
| --- | --- |
| Typed JSON / buffered bytes with diagnostic errors | `SendDetailed` / `SendRawDetailed` |
| Open a successful body without buffering; inspect a failed response | `OpenDetailed` |
| Rotate credentials for one attempt | `AzureConnection.SendDetailedWithProvider`, `SendRawDetailedWithProvider`, `OpenDetailedWithProvider` |
| Opt into bounded retries with a **static** Azure credential | `AzureClient.SendWithRetry`, `SendRawWithRetry`, `OpenWithRetry` |
| Fresh Azure principal on each bounded transport attempt | `AzureConnection.SendRetryWithProvider`, `SendRawRetryWithProvider`, `OpenRetryWithProvider` |
| Bounded independent requests, results in input order | `RunAzureRequests`, `RunAzureRawRequests` |
| Concurrent requests using freshly resolved credentials | `RunAzureRequestsWithProvider`, `RunAzureRawRequestsWithProvider` |

```blood
let results = RunAzureRequestsWithProvider(connection, operations,
    ConcurrentRequestOptions { maxConcurrency: 3, stopAfterFailure: true })?
```

**Errors:** Transport, timeout, invalid response, byte-limit and HTTP status failures stay distinct. A status failure can expose its status, request ID (`x-request-id`), normalized kind and structured or binary server body. Treat server messages/bodies as untrusted and potentially private; safe display omits them. Typed JSON decode failures preserve exact fallback bytes. On failed, unbuffered opens, diagnostic capture is capped at the smaller of 64 KiB and the request's byte limit; if exceeded, you get a `ResponseTooLarge` failure. Failed handles are closed; the caller owns successful handles.

**Retries:** The same idempotency and backoff checks as the core apply. POST/PATCH replay is opt-in and requires an explicit idempotency key. Opened success is never replayed after the caller begins reading. Redirects are not followed by this adapter. Its underlying HTTP implementation must also use single-hop, certificate-verifying transport. Rotating retry methods validate the complete request, origin and replay policy before invoking the provider, then resolve a new Azure key/Entra credential for every permitted attempt. They do not retain prior authentication headers. A caller may explicitly set `refreshUnauthorized=true` for one additional 401 refresh opportunity under the same retry/replay/time budget; ordinary 401 responses do not trigger that behavior. A server `x-should-retry: false` prevents it. The provider call itself is not forcibly interruptible; if it returns after the deadline, no HTTP attempt is made.

**Concurrency/cancellation:** Each input receives one success, rich failure or reason it was not started. A pre-cancelled batch performs no outbound request and does not invoke credential providers. Pending slots stop on cancellation or, optionally, on the first failure. Already dispatched operations are joined, not forcibly aborted. This is native Blood structured concurrency rather than Python event-loop/awaitable callback compatibility.

**Media:** Ordinary media plans also support `SendMediaCallDetailed`, `ReadMediaCallDetailed<T>` and `OpenMediaCallDetailed`. Azure-converted media plans expose the same detailed and explicit retry methods as Azure clients, including rotating-provider variants. Binary successes remain binary; opened successes remain streaming.

Verified with synthetic keys, deterministic Blood tasks and HTTP/clock fixtures, not live service traffic.
