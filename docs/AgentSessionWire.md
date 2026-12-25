# Agent session explicit wire replay and state projections

Focused native v0.29 candidate. The
checked update request reuses the pinned registry and typed preparation, while
preserving original explicit null/empty/omitted field membership. A narrow
copy-field projection preserves source metadata/access_programs presence and
does not generate omitted defaults. The read-only access program accessor
retains future and unknown raw response values without inferring permissions,
requesting a capability, or enabling any tools or hosted effects.

The generator extracts 15 exact pinned session-update bodies, three session
expiration states, five access-program response variants and three nullable
session/turn wire scenarios without executing the upstream SDK. Native focused fixtures exercise raw update, copy, typed expiry event, managed first-session
terminal/foreign EOF, and explicit minimal loose response projection. All
fixtures are synthetic. The default strict typed resource APIs remain intact.
