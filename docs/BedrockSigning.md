# Amazon Bedrock SigV4 signing authority

The signed client requires an explicitly installed BedrockSigningAuthority
effect. It receives the exact buffered request and immutable signing scope
(HTTPS origin, region, endpoint family and service). Runtime uses service
bedrock, mantle bedrock-mantle. The SDK validates scope, timestamp, exact
payload hash, signed-header list and syntax, then inserts signing-owned
headers. It does not store AWS keys or accept caller Authorization overrides.

SignBedrockRequest implements the buffered Signature Version 4 algorithm
described by the
[AWS signed-request specification](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_sigv-create-signed-request.html):
SHA-256 payload bytes, normalized URI and sorted URI-encoded query pairs,
lower-case stable signed headers and normalized whitespace, date/region/
service-scoped HMAC-SHA256, optional session token. Intermediate mutable
HMAC key arrays are cleared, but complete process-memory zeroization is
not promised. It does not implement SigV4a, presigned URLs, or S3 streaming
chunk signatures.

NativeBedrockSigningAuthority is an explicit layer requiring the
BedrockAwsCredentialProvider and Clock effects. Prefer an audited external
signer and transport for any eventual real use; Blood crypto/TLS remain
pre-alpha and unaudited. No AWS profile, metadata, workload identity or
credential discovery is implicit.

The signed SendSigned, SendSignedRaw and OpenSigned methods sign again for
each permitted actual transport attempt. Signing time counts against the
same monotonic retry deadline; unsafe mutating replay is not automatic.
A successful opened body remains caller-owned. The supplied transport
must preserve the exact signed URL/body/headers, verify TLS and not redirect.

Synthetic tests compare a pure signing result with an independently
calculated Python hashlib/hmac vector, and exercise route bounds, encoded
query order, binary payload hash, actual signed mock requests, per-attempt
re-signing, deadline and failure before transport, and closed body handles.
No actual Amazon credentials or network requests are used.

Pinned source: [Bedrock authentication](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/lib/_bedrock_auth.py).
