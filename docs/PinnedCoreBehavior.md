# Pinned Core behavior cases

This is an explicit compatibility surface, not a change to existing safe
request, credential, or retry defaults. The behavioral source is the pinned
openai-python 3e432ed070623e8b2ea7e131d06b297ca0d36b73.

- StringifyPinnedQuery mirrors the pinned Querystring form output with repeated
  arrays and bracket-nested defaults, explicit dot, comma and index options,
  null omission and preserved empty strings. The existing structured request
  helper still defaults to bracket arrays and its strict component policy.
  ParsePinnedQueryArrayFormat provides a typed failure for unknown names.
- APIStatusError.ErrorDetailBody explicitly returns the logical inner error
  envelope (if present). The existing original response body and redacted
  error display are unchanged. Native fixtures exercise all six source
  numeric/string/zero/empty/null/omitted code cases, ordinary buffered and
  native structured task dispatch, raw JSON even with binary content type,
  and independent client copy defaults.
- OpenAIRetryPolicy.hintMode can explicitly select Pinned (default Safe remains
  unchanged). The pinned mode distinguishes valid excessive numeric overflow
  from nonfinite literals, handles source decimal/underscore/exponent/Unicode
  digit forms, millisecond versus second precedence, rejected hint fallback
  and three HTTP date spellings. A recognizable excessive date cannot become a
  shorter retry merely due to junk. A rejected millisecond hint requires a
  clean date or eligible fallback, and zero uses backoff where selected by the
  source behavior. All 48 source retry overflow parameter vectors are tested
  with a simulated clock in direct and structured native task flows where
  transport admits the headers. The one form-feed field-value vector is
  checked at the parser but rejected by Blood's HTTP header validator; this
  is an intentional safety boundary. Arbitrary Python float syntax,
  unrestricted Unicode/runtime and all live retry timing are not claimed.
  Existing bounded retry caps, idempotency, cancellation and no automatic
  replay of successful opened bodies remain in force.

The workload issuer tests separately cover an explicit trusted transport and
new bounded X.509 exchange policy; see [WorkloadIdentity](WorkloadIdentity.md).
Neither the fixture stubs nor the native task correspondence implement
Python object identity, runtime type reflection, interpreter event loops,
automatic external credentials or context-manager syntax.

Pinned tests: [query serialization](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/test_qs.py),
[client](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/test_client.py),
[retry overflow](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/test_retry_after_overflow.py),
[X.509 cached issuer](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/test_x509_workload_identity.py).
