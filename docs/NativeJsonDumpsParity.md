# Explicit typed native JSON serialization

Pinned OpenAPI JSON dump source fixtures compare exact compact bytes for
basic typed objects, explicit model defaults/omissions, alias names, nested
presence, required nullable fields, and a one-MiB value using an explicit
raw string key `"null"`. Blood declares optional/required presence and
wire aliases statically; it does not reproduce Python Pydantic class
reflection, runtime dictionary keys (including None coercion), unpaired
surrogates, implicit datetime conversion, or Python error precedence.
Only material exact native fixture evidence is credited by the parity audit.
