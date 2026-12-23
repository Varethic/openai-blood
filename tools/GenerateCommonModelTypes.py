#!/usr/bin/env python3
"""Generate pinned known model name enums and their wire tests, without executing upstream code."""
import argparse
import ast
import json
import re
import tarfile
from pathlib import Path

PIN = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"

def source(archive, relative):
    name = f"openai-python-{PIN}/src/openai/types/{relative}"
    member = archive.getmember(name)
    return ast.parse(archive.extractfile(member).read())

def literals(tree, name):
    found = []
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == name:
            for item in ast.walk(node.value):
                if isinstance(item, ast.Subscript) and isinstance(item.value, ast.Name) and item.value.id == "Literal":
                    values = item.slice.elts if isinstance(item.slice, ast.Tuple) else [item.slice]
                    found.extend(ast.literal_eval(value) for value in values)
    if not found or any(not isinstance(value, str) for value in found):
        raise ValueError(f"No literal strings found for {name}")
    return list(dict.fromkeys(found))

def variant(value):
    words = re.split(r"[-_]", value)
    name = "".join("Dot".join(x[:1].upper() + x[1:] for x in word.split(".")) for word in words)
    if not name or not name[0].isalpha():
        name = "Model" + name
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", name):
        raise ValueError(f"Invalid Blood variant for {value}")
    return name

def enum_source(name, values):
    pairs = [(variant(value), value) for value in values]
    if len({key for key, _ in pairs}) != len(pairs):
        raise ValueError(f"Duplicate variant in {name}")
    lines = ["@derive(std.Json, Copy, std.Eq)", f"pub enum {name} {{"]
    for key, value in pairs:
        lines.extend([f"    @std.Json(rename: {json.dumps(value)})", f"    {key},"])
    lines.extend(["}", "", f"pub fn {name}.Wire(model: {name}) -> str {{", "    match model {"])
    lines.extend(f"        .{key} => {json.dumps(value)}," for key, value in pairs)
    lines.extend(["    }", "}", "", f"pub fn Parse{name}(value: str) -> Option<{name}> {{", "    match value {"])
    lines.extend(f"        {json.dumps(value)} => .Some(.{key})," for key, value in pairs)
    lines.extend(["        _ => .None,", "    }", "}", ""])
    return "\n".join(lines)

def test_source(name, values):
    lines = [f'test "AllPinned{name}LiteralsRoundTrip" {{', f"    let models: Vec<({name},str)> = ["]
    for value in values:
        lines.append(f"        (.{variant(value)}, {json.dumps(value)}),")
    lines.extend([
        "    ]",
        "    for item in models {",
        "        assert item.0.Wire() == item.1",
        f"        assert Parse{name}(item.1) == .Some(item.0)",
        f"        assert std.json.decode<{name}>(std.json.encode(item.0))? == item.0",
        "    }",
        f'    assert Parse{name}("unknown-provider-model").is_none()',
        "}", "",
    ])
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    with tarfile.open(args.archive) as archive:
        chat = literals(source(archive, "shared/chat_model.py"), "ChatModel")
        all_extra = literals(source(archive, "shared/all_models.py"), "AllModels")
        responses_extra = literals(source(archive, "shared/responses_model.py"), "ResponsesModel")
        if all_extra != responses_extra:
            raise ValueError("AllModels and ResponsesModel no longer share their known literal domain")
        embedding = literals(source(archive, "embedding_model.py"), "EmbeddingModel")
        moderation = literals(source(archive, "moderation_model.py"), "ModerationModel")
    entries = [("ChatModel", chat), ("ResponsesOnlyModel", all_extra), ("EmbeddingModel", embedding), ("ModerationModel", moderation)]
    out = args.output_directory
    (out / "src/Models").mkdir(parents=True, exist_ok=True)
    (out / "tests").mkdir(parents=True, exist_ok=True)
    for path in (out / "src/Models/KnownCommonModels.blood", out / "tests/KnownCommonModelsTests.blood"):
        if path.exists():
            raise FileExistsError(path)
    (out / "src/Models/KnownCommonModels.blood").write_text("namespace openai\n\n// Generated known literal names from openai-python " + PIN + ".\n// These declarations do not assert model availability.\n\n" + "\n".join(enum_source(name, values) for name, values in entries))
    (out / "tests/KnownCommonModelsTests.blood").write_text("namespace openai\n\n" + "\n".join(test_source(name, values) for name, values in entries))
    print(json.dumps({name:len(values) for name, values in entries},sort_keys=True))

if __name__ == "__main__":
    main()
