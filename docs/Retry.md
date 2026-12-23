# Opt-in retries

The usual SDK methods and [prepared requests](PreparedRequests.md) do **not** send another request after an error. Choose a retry method when reissuing the operation is appropriate. In this example, `GET` is safe to repeat:

```blood
let request = openai.PrepareGetBatch(batchId)?.AsPrepared()
let batch = request.SendWithRetry(config, openai.OpenAIRetryPolicy {
    maxRetries: 2,       // two retries after the first request
    maxElapsedMs: 20_000,
})?
```

`.SendWithRetry` returns typed JSON, `.SendRawWithRetry` returns a buffered successful response, and `.OpenWithRetry` yields an open, caller-owned body on success. All three use `PreparedFailure` and require `http.Client` and `std.sys.Clock`. They do not follow redirects. Use a provider without a second retry layer to keep this policy's attempt budget meaningful.

**What can be retried.** For eligible methods, 408, 409, 429 and 5xx statuses, and pre-response-head connect/DNS/transport/timeout failures are eligible. On an error status, the provider can veto via `x-should-retry: false` or request a retry via `true`. Neither bypasses the replay or budget checks. Certificate failures, cancellation, malformed requests, a bad success payload, a response over the byte cap, and a read failure after receiving a successful head are not retried. A rejected attempt's open body is closed **before** waiting. A successful stream is never restarted, so callers don't receive duplicate chunks.

**Replay safety.** By default POST and PATCH get one try even if the server asks for a retry. To replay a mutation, first confirm the provider deduplicates this operation by key; a key that the provider ignores cannot prevent duplicate side effects. Supply the *same* nonempty `Idempotency-Key` for the *same* logical request, and set `retryNonIdempotent: true`. With retries enabled, a missing key rejects the request before any I/O. The SDK does not invent a key, reuse one across independent operations, or retry a TRACE/CONNECT request.

**Time and attempts.** Defaults: two retries, 500 ms base delay, exponential growth capped at 8 s, jitter reducing each backoff by up to 25%, 120 s maximum server hint and 120 s total elapsed time. The policy caps retries at 20 and each time setting at one day; a zero elapsed budget is invalid. It caps each attempt's transport timeout to the remaining monotonic budget without loosening a stricter per-phase timeout. It won't send a new request when the next wait consumes the remaining time. Getting an open response ends the retry policy; code reading the successful stream controls its own subsequent reads and closes the handle.

**Server hints.** `Retry-After-Ms` takes precedence over `Retry-After`. Numeric fractional seconds/milliseconds round up to the next millisecond; zero means retry without a sleep. Standard HTTP dates are accepted using the wall clock. An excessive positive hint or a hint beyond the total budget stops retries rather than shortening the server's required wait. An unrecognized hint falls back to jittered exponential backoff. `jitter: false` disables jitter; an optional `jitterSeed` makes a test deterministic.

The pinned Python SDK also provides observer hooks, contextual budgets and customizable exception classes. This explicit Blood policy does not claim parity with those hooks or Python's default-retry behavior. Offline tests verify error classification, method and idempotency gating, attempts, monotonic deadlines, fractional/date/overflow hints, byte caps, exact final provider errors, and closure of discarded and interrupted bodies. No real provider calls or sleeps are used.
