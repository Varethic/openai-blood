# Source-derived Agent output and Responses strict schema oracle

The 26 fixture inputs correspond to 18 source definitions in the pinned
openai-python tests/lib/streaming/agents/test_output.py. Each compares the
native Agent JSON-schema format (exact two keys, no name or strict flag)
and native Responses strict format against an independently generated
Pydantic schema and the exact pinned Python strict transformation.

The developer-side generator verifies the archived commit and exact three
source-file hashes before extracting only reviewed schema class declarations
and pure normalization functions. It uses Pydantic 2.13.4 and pydantic-core
2.46.4 installed in the development environment, not a production dependency.
The native test fixtures are standalone; neither OpenAI client import nor
network, provider, credentials, dynamic tool execution or Python runtime is
involved in SDK verification.

Cases cover concrete nested/nullable, set uniqueness, fixed tuples,
local/recursive and custom discriminator references, mapping/defaults,
URL/Any fields, exact literal escapes and tuple-valued enums, pattern
properties, alias and empty objects, and reject conversion of the inherited
external reference with siblings. Additional cases exercise explicit native
tool map decoding/result conversion and distinct nonstrict tool schemas,
local default and nullable DTO behavior. Native source claims are limited to
the exact tested schema bytes/JSON semantics and explicit typed native
alternates, not general Pydantic reflection or Pydantic v1.

The three pinned schema-kind API-rejection cases use actual prepared Agent streaming
requests and retain exact logical 400 error body through the existing configured
Core raw/open bridge; no request replay or response-body leak.
