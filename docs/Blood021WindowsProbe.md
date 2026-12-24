# Blood 0.0.21 Windows portable probe

Blood's [0.0.21 release](https://github.com/anomalyco/blood/releases/tag/v0.0.21)
provides an experimental Windows x86_64 archive. This review used Windows x64,
not WSL, and no administrative installation or global environment change.

## Verified artifacts and environment

| Artifact | Version / size | SHA-256 |
|---|---|---|
| Official Blood Windows x86_64 ZIP | 0.0.21 / 117,776,249 bytes | `14a9f40f751ad9c623b910f37febeb1b6077b25432b237b0650890751e27f664` |
| Official LLVM Windows MSVC x86_64 portable archive | 21.1.8 / 942,572,476 bytes | `749d22f565fcd5718dbed06512572d0e5353b502c03fe1f7f17ee8b8aca21a47` |

Release archive hashes were checked against their published values before
extraction. The LLVM asset came from the [official llvmorg-21.1.8 release](https://github.com/llvm/llvm-project/releases/tag/llvmorg-21.1.8).
All 5,217 LLVM archive paths were checked for confinement. Only 336 regular-file
and directory entries for Clang, LLD, llvm-ar, and Clang's resource tree were
extracted; no archive links or installer components were used. Blood printed
`0.0.21 (#8cbab21a, store vintage #84dcf744)`. Clang reported `21.1.8`,
`x86_64-pc-windows-msvc`; `lld-link --version` returned `LLD 21.1.8`.
Existing Visual Studio 2022 MSVC 14.44.35207 build tools and Windows SDK/UCRT
10.0.26100.0 were used.

## Offline smoke results

1. A minimal standalone Blood package passed `blood check`.
2. `blood test --engine vm -k WindowsPortableOfflineSmoke` passed 1/1.
3. Before providing LLVM, Blood native code generation refused for missing
   Clang. With the verified portable toolchain, a tiny C executable linked
   with `clang -fuse-ld=lld` and exited successfully.
4. `blood test -k WindowsPortableOfflineSmoke` then passed 1/1 using the native
   Windows backend, with zero failed, skipped, or refused tests.

For an extracted layout with `Compiler/bin` and `LLVM21/bin`, set `BLOOD_CC`
to `LLVM21/bin/clang.exe`. Prepend these two `bin` directories to `PATH` in
only the current PowerShell process. Provide `LIB` and `INCLUDE` using the
installed MSVC x64 and Windows SDK/UCRT directories as required. No system
PATH, registry, or machine installation is necessary in the tested setup.

These results demonstrate a usable experimental Windows compiler, VM, and
native toolchain for a tiny offline package, not a verified full Windows SDK
suite. Build dependency and native OS support may vary. No live API call,
credential access, production TLS, or WebSocket interoperability was tested.

## Independent SDK public consumer

An isolated archive of SDK v0.15.0 commit b61ed5eeb9dbd1e9350da897c7116bc18290b9a9 used the exact reviewed Blood 0.0.21 compiler and four dependency hashes. Its 601 source paths comprised 599 byte-identical archived blobs and two isolated version edits; the lock matched the migration's exact d714cc98afc9a8f564d93ba513e6a2f5039cf8b11949074715b9b223da5a6da0 SHA-256. All four dependency packages verified offline. Full isolated SDK/workspace typechecking passed (51.6 seconds), and two actual native external consumer tests passed: public Responses codec and typed HTTP-stub request. This is focused SDK usability evidence, not the full Windows native test suite or live transport certification. The SDK repository itself was not used for the experimental build.
