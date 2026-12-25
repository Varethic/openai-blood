# Explicit float-seconds timeout metadata

The pinned Python source test tests/test_httpx2.py::test_httpx2_native_timeouts_set_numeric_read_timeout_header
uses actual per-client and per-call read durations of 12.0/7.0 and 13.0/8.0
seconds and observes those exact decimal strings in X-Stainless-Read-Timeout.

Blood request timeout values are millisecond integers. The historical
SdkReadTimeoutHeaderFormat.Compact default preserves existing wire behavior.
A caller who needs the pinned floating-point lexical spelling selects
SdkClientOptions.readTimeoutHeaderFormat = .Some(.DecimalSeconds).
Integral durations then use one trailing decimal zero; fractional durations
retain their existing exact millisecond value without exponent conversion.
This affects only informational request metadata, not actual phase or retry
limits. Explicit caller headers, omitted metadata, disabled client headers and
zero read timeout still take precedence. No change to transport timeouts,
provider authentication, or security policy.
