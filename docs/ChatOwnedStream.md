# Configured owned Chat SSE visit and typed read-fault receipts

Source-pinned `tests/test_streaming.py::test_request_errors_are_wrapped`: after
HTTP 200, transport faults before or after the exact first `hello` chunk must
not trigger another request even with retries available. The new opted-in
`AdvancedEventReaderOptions.detailedReadErrors` preserves typed timeout phase
and cancellation, while non-timeout protocol/decode/TLS/body failures remain a
redacted transport category. Old reader defaults remain generic.

`VisitConfiguredOwnedChatStream` uses actual configured `SdkClient.Open` for
initial admission/retries, but never reopens an accepted HTTP body. The owned
visitor closes exactly once on DONE, early stop or read/parse failure and
returns typed failure and delivered count. A bounded explicit inspection
record preserves the prepared JSON body and a small header allowlist, never
Authorization, URL, arbitrary headers or transport exception details.
Automatic display is redacted. The inspection is the prepared request rather
than a claimed record of every retry attempt; it may contain caller text in
the explicit body accessor. No Python exception object identity or live TLS
claim. The synthetic fixture covers timeout, protocol, decode, TLS and EOF
before and after the pinned exact SSE chunk, direct and native task.

Two exact fresh offline native fixtures passed, including every pinned
error category before/after the first event, direct/native-task and
terminal/caller-stop ownership. Check and lint passed.
