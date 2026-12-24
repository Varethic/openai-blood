# Media and Azure compile-negative contracts

Run the standalone checker using the already installed compiler pinned by the SDK and its verified local dependency cache:

```sh
python tools/CheckMediaStaticContracts.py --sdk /path/to/openai-blood
```

It copies only regular `src/*.blood` files, `package.blood`, `workspace.blood`, and `package.lock` into a private temporary test workspace. It fetches dependencies **offline**, checks the matching compiler version, type-checks a positive typed baseline, and requires exactly the following three named negative compiler diagnoses. It never publishes invalid Blood code as an SDK native test, and it does not count arbitrary failed checks as evidence. No real key, `.env`, service call or external network fallback is used.

Positive baseline: supported Azure Copy/WithOptions, valid X509 `WorkloadIdentitySettings` DTO (used by the separate OpenAI workload adapter), and explicit `Vec<u8>` input to `MediaFileFromBytes` all type-check successfully. Unsupported Azure workload options or a bare string in the bytes constructor must fail compilation:

| Generated static probe | Required diagnostic |
| --- | --- |
| `MediaStaticRejectAzureX509Copy` | `extra_struct_field: workloadIdentity` |
| `MediaStaticRejectAzureX509WithOptions` | `extra_struct_field: workloadIdentity` |
| `MediaStaticRejectBareStringFile` | `type_mismatch`, expected `std.Vec<u8>`, found `str` |

Actual verification: isolated Windows portable Blood 0.0.21 compiler #8cbab21a, store #84dcf744, Python 3.13, four offline pinned dependencies. The positive typed baseline passed, all three expected labeled refusals were observed, and the final checker returned exit 0. This establishes compile-time refusal of unsupported typed arguments, not runtime Python exception wording or a native runtime test. Do not add these refusal counts to native test totals. The separate explicit `MediaFileFromPath` constructor remains available for intentional local paths.
