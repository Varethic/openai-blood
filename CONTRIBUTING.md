# Contributing

Thank you for contributing to openai-blood. This is an independent, experimental
Blood SDK for the OpenAI API. Keep changes small, testable and scoped to one
purpose.

## Development setup

Use Blood 0.0.21 with Clang 16 or newer on a supported platform. The baseline
was verified using Linux x86-64 and Clang 19.1.7. Blood 0.0.21 now provides a Windows x86-64 compiler archive; this SDK has not
yet established a complete native Windows gate. Obtain the compiler from the
[official releases](https://github.com/anomalyco/blood/releases), verify its
published checksum, and read the
[pinned Blood skill](https://github.com/anomalyco/blood/blob/v0.0.21/skills/blood/SKILL.md).

From the SDK root:

```sh
blood pkg lock
blood check
blood lint
python -B tools/TestNativeShards.py --repo . --blood /path/to/blood --report-dir /path/to/new/offline-reports --chunk 160
```

The exact-name sharding gate checks every explicit SDK test declaration against
compiler-native selections, rejects omitted or refused tests, and avoids relying
on a memory-heavy unfiltered discovery. Replace the executable/report paths
with suitable local paths.

Dependency resolution can access public package sources. SDK tests themselves
must use in-memory HTTP stubs and fixtures, not a live provider. Do not configure
a production API key or place any secret in a test.

When modifying package dependencies, the compiler pin, capabilities or public
API contracts, explain why the change is needed and include the relevant lockfile
diff and compatibility checks. Follow [Blood compatibility](docs/Compatibility.md)
when testing a new upstream release.

## Changes and tests

- Branch from `dev`; keep `main` for verified, production-ready
  code. Submit changes for review against `dev`.
- Follow the project architecture in [Architecture.md](docs/Architecture.md).
  The SDK is one Blood package; keep public declarations in namespace `openai`.
- Follow PascalCase for project-defined types, functions and test names;
  use camelCase for variables and fields. Map required external JSON property
  names explicitly instead of renaming the Blood API.
- Add regression tests covering success, errors and edge cases. For a transport
  change, include a mock-backed integration or full resource flow test.
- Keep the compiler, package manifest, lockfile and capability grants consistent.
  Do not bypass failed tests or suppress new diagnostics without a reviewed reason.
- Update relevant resource guides, [CHANGELOG.md](CHANGELOG.md), and
  [Compatibility.md](docs/Compatibility.md) when behavior or compatibility changes.

Use Conventional Commits, for example `feat: add response retrieval` or
`fix: reject malformed response payload`. A contribution should describe
the change, its verification commands and any limitations. Preserve the project's
[license](LICENSE) and [attribution notice](NOTICE).

For ordinary defects, share a minimal reproducible example and your Blood version.
For vulnerabilities or sensitive information, follow [SECURITY.md](SECURITY.md)
instead of using a public issue.
