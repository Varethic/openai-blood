# Independent Common AI wire metadata audit

The [strict Common AI type catalog](CommonTypedAI.json) can be independently
cross-checked against the exact pinned public Python source. The auditor shares
only the AST import resolver with the emitter; the wire alias, class field,
requiredness, nullable and literal checks use a separate implementation. No
upstream code is imported or executed.

```
python tools/AuditCommonWireShapes.py --archive UpstreamPython.tar.gz --repo .
python tools/GenerateCommonKnownFields.py --catalog docs/CommonTypedAI.json --output CommonTypedKnownFields.regenerated.blood
```

The first command checks the exact upstream archive SHA-256 and actual native
declared names. It verifies:

| Audited quantity | Exact occurrences |
| --- | ---: |
| Generated class records | 122 |
| Wire fields | 463 |
| Request fields | 220 |
| Response fields | 243 |
| Required, non-null | 264 |
| Required, nullable | 2 |
| Optional, non-null | 63 |
| Optional, nullable | 134 |
| Generated/reused literal domains | 121 |
| Literal values in audited domains | 320 |

The independent pinned-source comparison found zero mismatches in the audited
record wire keys, aliases, requiredness or nullable metadata. Each of the literal
domains matched an exact originating-source literal list. Literal domains are
checked for membership in their originating field/alias AST, not independently
asserted as proof of every nested union's semantic association.

The second command deterministically emits the known original wire fields for
125 record inventories (122 strict records and three existing compatible
record types), 14 fully record-backed unions and the parsed Chat wrapper. These
inventories use the existing [wire-node record API](OpenAIJsonEnvelope.md) and
enable variant-specific extra-field access.

This is additional evidence for the Common graph, not a new type denominator or
claim of complete Python runtime parity.
