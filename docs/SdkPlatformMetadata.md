# Explicit platform diagnostic metadata

Caller-owned platform hints preserve the pinned `get_platform` decision order:
iPhone/iPad, Darwin, Windows, Android, FreeBSD/OpenBSD, Linux distribution ID,
other name or unknown. The injected Linux lookup is called only for ordinary
Linux; unavailable OS information maps to Linux or Unknown as appropriate.
Architecture has the corresponding arm64, arm, x64, x32, other and unknown
projection. Unsafe/overlong diagnostic names and versions are refused or mapped
to unknown. No ambient OS release file, host discovery, process or credentials
are needed. The caller chooses whether to disclose metadata.

`NewSdkPlatformMetadata` forms an immutable snapshot; `SdkClientOptions` can
set, inherit or clear it. Effective `X-Stainless-OS`, `-Arch`, `-Runtime` and
`-Runtime-Version` headers are added only when client headers are enabled, and
explicit existing overrides/omissions remain authoritative. The runtime is
Blood, never an invented Python runtime. The actual runtime version is an
explicit caller-supplied value or `unknown`. No automatic OS discovery, Python
lru_cache or event loop mechanism is claimed.

Four exact fresh offline native fixtures passed, including pinned platform
input grids and direct/native-task configured HTTP headers. No ambient discovery
or real provider calls.
