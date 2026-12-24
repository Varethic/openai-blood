# Blood 0.0.21 toolchain migration

The [official Blood 0.0.21 release](https://github.com/anomalyco/blood/releases/tag/v0.0.21)
points to commit `37743b769c9addf5c6ed0357caede6d6e8979992`. This report records
an isolated compatibility check against the exact previously released OpenAI
Blood SDK `v0.15.0` (`b61ed5eeb9dbd1e9350da897c7116bc18290b9a9`) and the
migration's portable runtime regression fixtures. It does not assert live
provider or production readiness.

## Verified inputs

| Input | Verification |
| --- | --- |
| Official Linux x86-64 release archive | SHA-256 `d04da5052614a835d88a8b8f8e6a49d1a0351bdb8d20b0428f71d397247ab53c` |
| Official [UPGRADE.md](https://github.com/anomalyco/blood/releases/download/v0.0.21/UPGRADE.md) | SHA-256 `cb6a08454c9aa39a36f6b21c9cc7b223699056953f4876c7ee8aba34a47dbf42` |
| Official [API diff](https://github.com/anomalyco/blood/releases/download/v0.0.21/api-diff.txt) | SHA-256 `1d5ba3426d4bb8906377f6bebaf66355a388b1d4c8556dda735cece44f9357d7` |
| Compiler actually invoked | `blood 0.0.21 (#ecd70744, store vintage #84dcf744)` |
| Candidate package lock | SHA-256 `d714cc98afc9a8f564d93ba513e6a2f5039cf8b11949074715b9b223da5a6da0` |
| Native Clang | Debian `19.1.7 (3+b1)` x86-64; six packages authenticated from signed Trixie package metadata, extracted without system installation |

The candidate's four standard dependency packages (`http`, `schedule`, `tls`,
`tls.io`) resolved to the exact Blood release commit. `blood pkg fetch --offline`
verified all four local package contents against the candidate lock. No
credentials, external API calls, registry publication or production configuration
changes were needed for this review.

## Breaking changes and actual SDK impact

The publisher's API diff spans the entire toolchain and packages, including
many APIs not used by this SDK. It lists 679 removals, 513 changed signatures
and 1,238 additions. In the prior committed SDK source, no call to the
explicitly announced removals `Mutex.with_try` and `std.meta.value_stack`,
or the signature-changing `std.meta.derive_dispatch`, was found. Other specified low-level removals and
renames did not match its tracked source/test identifiers. The `SingleFlight`
constraint change is not an SDK dependency from the prior pin.

The compiler-resolved audit, rather than textual signature renderer differences,
establishes the following exact evidence:

| Previous baseline | Previous names unchanged | Definition hash changed, signature unchanged | Signature changes | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| `v0.14.0` (185 actual symbols) | 180 | 5 | 0 | 0 |
| `v0.15.0` (201 actual symbols) | 196 | 5 | 0 | 0 |

The same five definition-only changes occur in both comparisons:

- `std.Map.get`
- `std.bytes.Bytes.push_bytes`
- `std.bytes.Bytes.push_str`
- `std.sync.Shared.with_mutex`
- `std.tasks.CancelSource.close`

These are relevant to event collection, binary/media multipart and streaming
buffers, synchronized upload/read progress, and cooperative task cancellation.
The release's textual API diff also changes its printed callback type notation
for `Vec.sort_by`, `Shared.with_mutex` and `tasks.for_n_bounded`. Actual compiler
`show --sig` did not report signature changes for those SDK-mapped methods.
Do not infer behavioral equivalence merely from equal signatures; run the
native regression suite.

The new baseline retains all 201 old names and includes three newly mapped
actual calls: `std.sync.Shared.release_mutex`, `std.tasks.CancelSource.token`,
and `std.sim.ClockCtrl.advance`. Thus 204/204 compiler-resolved symbols have
non-null signatures and definition fingerprints on Blood 0.0.21. The v0.15
migration uses explicit simulated-clock advancement for existing budget tests
rather than triggering the new blocking-sleep lint on a simulated clock.

## Verification scope

- The unmodified public `v0.14.0` source passed `blood check` and `blood lint`
  under an isolated candidate manifest/lock; lint produced advice only, zero
  warnings/errors. Its published runtime baseline was compared directly.
- The exact `v0.15.0` migration candidate passed typechecking and lint (with the
  targeted simulated-clock fixture correction). Its 201-symbol old baseline
  was compared before capturing the 204-symbol release candidate baseline.
- Four new native regression tests in `tests/BloodRuntimeUpgradeTests.blood`
  passed in a compiler/Clang-verified isolated package: map lookup success and
  absence, binary and UTF-8 buffer append (including empty fragments), fallible
  mutex closure/error recovery with explicit linear release, and repeated
  cancellation/structured task lifecycle. The integrated 0.0.21 native gate
  explicitly refused the deterministic VM-fiber probe, so the final fixture
  uses native PoolTasks with the same cancellation and ordered-result
  assertions; the refused run is not counted as passing. A native C compiler/link smoke also
  verified the extracted Clang toolchain.

The final integrated SDK and public-consumer gates are recorded separately
in the corresponding release changelog. The upstream [experimental Windows
archive](https://github.com/anomalyco/blood/releases/download/v0.0.21/blood-0.0.21-windows-x86_64.zip)
is newly published for x86-64. After explicit approval and verification of an
archive-local LLVM/Clang 21.1.8 and existing MSVC/Windows SDK, a minimal
native fixture and isolated SDK source check plus two native external mock
consumer tests succeeded. This is not the full Windows native regression gate
or proof of native API connectivity. Its publisher
warning on unaudited cryptography and TLS still applies. Keep live HTTPS/WSS,
provider behavior, Windows native and production security evidence distinct
from offline mock fixture outcomes.

## Reproducible audit

Use a separate source snapshot and the checksum-verified official compiler.
Review the official release artifacts and dependency package lock. Run the
SDK's normal `blood check`, `blood lint`, native and external consumer tests
before publishing any migration. `tools/Advanced/CheckBloodRuntime.py` compares
its resolved symbols against the specified prior baseline; preserve the prior
baseline during review and capture a candidate only after the change is
understood. A recorded definition change alone is not a missing symbol or a
breaking signature. No new runtime symbol should be counted as resolved until
the compiler actually describes it.
