# Common native codec source audit

The [pinned Common wire metadata audit](CommonShapeAudit.md) independently
checks source-qualified Python AST fields, aliases, requiredness/nullability
and literal domains. The complementary native auditor checks the actual
emitted Blood declarations and codec clauses, not just the catalog's names.
It uses the public upstream archive with the pinned SHA-256 and performs no
network access or execution of upstream code.

```sh
python tools/AuditCommonNativeShapes.py --archive UpstreamPython.tar.gz --repo .
python tools/tests/TestCommonNativeShapes.py
```

On the pinned Common graph, the audit checks these exact occurrences:

| Native evidence | Count |
| --- | ---: |
| Generated native record declarations | 122 |
| Wire field occurrences (actual types, aliases and defaults) | 463 |
| Private request wire-adapter records | 30 |
| Required-nullable request wrappers | 2 |
| Three-state nullable request field encode/decode adapters | 62 |
| Optional non-null request explicit-null rejection clauses | 63 |
| Generated/manual literal domains | 116 |
| Reused derived literal domains | 5 |
| Total literal values | 320 |
| Native unions | 31 |
| Native union arms | 75 |
| Source-verified required tag occurrences | 32 |
| Explicit discriminator-dispatched unions | 13 |
| Transparent wrappers | 3 |
| Reused broad ModelDeleted record wire keys | 3 |

For a homogeneous tagged union, the independent AST lookup locates the
actual required discriminator field and checks each native decoder's tag and
branch. Mixed or ordered unions are checked for actual declared arm
name/type/order and encoder/decoder pairing; tag-bearing record arms retain
their verified leaf tag literals. Manual literal codecs are checked for exact
encode/decode agreement and accepted values. Reused enum literal order is
irrelevant; the sets and declaration counts must match exactly.

Record checks compare the generated metadata to actual public field types,
private wire-adapter types, JSON rename/omit attributes, defaults, and
three-state nullable encode/decode and explicit-null guards. The invariants
are verified against the Common emitter's particular Blood source grammar;
this is not a general Blood parser. Nine Python regression fixtures include
controlled changes to field type, alias, null guard, nullable reader, literal
decoder, union tag/arm and transparent-wrapper type. They prove that these
concrete mismatches are rejected by this auditor.

The existing compiler and native codec/operation fixtures are separate
runtime checks. This source audit does not assert every constraint, arbitrary
nested value, Python coercion/model behavior, live API behavior, or add public
reference counts to the [type index](TypeCoverage.md).
