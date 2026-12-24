# Native model and wire mapping evidence

Blood's native `std.Json` typed projection and `OpenAIJsonEnvelope`
are independent from Python Pydantic's unchecked construction, mutable
dynamic attributes and reflection. Explicit raw wire access retains unknown
fields and presence, while the strict model remains valid. Exact fixture
cases from the pinned shared model tests exercise:

- Unknown top-level and nested provider fields retained without changing
  the known typed field.
- API alias collisions (including native-name/other-wire-name overlap)
  and nested generic model alias projection, preserving original wire values.
- Optional resource ID absence, explicit null and value with raw wire
  field-set membership.
- Independent native default list construction and decode.
- Explicit raw JSON values for untyped bare dictionary/list cases, including
  unchanged scalar values, without pretending to be typed containers.

These fixtures test the portable assertions through native types and
explicit raw views. They do not claim general Python loose construction,
automatic arbitrary caller annotation transformation, class identity,
date coercion, or generic Pydantic model_dump options.
