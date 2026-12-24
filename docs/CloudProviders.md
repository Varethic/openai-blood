# Explicit Vertex and Bedrock clients

The pinned Python SDK describes provider selection and authentication in
its provider and Bedrock auth source. These independently implemented
Blood clients reuse the prepared HTTP operation surface.

- NewVertexProviderClient accepts global and regional Google AI Platform
  OpenAI-compatible URLs derived from explicit project and location.
- NewBedrockBearerClient supports runtime and mantle endpoints, the
  source-matched AWS partition DNS suffixes, canonical endpoint/region
  consistency, and configured Responses URL normalization.
- NewBedrockSignedClient requires a resolvable signing region and a
  distinct explicitly installed signing authority.
- BuildUnsigned builds the fully validated prepared request with its
  internal routing-only bearer marker removed. A client has a fixed
  HTTPS origin, rejects conflicting OpenAI organization/project or
  signing headers, and does not send organization administrative paths.
  A noncanonical origin or nonstandard port requires an explicit exact
  trustedCustomOrigin.

Ordinary provider bearer methods use the existing explicit
SdkCredentialProvider effect. The caller installs an origin-bound token
provider plus an independently audited, certificate-validating, single-hop
HTTP effect. Each permitted retry obtains the credential again. Send,
SendRaw, SendParsed and Open preserve typed, raw, metadata and owned-body
semantics. The signed client cannot use the bearer send methods.

VertexProviderSettingsFromEnvironment reads GOOGLE_CLOUD_PROJECT and
GOOGLE_CLOUD_LOCATION; BedrockProviderSettingsFromEnvironment reads AWS_REGION
then AWS_DEFAULT_REGION and AWS_BEDROCK_BASE_URL; the separate explicit
BedrockBearerCredentialsFromEnvironment reads AWS_BEARER_TOKEN_BEDROCK.
All environment access is through an installed environment effect and is
explicit, not dotenv loading or automatic Google ADC/AWS credential
discovery. No real user environment variables are read by unit fixtures.
See [BedrockSigning.md](BedrockSigning.md) for the distinct signing adapter.
Cloud providers may not support every OpenAI API method; offline request
fixtures do not prove provider support, live authentication, or production
transport security.

Pinned source: [Vertex](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/providers/vertex.py) and [Bedrock](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/providers/bedrock.py).
