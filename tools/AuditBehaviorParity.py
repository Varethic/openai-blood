#!/usr/bin/env python3
"""Check a conservative, test-declaration-based crosswalk against pinned sources."""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import tarfile

PIN = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"
ARCHIVE_SHA = "8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949"
STATUSES = ("verified-equivalent", "verified-alternate", "partial", "missing", "unverified", "not-applicable")


def Sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def Canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def Inventory(archive: Path) -> tuple[dict, set[str]]:
    if Sha(archive.read_bytes()) != ARCHIVE_SHA:
        raise ValueError("Pinned upstream archive checksum differs")
    files: set[str] = set()
    result = {}
    prefix = "openai-python-" + PIN + "/"
    with tarfile.open(archive, "r:gz") as source:
        for entry in source:
            if not entry.isfile():
                continue
            if not entry.name.startswith(prefix) or ".." in PurePosixPath(entry.name).parts:
                raise ValueError("Unexpected upstream archive name")
            name = entry.name[len(prefix):]
            if name in files:
                raise ValueError("Duplicate upstream archive path")
            files.add(name)
            if not name.startswith("tests/") or not name.endswith(".py"):
                continue
            stream = source.extractfile(entry)
            if stream is None:
                raise ValueError("Cannot read upstream test file")
            tree = ast.parse(stream.read(), filename=name)

            def Visit(body: list, classes: tuple = ()) -> None:
                for item in body:
                    if isinstance(item, ast.ClassDef):
                        Visit(item.body, (*classes, item.name))
                    elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith("test_"):
                        key = "::".join((name, *classes, item.name))
                        if key in result:
                            raise ValueError(f"Duplicate upstream test declaration: {key}")
                        decorators = [ast.unparse(d) for d in item.decorator_list]
                        result[key] = {"mode": "async" if isinstance(item, ast.AsyncFunctionDef) else "sync",
                                       "parametrized": any("parametrize" in d for d in decorators),
                                       "file": name, "line": item.lineno}
                    elif isinstance(item, (ast.If, ast.Try, ast.With, ast.Match)):
                        if any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_") for n in ast.walk(item)):
                            raise ValueError(f"Conditional test definitions require explicit inventory support: {name}")

            Visit(tree.body)
    if not result:
        raise ValueError("Empty upstream test denominator")
    return dict(sorted(result.items())), files


def BloodInventory(repo: Path) -> dict[str, set[str]]:
    symbols: dict[str, set[str]] = defaultdict(set)
    paths: set[str] = set()
    for folder in (repo / "tests", repo / "src"):
        for path in sorted(folder.rglob("*.blood")):
            if path.is_symlink() or not path.resolve().is_relative_to(repo.resolve()):
                raise ValueError("Unsafe SDK source path")
            text = path.read_text(encoding="utf-8")
            namespace = re.findall(r"^namespace\s+([\w.]+)", text, re.M)
            matches = list(re.finditer(r'^\s*test\s+("(?:[^"\\]|\\.)*")', text, re.M))
            if len(re.findall(r"^\s*test\s+", text, re.M)) != len(matches):
                raise ValueError(f"Unsupported native test declaration syntax: {path.relative_to(repo)}")
            if matches and len(namespace) != 1:
                raise ValueError(f"Expected a namespace in native test file: {path.relative_to(repo)}")
            for match in matches:
                name = json.loads(match.group(1))
                identity = path.relative_to(repo).as_posix() + "::" + name
                if identity in paths:
                    raise ValueError("Duplicate native test declaration")
                paths.add(identity)
                for alias in (identity, name, f"{namespace[0]}.{name}"):
                    symbols[alias].add(identity)
    return symbols


def ReadRows(path: Path) -> list[dict]:
    document = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(document, list):
        return document
    for key in ("pin", "reference", "upstreamCommit"):
        if key in document and document[key] != PIN:
            raise ValueError(f"Wrong upstream pin: {path.name}")
    rows = document.get("rows")
    if not isinstance(rows, list):
        raise ValueError(f"Missing evidence rows: {path.name}")
    return rows


def Normalize(rows: list[dict], inventory: dict, files: set[str], blood: dict[str, set[str]]) -> dict:
    reviewed = {}
    for raw in rows:
        key = raw["upstream"]
        if key not in inventory or key in reviewed:
            raise ValueError(f"Unknown or duplicate upstream test ID: {key}")
        status = raw["status"]
        if status in ("N/A", "n/a"):
            status = "not-applicable"
        if status not in STATUSES:
            raise ValueError(f"Unknown classification: {status}")
        evidence, limits = raw.get("evidence"), raw.get("limitations")
        if not isinstance(evidence, str) or not evidence.strip() or not isinstance(limits, str) or not limits.strip():
            raise ValueError(f"Evidence and limitations required: {key}")
        references = raw.get("bloodTests", [])
        if not isinstance(references, list):
            raise ValueError(f"Native fixture references must be a list: {key}")
        exact = set()
        for name in references:
            matches = blood.get(name, set())
            if len(matches) != 1:
                raise ValueError(f"Unknown or ambiguous Blood test: {key} / {name}")
            exact.update(matches)
        if status.startswith("verified-") and not exact:
            raise ValueError(f"Verified behavior requires an actual native fixture reference: {key}")
        sources = sorted(set(raw.get("sources", [])))
        if any(source not in files for source in sources):
            raise ValueError(f"Evidence points to unpinned source: {key}")
        reviewed[key] = {"upstream": key, "upstreamMode": inventory[key]["mode"],
                         "upstreamParametrized": inventory[key]["parametrized"], "status": status,
                         "bloodTests": sorted(exact),
                         "evidenceLane": "native Linux offline fixture (mock transport or pure/stateful logic; no live inference)" if exact else "source review only; no completed native fixture mapped",
                         "evidence": evidence, "limitations": limits, "sources": sources}
    return dict(sorted(reviewed.items()))


