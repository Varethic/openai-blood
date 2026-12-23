# Advanced API generation

Run `Regenerate.py` with a clean checkout or exact archive of the pinned
`openai-python` commit. See [Advanced SDK maintenance](../../docs/Advanced.md#updating-the-upstream-mapping).
The tool reads Python AST and the official resource indexes, never imports or
executes upstream code. Its renderer writes only to a new or empty directory.

`Render.py` maps HTTP methods, prepared calls, schemas, and fixtures.
`NestedModels.py` resolves Python imports and annotations. `EnrichModels.py`
derives named enum/union dispatchers; `SocketBindings.py` extracts client event
wire shapes. The generated type maps retain original module and type names.
