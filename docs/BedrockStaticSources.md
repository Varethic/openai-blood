# Explicit static AWS signing sources

`BedrockAwsCredentialsFromEnvironment` reads only AWS static access-key,
secret-key and session/legacy security-token fields through the caller's
`std.sys.Env` capability. In Blood 0.0.21 this environment service is not
shareable across workers, so read it explicitly in the foreground, then pass
its owned snapshot to `ScopedStaticBedrockCredentials`. Each signing attempt
requires the exact chosen Bedrock origin, region, service and endpoint. To
refresh credentials per attempt use a caller-owned shareable provider (or
explicitly read and rebind a new static environment snapshot).

`BedrockStaticProfile` identifies two caller-selected regular files and an
explicit profile. The bounded static INI subset accepts `[work]` in shared
credentials and `[profile work]` in config (`[default]` for both), static key
pairs, optional session token, region and output. It checks before/after file
metadata, refuses ambiguous duplicate or incomplete credentials, and never
executes processes or interprets dynamic role, SSO or web-identity directives.
`NewBedrockStaticProfileClient` uses the selected config region when no explicit
base or region is supplied. Use `ScopedProfileBedrockCredentials` for each
signed attempt; credentials are not copied into SDK routing metadata.

These are explicit native alternatives to static branches of the pinned
`tests/lib/test_bedrock_credential_chain.py`. The SDK does not implement
botocore's automatic provider-chain discovery, assume-role/SSO/web-identity,
credential_process, container/IMDS or its expiration-refresh cache. A caller
can supply a trusted `BedrockAwsCredentialProvider` instead. No default reads
of home directories, real environments, credentials, metadata endpoints or
external provider calls are part of verification. Tests use only synthetic
`Env.Fixed`, `MemFs` and injected HTTP responses. Signed authentication is not
an independent cryptographic security certification.
