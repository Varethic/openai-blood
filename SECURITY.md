# Security policy

## Supported status

openai-blood is an experimental, unreleased SDK. It has no supported
production release or security SLA. Its upstream language, Blood, is pre-alpha.
The upstream TLS and cryptographic components are unaudited; see the
[Blood release warning](https://github.com/anomalyco/blood/releases/tag/v0.0.20).

Do not use the SDK to process production secrets, sensitive workloads or
production OpenAI API credentials until its transport security and live API
compatibility have been independently verified. The published development tests
are isolated and use dummy values and HTTP stubs.

## Credential and data handling

- Never commit a real API key, token, private key, or `.env` file.
- Do not include credentials, raw request headers, prompts containing private
  information, or unredacted provider responses in logs, screenshots or reports.
- Use synthetic inputs and placeholders for tests. Run live experiments, if
  separately authorized, only within a controlled environment with a trusted
  transport and minimal scope.
- Remember that requests sent to an API provider may incur charges and have
  provider-specific data-retention behavior. Review the destination and its
  security properties before sending any information.

## Reporting a vulnerability

Do not post security vulnerabilities, exposed credentials or exploit details
in public issues or pull requests.

If the project's GitHub Security page presents a private **Report a vulnerability**
option, use that option:
[Varethic/openai-blood Security](https://github.com/Varethic/openai-blood/security).
If private vulnerability reporting is unavailable, contact a project maintainer
through an existing verified private channel. Where no private channel is
available, request one without disclosing the sensitive details.

Include the affected SDK and Blood versions, a description of impact, a
minimal reproduction using fake inputs, and relevant sanitized diagnostics.
Allow maintainers to investigate before any public disclosure. For non-sensitive
bugs, use the project's ordinary issue tracker when it is available.

Issues in the upstream Blood compiler or libraries should follow
[Blood's security policy](https://github.com/anomalyco/blood/security/policy).
