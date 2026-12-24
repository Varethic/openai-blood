# Common AI wire behavior

This change follows the pinned openai-python reference
[3e432ed070623e8b2ea7e131d06b297ca0d36b73](https://github.com/openai/openai-python/tree/3e432ed070623e8b2ea7e131d06b297ca0d36b73).

## Embedding default normalization

The [upstream embeddings parser](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/lib/_parsing/_embeddings.py)
rejects an empty response `data` list when the default encoding is implicit,
leaves existing float arrays unchanged, and decodes base64 strings to float32
values. An individual empty array or an empty valid base64 vector is therefore
preserved as an empty numeric vector by the implicit typed SDK path. Explicit
encoding selection preserves the service's wire representation. Detailed JSON
envelopes preserve the original body. The standalone strict `GetFloats` API
continues to reject an empty vector; malformed base64 and nonfinite values are
also rejected by the codec. This makes the wire behavior and strict numeric
accessor deliberately distinct.

## Chat streaming IDs

The [upstream indexed delta merger](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/lib/streaming/_deltas.py)
accumulates string fragments within indexed entries. Incremental Chat tool-call
ID, function/custom name, and argument/input fragments now concatenate for a
repeated index; a final complete tool call still requires a nonempty ID. The
completion's top-level identity remains stable and is not concatenated.

The fixture `tests/CommonWireBehaviorTests.blood` covers default and explicit
embedding encodings, raw preservation, invalid response handling, repeated
indexed deltas within and across chunks, typed finished function events, and
final ID/identity validation. These are offline codec and injected transport
behaviors, not live provider or complete Python runtime equivalence.
