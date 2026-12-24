# Explicit nested file extraction

Use `MediaAttachmentValue` for a tree containing explicitly supplied `MediaFile` binary leaves, scalar JSON, ordered objects and arrays. `ExtractMediaAttachments` accepts a caller-owned tree without editing it and returns an ordered list of `MediaPart.File` and its residual tree. Paths are vectors of `.Key("field")` and `.Each` steps; no regular-expression or local filesystem lookup is performed. A typed missing intermediate key/wrong-shaped array/object step is ignored. A file or all-file array at a terminal path is extracted; a terminal scalar other than explicit `.Omitted` is invalid. A whole top-level file array is removed from the residual, whereas nested arrays of objects keep their residual object fields and order. A later scalar path can extract a file after an incompatible `.Each` path.

```blood
let root = MediaAttachmentValue.Object {fields:[
    MediaAttachmentField {name:"documents",value:.Array {items:[
        .Object {fields:[MediaAttachmentField {name:"file",value:.File {file:attachment.clone()}}]},
    ]}},
    MediaAttachmentField {name:"title",value:.Scalar {value:.Str {value:"Example"}}},
]}
let result = ExtractMediaAttachments(root, [[.Key("documents"),.Each,.Key("file")]])?
let residual = MediaAttachmentResidualJson(result.residual)?
```

With default brackets, a nested file field becomes `documents[][file]`. Repeat and comma formats use `documents[file]` (binary parts are not comma-joined), and indices produce `documents[0][file]`. `MediaAttachmentResidualJson` refuses remaining file leaves and omitted array entries; explicit omitted object fields are skipped. Callers can combine extracted files with `MediaFormFields(residual)` and pass the result to `EncodeMediaMultipart` or an explicit prepared request.

All trees, path counts and file/text bytes are bounded before the copy. Duplicate or ambiguous keys (including brackets in raw path names), unsafe file metadata, invalid target scalar and excessive size/depth fail closed. The original tree remains unchanged after successful or failed extraction; copying does not claim Python reference identity. File names, bytes, custom allowed headers and MIME metadata are retained, but no implicit path walk, file opening, upload, middleware or live credential use occurs.

This is an idiomatic explicit-value alternative to pinned openai-python `extract_files` and `deepcopy_with_paths`; the six grouped Python identity-only tests are not literal language obligations.

Verification: seven dedicated native Windows Blood 0.0.21 fixture declarations executed and passed, zero failed/skipped/refused. Scoped typecheck passed; lint exited 0 with two Copy advisories and no warning/error. Tests cover the exact six pinned `test_extract_files.py` groups, three nonmutation cases in `TestDeepcopyWithPaths`, explicit invalid string-file/null target, omitted value, duplicate/unsafe keys and bounded tree constraints. All bytes were synthetic, no actual filesystem discovery, HTTP or credentials. The full integration release gate is separate.
