# Pinned synthetic Bedrock SigV4 fixtures

The exact official pinned Python source includes two static/temporary
credential SigV4 examples and one shared Node/Python signature vector.
The associated values are public **synthetic test fixtures**, not real
credentials. The source-derived native fixture tests compare exact
payload SHA-256, canonical request hash, Authorization, signing date
and session token through the actual native signer, with redacted
display. No AWS or OpenAI service is contacted.

A direct low-level caller's explicitly provided Content-Length header
now participates in signing only when it equals the exact fixed native
body byte length and occurs exactly once; leading zero, mismatched,
ambiguous/duplicate framing, transfer encoding and shadow credential/
signing header aliases are rejected. Native SDK-generated clients that
do not explicitly provide Content-Length retain their existing signing
behavior. Ordinary protected header overrides remain disallowed.

The vectors are deterministically rendered from the exact upstream
archive and verified against its SHA before extraction. This is
source-backed cryptographic test evidence, not independent audited
crypto, production TLS or live AWS authentication certification.
Credential-discovery chains, HTTPX hooks, one-shot streaming body,
provider normalization and logging-specific assertions remain separate.

Sources: [Bedrock authentication conformance test](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/lib/test_bedrock_auth_conformance.py),
[public fixture cases](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/tests/fixtures/bedrock_auth/v1/cases.json).
