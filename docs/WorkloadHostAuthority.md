# Explicit X509 workload Host authority assertions

Pinned [test_x509_host_authority.py](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/test_x509_host_authority.py)
distinguishes mismatched effective Host configuration and safely normalized
matching values. The SDK continues to reject raw caller-supplied Host headers
on ordinary requests. Use `WorkloadHostAuthority` to explicitly assert
the expected authority instead; `SendX509WithAuthority` validates both optional
client and request assertions against the actual configured official X509
origin before consulting any credential provider or dispatching. Exact ASCII
case and the matching explicit :443 are accepted. These values are not
forwarded: the transport derives Host from its destination URL. Conflicting
client assertions are rejected even if a request supplies a matching value.

This is deliberately limited to already-confirmed global, US and EU mTLS
origins and the native caller-owned credential/transport capability. It does
not validate a certificate or enable custom origin, downstream request hook,
arbitrary SNI, redirect, duplicate Host or Python HTTP client mutation. The
source assertions involving post-auth HTTP hooks and duplicate raw Host
injection require separate evidence and are not claimed equivalent.
