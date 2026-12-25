# Advanced token and cursor continuation policies

Focused v0.29 native candidate. Legacy Advanced continuation
should follow the same pinned cursor/token policy as the Core cursor. An empty
page may advance when and only when it is a token page with explicit
has_more=true and a nonempty continuation. Other cursor protocols stop at an
empty data list. The guard leaves repeated-cursor rejection unchanged. Actual
synthetic route fixtures cover memory/history stores, notes, opaque environment
file tokens with custom headers, root turns with null id or unknown item kind,
and organization/project health rules with intermediate empty pages. Health
source fixtures contain only id: explicit local typed loose projection retains
the source response rather than inventing strict DTO fields.
