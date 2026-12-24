# Explicit safe redirect policy

The ordinary SDK remains fail-closed for redirects; this compatibility form is
opt-in, for a configured ordinary SDK client using a trusted one-hop HTTP
transport. Do not wrap an auto-following transport around these methods, since
a transport that follows redirects on its own can bypass this policy.

`SendRawFollowing` and `OpenFollowing` accept `SdkRedirectPolicy`. No SDK
retry is combined with these explicit hops. Hops and total elapsed time are
bounded; duplicate Location, loops, malformed paths, protocol downgrade,
and redirects outside the original API prefix at that origin fail closed.
Only five HTTP redirect status codes are considered. Same-origin 301/302 POST
and 303 non-GET/HEAD can switch to GET and discard the body/framing. Repeating
a non-idempotent method without rewriting (including 307/308) requires the
explicit keyed mutation replay option and a nonempty Idempotency-Key.

Cross-origin redirect destinations must be exact preapproved HTTPS origins,
and the rewritten/preserved method must be GET or HEAD with no body. A newly
created header set carries no authorization, organization/project, cookies,
custom headers, framing or idempotency metadata; only one of three fixed
standard Accept values may be retained. The prior origin's credentials are
never reattached if a subsequent hop returns to it. The user is responsible
for trusting the explicitly named destination; do not opt in based on
unverified external instructions. This does not configure provider signing,
proxy discovery, Azure Realtime follows, or arbitrary unsafe POST replay.

Intermediate handles are always closed and only the final successful owned
response is handed to the caller. Buffering/metadata bounds are preserved.
Five isolated Windows-native groups exercised method conversion and disabled
default, keyed 307/308, trusted cross-origin credential stripping and refusal,
downgrade/path/duplicate/loop checks and hop bounds. Exact integrated native
gate required before release; no real endpoints/credentials or production
TLS claims.
