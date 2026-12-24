"""Independently inspect the actual native Common codec declarations.

The pinned Python AST audit establishes wire-field/presence/literal metadata.
This second pass checks that source declarations, optional wire adapters,
union arms, dispatch clauses and literal encode/decode tables agree with that
metadata. It is intentionally scoped to the Common emitter's source grammar,
not a parser/compiler for arbitrary Blood or a Python behavioral equivalence test.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import re

from AuditCommonWireShapes import Audit as AuditUpstream, ClassFields, LiteralDomains, Source


def Require(condition, description):
    if not condition:
        raise ValueError(description)


def Compact(text):
    return text.replace(" ", "")


@dataclass(frozen=True)
class Field:
    member: str
    wire: str
    type: str
    default: str | None
    omit: bool


class NativeSource:
    def __init__(self, source):
        self.source = source

    @classmethod
    def Read(cls, repo):
        root = repo / "src/Models"
        files = sorted(root.glob("CommonTypedAI*.blood"))
        files.extend(root / name for name in (
            "KnownCommonModels.blood", "SharedModelIds.blood", "SharedReasoning.blood",
            "ChatRequest.blood", "ChatAdvancedRequest.blood", "Model.blood"))
        return cls("\n".join(path.read_text(encoding="utf-8") for path in files))

    def Block(self, kind, name, visibility="pub"):
        matches = list(re.finditer(r"(?m)^" + re.escape(visibility) + " " + kind + " " +
                                   re.escape(name) + r"\s*\{", self.source))
        Require(len(matches) <= 1, f"Duplicate native declaration: {name}")
        if not matches:
            return None
        start = matches[0].end()
        depth = 1
        quoted = escaped = False
        for i in range(start, len(self.source)):
            c = self.source[i]
            if quoted:
                if escaped:
                    escaped = False
                elif c == "\\":
                    escaped = True
                elif c == '"':
                    quoted = False
            elif c == '"':
                quoted = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    return self.source[start:i]
        raise ValueError(f"Unclosed native declaration: {name}")

    def Codec(self, name):
        return self.Block("for", name, "impl std.Json")

    def Fields(self, name, visibility="pub"):
        body = self.Block("struct", name, visibility)
        Require(body is not None, f"Missing native record {name}")
        out = []
        alias = None
        omit = False
        for line in body.splitlines():
            if not line.strip():
                continue
            if "@std.Json(" in line:
                attr = re.search(r'rename:\s*("(?:\\.|[^"\\])*")', line)
                alias = json.loads(attr.group(1)) if attr else None
                omit = "omit_empty" in line
                continue
            m = re.fullmatch(r"\s*(?:pub|priv)\s+(\w+)\s*:\s*(.+?)(?:\s*=\s*(\S+))?\s*", line)
            Require(m is not None, f"Unsupported generated field in {name}: {line}")
            member, type_name, default = m.groups()
            out.append(Field(member, alias or member, Compact(type_name), default, omit))
            alias = None
            omit = False
        return out


def WireType(type_name):
    if type_name.startswith("DataOptionalField<") and type_name.endswith(">"):
        return "Option<Option<" + type_name[len("DataOptionalField<"):-1] + ">>"
    return type_name


def CheckRecord(native, row):
    name = row["blood"]
    public = native.Fields(name)
    private = native.Block("struct", name + "Wire", "priv") is not None
    wire = native.Fields(name + "Wire", "priv") if private else public
    codec = native.Codec(name) if private else None
    Require(len(public) == len(wire) == len(row["fields"]), f"Native field count mismatch: {name}")
    counts = Counter(records=1, recordFields=len(wire), privateWireRecords=int(private))
    for expected, p, w in zip(row["fields"], public, wire):
        key = expected["wire"]
        type_name = Compact(expected["blood"])
        where = f"{name}.{key}"
        Require(p.member == w.member and p.type == type_name and key == w.wire,
                f"Native field/alias/type mismatch: {where}")
        Require(w.type == (WireType(type_name) if private else type_name), f"Wire adapter type mismatch: {where}")
        if expected["required"]:
            Require(p.default is None and w.default is None and not w.omit, f"Required field omitted/defaulted: {where}")
            if expected["request"] and expected["nullable"]:
                Require(type_name.startswith("DataRequiredNullable<"), f"Required nullable wrapper missing: {where}")
                counts["requiredNullableRequestFields"] += 1
        else:
            expected_default = ".Missing" if type_name.startswith("DataOptionalField<") else ".None"
            Require(p.default == expected_default and w.default == ".None", f"Native default mismatch: {where}")
            if expected["request"]:
                Require(private and w.omit and codec is not None, f"Request omission adapter missing: {where}")
                if expected["nullable"]:
                    inner = type_name[len("DataOptionalField<"):-1]
                    Require(type_name.startswith("DataOptionalField<") and
                            f"{p.member}: EncodeDataField(x.{p.member})" in codec and
                            re.search(r"\b" + re.escape(p.member) + r":\s*ReadDataField<" +
                                      re.escape(inner).replace(',', r',\s*') + r">\(obj, " +
                                      re.escape(json.dumps(key)) + r"\)\?", codec),
                            f"Three-state nullable request encoding mismatch: {where}")
                    counts["optionalNullableRequestAdapters"] += 1
                else:
                    # Requests with absent-or-nonnull options must reject an explicitly present null.
                    Require(f"obj.get_view({json.dumps(key)}) is .Some(std.json.Value.Null) {{ fail std.json.Bad" in codec,
                            f"Optional nonnull request null rejection missing: {where}")
                    counts["optionalNonNullRequestGuards"] += 1
    return counts


def CheckLiteral(native, row):
    name = row["blood"]
    body = native.Block("enum", name)
    Require(body is not None, f"Missing literal enum: {name}")
    values = row["literals"]
    codec = native.Codec(name)
    counts = Counter(literalDomains=1, literalValues=len(values))
    if codec is None:
        actual = [json.loads(v) for v in re.findall(r'@std.Json\(rename:\s*("(?:\\.|[^"\\])*")\)', body)]
        variants = re.sub(r'@std.Json\(rename:\s*"(?:\\.|[^"\\])*"\)', "", body)
        names = [part.strip() for part in variants.split(",") if part.strip()]
        Require(len(actual) == len(names) == len(values) and set(actual) == set(values),
                f"Derived literal domain mismatch: {name}")
        counts["derivedLiteralDomains"] += 1
        return counts
    enc = {}
    dec = {}
    for m in re.finditer(r'\.(\w+)\s*=>\s*std\.json\.put_str\(mut out, mut at, ("(?:\\.|[^"\\])*")\)', codec):
        Require(m[1] not in enc, f"Duplicate literal encoder: {name}.{m[1]}")
        enc[m[1]] = json.loads(m[2])
    for m in re.finditer(r'\.(\w+)\s*=>\s*(true|false)\.to_json\(', codec):
        Require(m[1] not in enc, f"Duplicate literal encoder: {name}.{m[1]}")
        enc[m[1]] = m[2] == "true"
    for m in re.finditer(r'if value\.as_str\(\) == \.Some\(("(?:\\.|[^"\\])*")\) \{ return \.(\w+) \}', codec):
        Require(m[2] not in dec, f"Duplicate literal decoder: {name}.{m[2]}")
        dec[m[2]] = json.loads(m[1])
    for m in re.finditer(r'if value\.as_bool\(\) == \.Some\((true|false)\) \{ return \.(\w+) \}', codec):
        Require(m[2] not in dec, f"Duplicate literal decoder: {name}.{m[2]}")
        dec[m[2]] = m[1] == "true"
    variants = [x.strip() for x in body.split(",") if x.strip()]
    Require(len(variants) == len(enc) and set(variants) == set(enc) == set(dec) and enc == dec and
            list(enc.values()) == values and re.findall(r"return \.(\w+)", codec) == list(dec),
            f"Manual literal codec mismatch: {name}")
    Require("fail std.json.Bad" in codec and "fn absent()" in codec, f"Unrecognized literal not rejected: {name}")
    counts["manualLiteralDomains"] += 1
    return counts


def FindTags(source, target, tags):
    """Resolve the originating target record tag field, independent of emitter tag selection."""
    if target is None or target["mode"] != "record":
        return set()
    module, name = target["key"].rsplit(".", 1)
    resolved = source.Resolve(module, name)
    if not resolved or resolved[2] != "class":
        return set()
    fields = ClassFields(source, resolved[0], resolved[3])
    return {field["wire"] for field in fields.values() if field["required"] and
            any(domain == tags for domain in LiteralDomains(source, field["module"], field["annotation"]))}


def CheckUnion(native, row, by_name=None, source=None):
    name = row["blood"]
    body = native.Block("enum", name)
    codec = native.Codec(name)
    Require(body is not None and codec is not None, f"Missing union codec: {name}")
    arms = {}
    for line in body.splitlines():
        if not line.strip():
            continue
        m = re.fullmatch(r"\s*(\w+)\((.*)\),\s*", line)
        Require(m is not None and m[1] not in arms, f"Unexpected generated union arm: {name}: {line}")
        arms[m[1]] = Compact(m[2])
    expected = {a["variant"]: Compact(a["blood"]) for a in row["arms"]}
    Require(list(arms.items()) == list(expected.items()), f"Union arm name/type/order mismatch: {name}")
    encoded = re.findall(r'\.(\w+)\(v\)\s*=>\s*v\.to_json\(', codec)
    Require(encoded == list(arms), f"Union encoder mismatch: {name}")
    tags = [tag for a in row["arms"] for tag in a["wireTags"]]
    tagged = all(a["wireTags"] for a in row["arms"]) and len(set(tags)) == len(tags)
    prior_start = -1
    tag_fields = set()
    for arm in row["arms"]:
        variant, typ = arm["variant"], arm["blood"]
        m = re.search(r"(?m)^\s*.*std\.json\.decode<" + re.escape(typ) + r">\(raw\).*return \." +
                      re.escape(variant) + r"\(move value\).*$", codec)
        Require(m is not None and m.start() > prior_start, f"Union decoder target/order mismatch: {name}.{variant}")
        prior_start = m.start()
        if arm["wireTags"] and source is not None:
            found = FindTags(source, by_name.get(typ), arm["wireTags"])
            Require(found, f"Cannot verify source-defined required tag: {name}.{variant}")
            tag_fields.update(found)
        if tagged:
            for tag in arm["wireTags"]:
                Require(f"kind == .Some({json.dumps(tag)})" in m.group(0),
                        f"Explicit union discriminator mismatch: {name}.{variant}")
    if tagged and source is not None:
        Require(len(tag_fields) == 1 and f'obj.get_view({json.dumps(next(iter(tag_fields)))})' in codec,
                f"Wrong union discriminator field: {name}")
    Require(re.findall(r"return \.(\w+)\(move value\)", codec) == list(arms) and
            "fail std.json.Bad" in codec and "fn absent()" in codec, f"Union unknown case not rejected: {name}")
    return Counter(unions=1, unionArms=len(arms), tagOccurrences=len(tags), explicitlyTaggedUnions=int(tagged))


def CheckTransparent(native, row):
    name = row["blood"]
    field = native.Fields(name)
    types = {"CommonTypedFunctionParameters": "Map<str,std.json.Value>",
             "CommonTypedMetadata": "Map<str,str>",
             "CommonTypedReasoningEffort": "Option<CommonTypedReasoningEffortValue>"}
    Require(name in types and field == [Field("value", "value", types[name], None, False)] and
            re.search(r"@std\.Json\(transparent\)\s*pub struct " + re.escape(name) + r"\s*\{", native.source),
            f"Transparent wrapper mismatch: {name}")
    return Counter(transparentAliases=1)


def AuditNative(native, catalog, source):
    by_name = {row["blood"]: row for row in catalog["models"] + catalog["reusedModels"]}
    Require(len(by_name) == len(catalog["models"]) + len(catalog["reusedModels"]), "Duplicate Common catalog binding")
    counts = Counter()
    for row in by_name.values():
        mode = row["mode"]
        if mode == "record" and "fields" in row:
            counts.update(CheckRecord(native, row))
        elif mode == "record":
            # Reused broad ModelDeleted: validate wire keys, not its open object string.
            fields = native.Fields(row["blood"])
            module, name = row["key"].rsplit(".", 1)
            resolved = source.Resolve(module, name)
            original = ClassFields(source, resolved[0], resolved[3])
            Require({field.wire for field in fields} == {field["wire"] for field in original.values()},
                    f"Reused native record wire keys mismatch: {row['blood']}")
            counts.update(reusedBroadRecords=1, reusedBroadWireFields=len(fields))
        elif mode == "literal":
            counts.update(CheckLiteral(native, row))
        elif mode == "union":
            counts.update(CheckUnion(native, row, by_name, source))
        elif mode == "transparent":
            counts.update(CheckTransparent(native, row))
        else:
            raise ValueError(f"Unsupported Common codec mode: {mode}")
    return counts


def Main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", type=Path, required=True)
    cli.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    args = cli.parse_args()
    catalog_path = args.repo / "docs/CommonTypedAI.json"
    AuditUpstream(args.archive, catalog_path, args.repo)
    counts = AuditNative(NativeSource.Read(args.repo), json.loads(catalog_path.read_text(encoding="utf-8")), Source(args.archive))
    print(json.dumps(dict(counts), sort_keys=True))
    print("Actual native declarations and generated codec clauses checked; compiler/fixture and behavioral evidence remain separate.")


if __name__ == "__main__":
    Main()
