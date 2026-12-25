# Explicit SDK provider and credential selection

Callers can select OpenAI, Azure or Amazon Bedrock explicitly, or invoke a
credential-free decision over named injected environment presence. Generic
OpenAI API-key and Azure hints conflict unless the provider is chosen explicitly.
There is no ambient global client or mutable shared auth cache.

Azure selection: one explicitly provided API key, Entra token, or trusted
provider wins over ambient Azure token/key; explicit conflict fails before
dispatch. No generic OpenAI environment key is used as Azure authority.
Bedrock selection distinguishes explicit static bearer, trusted token provider,
and explicit AWS signing from the named ambient AWS bearer. Selecting AWS
signing is only a decision; the caller must inject the authorized signer
and credential source. No AWS credential discovery, subprocess execution,
real metadata or hidden cross-origin credential reuse.

The offline native regression fixtures exercise explicit selection, ambiguity,
conflicting credentials and the real synthetic authenticated REST and Realtime
request plans. No ambient singleton is implicitly constructed.