def ReadSourceCases(path: Path) -> list[dict]:
    document = json.loads(path.read_text(encoding="utf-8"))
    rows = document if isinstance(document, list) else document.get("sourceCases", [])
    if not isinstance(rows, list):
        raise ValueError(f"Source cases must be a list: {path.name}")
    return rows


def NormalizeSourceCases(rows: list[dict], files: set[str], blood: dict[str, set[str]]) -> list[dict]:
    identities = {}
    inputs = []
    for row in rows:
        identifier = row.get("id")
        if not isinstance(identifier, str) or not identifier or identifier in identities or not row.get("sources"):
            raise ValueError("Source obligation requires a unique ID and pinned source location")
        identities[identifier] = {"mode": "source-only", "parametrized": False}
        inputs.append({**row, "upstream": identifier})
    normalized = Normalize(inputs, identities, files, blood)
    result = []
    for identifier, row in normalized.items():
        row.pop("upstream")
        row.pop("upstreamMode")
        row.pop("upstreamParametrized")
        result.append({"id": identifier, **row})
    return result


def FixtureFingerprint(repo: Path, rows: list[dict]) -> dict:
    names = sorted({reference.split("::", 1)[0] for row in rows for reference in row["bloodTests"]})
    records = []
    for name in names:
        path = repo / name
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(repo.resolve()):
            raise ValueError(f"Unsafe or missing fixture path: {name}")
        records.append({"path": name, "sha256": Sha(path.read_bytes())})
    return {"count": len(names), "sha256": Sha(Canonical(records))}


def Summarize(inventory: dict, reviewed: dict) -> dict:
    def Counts(keys: list[str]) -> dict:
        counts = Counter(reviewed[key]["status"] if key in reviewed else "not-reviewed" for key in keys)
        result = {name: counts[name] for name in (*STATUSES, "not-reviewed")}
        denominator = len(keys) - counts["not-applicable"]
        equivalent = counts["verified-equivalent"]
        alternate = counts["verified-alternate"]
        result.update({"total": len(keys), "reviewed": len(keys) - counts["not-reviewed"],
                       "applicableOrUnknown": denominator, "partialWithFixtures": sum(
                           key in reviewed and reviewed[key]["status"] == "partial" and bool(reviewed[key]["bloodTests"]) for key in keys),
                       "strictVerifiedPercent": round(100 * equivalent / denominator, 6) if denominator else None,
                       "verifiedIncludingAlternatePercent": round(100 * (equivalent + alternate) / denominator, 6) if denominator else None})
        return result

    groups = {"Generated API resources": [], "Library tests": [], "Other tests and examples": []}
    for key in inventory:
        if key.startswith("tests/api_resources/"):
            groups["Generated API resources"].append(key)
        elif key.startswith("tests/lib/"):
            groups["Library tests"].append(key)
        else:
            groups["Other tests and examples"].append(key)
    return {"inventorySha256": Sha(Canonical(inventory)), "upstreamFiles": len({v["file"] for v in inventory.values()}),
            "syncDefinitions": sum(v["mode"] == "sync" for v in inventory.values()),
            "asyncDefinitions": sum(v["mode"] == "async" for v in inventory.values()),
            "directParametrizedDefinitions": sum(v["parametrized"] for v in inventory.values()),
            "overall": Counts(list(inventory)), "groups": {name: Counts(keys) for name, keys in groups.items()}}


def Main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream-archive", type=Path, required=True)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--evidence", type=Path, action="append")
    parser.add_argument("--source-cases", type=Path, action="append", help="Separate source-derived obligations; excluded from test-definition percentages")
    parser.add_argument("--write-ledger", type=Path, help="Write a new canonical evidence ledger; never overwrites a file")
    options = parser.parse_args()
    paths = options.evidence or [options.repo / "docs/BehaviorEvidence.json"]
    inventory, files = Inventory(options.upstream_archive)
    blood = BloodInventory(options.repo)
    reviewed = Normalize([row for path in paths for row in ReadRows(path)], inventory, files, blood)
    source_paths = options.source_cases or ([] if options.evidence is not None else paths)
    source_cases = NormalizeSourceCases([row for path in source_paths for row in ReadSourceCases(path)], files, blood)
    report = Summarize(inventory, reviewed)
    report["referencedFixtureFiles"] = FixtureFingerprint(options.repo, [*reviewed.values(), *source_cases])
    source_counts = Counter(case["status"] for case in source_cases)
    report["sourceOnlyCases"] = {"total": len(source_cases), **{status: source_counts[status] for status in STATUSES}}
    if options.evidence is None:
        stored = json.loads(paths[0].read_text(encoding="utf-8"))
        if stored.get("summary") != report or stored.get("archiveSha256") != ARCHIVE_SHA:
            raise ValueError("Stored audit summary or archive pin differs from recomputation")
    if options.write_ledger:
        document = {"schemaVersion": 1, "pin": PIN, "archiveSha256": ARCHIVE_SHA,
                    "summary": report, "rows": list(reviewed.values()), "sourceCases": source_cases}
        with options.write_ledger.open("x", encoding="utf-8", newline="\n") as output:
            output.write(json.dumps(document, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    Main()
