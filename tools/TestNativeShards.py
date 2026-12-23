#!/usr/bin/env python3
"""Run every explicit SDK native test in bounded, exact-name, disjoint shards.

Compiler choice lists are checked against the source declarations; no test can
silently disappear. Reports are written to a new caller-specified directory.
This is an offline test runner, not a network, deployment or CI workflow.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path


def SourceFiles(repo: Path) -> list[Path]:
    files: list[Path] = []
    for base in ("src", "tests"):
        folder = repo / base
        if not folder.is_dir():
            raise ValueError(f"Missing SDK source directory: {base}")
        for path in sorted(folder.rglob("*.blood")):
            if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(repo.resolve()):
                raise ValueError(f"Unsafe SDK source path: {path.name}")
            files.append(path)
    return sorted(files)


def Inventory(repo: Path) -> list[str]:
    names: list[str] = []
    for path in SourceFiles(repo):
        source = path.read_text(encoding="utf-8")
        declarations = re.findall(r'^\s*test\s+', source, re.M)
        candidates = list(re.finditer(r'^\s*test\s+("(?:[^"\\]|\\.)*")', source, re.M))
        if len(declarations) != len(candidates):
            raise ValueError(f"Unsupported test declaration syntax: {path.relative_to(repo)}")
        if not candidates:
            continue
        namespaces = re.findall(r'^namespace\s+([\w.]+)', source, re.M)
        if len(namespaces) != 1:
            raise ValueError(f"Expected one namespace: {path.relative_to(repo)}")
        for test in candidates:
            names.append(f"{namespaces[0]}.{json.loads(test.group(1))}")
    if not names or len(set(names)) != len(names):
        raise ValueError("SDK test inventory is empty or contains duplicate names")
    return sorted(names)


def Fingerprint(repo: Path) -> str:
    digest = hashlib.sha256()
    paths = SourceFiles(repo)
    for name in ("package.blood", "package.lock", "workspace.blood"):
        path = repo / name
        if not path.is_file() or path.is_symlink():
            raise ValueError(f"Required manifest missing: {name}")
        paths.append(path)
    for path in sorted(paths):
        digest.update(path.relative_to(repo).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def ValidateShard(report: dict, selected: list[str], seen: set[str], graph: dict[str, str]) -> tuple[int, int]:
    choices = report.get("choices", [])
    actual = [choice["name"] for choice in choices]
    if (report.get("ok") is not True or len(selected) != len(actual) or set(selected) != set(actual)
        or len(set(actual)) != len(actual) or set(actual) & seen
        or report.get("passed") != len(selected)
        or any(report.get(key, 0) != 0 for key in ("failed", "skipped", "refused"))
        or any(choice.get("engine") != "native" or choice.get("refusal") for choice in choices)):
        raise ValueError("Native choices/results do not exactly match the requested shard")
    for key in ("head", "compiler_hash"):
        value = report.get(key)
        if not isinstance(value, str) or not value:
            raise ValueError(f"Missing compiler graph identifier: {key}")
        if key in graph and graph[key] != value:
            raise ValueError("Compiler graph changed between shards")
        graph[key] = value
    executed, cached = report.get("executed"), report.get("cached")
    if type(executed) is not int or type(cached) is not int or min(executed, cached) < 0 or executed + cached != len(actual):
        raise ValueError("Native test execution/cache counts do not match the selected shard")
    seen.update(actual)
    return executed, cached


def Verify(repo: Path, blood: str, report_dir: Path, chunk: int) -> dict:
    if not 1 <= chunk <= 500:
        raise ValueError("Shard size must be in 1..500")
    repository = repo.resolve()
    expected = Inventory(repository)
    start = Fingerprint(repository)
    report_dir.mkdir(parents=True, exist_ok=False)
    (report_dir / "Inventory.json").write_text(json.dumps(expected, indent=2) + "\n", encoding="utf-8")
    graph: dict[str, str] = {}
    seen: set[str] = set()
    executed = cached = 0

    def Shard(selected: list[str]) -> None:
        nonlocal executed, cached
        started = time.monotonic()
        args = [blood, "--json", "test", "--exact", "--all-reaching", "--engine", "native"]
        for name in selected:
            args.extend(["-k", name])
        process = subprocess.run(args, cwd=repository, capture_output=True, text=True, encoding="utf-8", errors="strict")
        if process.returncode in (137, -9) and len(selected) > 1:
            middle = len(selected) // 2
            print(f"Memory-limited shard {len(selected)}; splitting, not counting interrupted run", flush=True)
            Shard(selected[:middle]); Shard(selected[middle:]); return
        part = report_dir / f"Part{len(seen):05d}.json"
        part.write_text(process.stdout, encoding="utf-8")
        if process.returncode:
            raise RuntimeError(f"Native shard exited {process.returncode}; inspect {part.name}")
        report = json.loads(process.stdout)
        fresh, prior = ValidateShard(report, selected, seen, graph)
        executed += fresh; cached += prior
        print(f"Verified {len(seen)}/{len(expected)} native tests ({fresh} fresh, {prior} cached; {time.monotonic()-started:.1f}s)", flush=True)

    for index in range(0, len(expected), chunk):
        Shard(expected[index:index+chunk])
    if seen != set(expected) or executed + cached != len(expected) or Fingerprint(repository) != start:
        raise ValueError("SDK declarations, test accounting or source bytes changed during the gate")
    summary = {**graph, "sourceSha256": start, "total": len(expected), "passed": len(seen),
               "executed": executed, "cached": cached, "failed": 0, "skipped": 0,
               "refused": 0, "engine": "native",
               "method": "exact compiler-native choices matched one-to-one to explicit SDK source declarations"}
    (report_dir / "Summary.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--blood", default="blood", help="Pinned local compiler executable")
    parser.add_argument("--report-dir", type=Path, required=True, help="New output directory for exact test reports")
    parser.add_argument("--chunk", type=int, default=160)
    options = parser.parse_args()
    Verify(options.repo, options.blood, options.report_dir, options.chunk)


if __name__ == "__main__":
    main()
