# Explicit omission of inherited defaults

`RequestOptions.omitDefaultHeaders` and `omitDefaultQuery` remove selected
defaults from `SdkConfig` for this prepared call only. Header names are
case-insensitive and restricted to the existing safe override allowlist;
query names are case-sensitive. Repeated chained `WithOptions` omissions
accumulate and do not mutate the original call or config.

Required transport/credential headers, explicit organization/project fields,
operation-specific header values and explicit query values remain in effect.
For example, omitting a default Accept value restores the SDK's default JSON
Accept unless the endpoint explicitly sets its own Accept. A name that is not
on the safe header allowlist is rejected before transport. This is deliberately
not a way to remove authentication, Host, required beta headers or routing.
