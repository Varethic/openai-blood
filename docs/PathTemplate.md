# Pure URI path-template utility

Focused v0.29 native candidate. Independently extracted
the pinned 32 format and 14 dot-segment cases, including scalar lexical
interpolation and component-specific encoding. The native pure utility is
bounded and uses explicit scalar JSON, ASCII word placeholder names and
UTF-8 percent-encoded values. Python dynamic object stringification or
general Unicode word-name regex behavior is not claimed. It is intentionally
separate from request building: existing strict path validation, encoded
traversal rejection, origin rules and path/query configuration stay intact.
No request authority or actual dispatch is granted by rendering.
