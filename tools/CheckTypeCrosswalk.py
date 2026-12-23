"""Audit the pinned upstream reference denominator and source-qualified bindings.

This checks exact import resolution, committed declarations and ledger partitions;
it deliberately does not establish complete Python behavior or field equivalence.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import tarfile

from GenerateTypedResponses import Pin, Source

ArchiveSha256 = "8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949"
Declaration = re.compile(r"(?m)^pub\s+(?:struct|enum|type)\s+([A-Za-z][A-Za-z0-9]*)\b")


def IndexedReferences(archive: Path) -> set[str]:
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != ArchiveSha256:
        raise ValueError("Upstream archive SHA256 differs from the audited public pin")
    refs: set[str] = set()
    indexes = 0
    with tarfile.open(archive) as source:
        for member in source.getmembers():
            if not member.isfile() or not member.name.endswith("/api.md"):
                continue
            indexes += 1
            text = source.extractfile(member).read().decode("utf-8")
            for block in re.findall(r"```python\s*\n(.*?)\n```", text, re.S):
                for node in ast.walk(ast.parse(block)):
                    if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("openai.types"):
                        for alias in node.names:
                            ref = node.module + "." + alias.name
                            # Index sections can repeat a re-exported name.
                            # The denominator is distinct module-qualified names.
                            refs.add(ref)
    if indexes != 6 or len(refs) != 1252 or len({ref.rsplit(".", 1)[0] for ref in refs}) != 40:
        raise ValueError("Pinned API index denominator changed unexpectedly")
    return refs


class Repository:
    def __init__(self, root: Path, ref: str | None):
        self.root = root.resolve()
        self.ref = ref
        if ref is not None:
            self.commit = self.Git("rev-parse", "--verify", ref + "^{commit}").strip()
            if not re.fullmatch(r"[0-9a-f]{40,64}", self.commit):
                raise ValueError("Invalid commit")
        else:
            self.commit = "working tree (not a committed-release assertion)"

    def Git(self, *args: str) -> str:
        result = subprocess.run(["git", "-C", str(self.root), *args], check=True,
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, encoding="utf-8")
        return result.stdout

    def Path(self, rel: str) -> Path:
        pure = PurePosixPath(rel)
        if pure.is_absolute() or ".." in pure.parts or not pure.parts:
            raise ValueError(f"Invalid repository-relative path: {rel}")
        file = (self.root / rel).resolve()
        if not file.is_relative_to(self.root):
            raise ValueError(f"Path escapes repository: {rel}")
        return file

    def Read(self, rel: str) -> str:
        path = self.Path(rel)
        if self.ref is not None:
            return self.Git("show", f"{self.commit}:{rel}")
        return path.read_text(encoding="utf-8")

    def Has(self, rel: str) -> bool:
        self.Path(rel)
        try:
            if self.ref is not None:
                self.Git("cat-file", "-e", f"{self.commit}:{rel}")
                return True
            return self.Path(rel).is_file()
        except subprocess.CalledProcessError:
            return False

    def Declarations(self) -> set[str]:
        if self.ref is not None:
            text = self.Git("grep", "-h", "-E", "^pub (struct|enum|type) [A-Za-z]", self.commit, "--", "src")
            return set(Declaration.findall(text))
        names=set()
        for path in (self.root / "src").rglob("*.blood"):
            names.update(Declaration.findall(path.read_text(encoding="utf-8")))
        return names


def Canonical(source: Source, ref: str) -> str:
    mod, name = ref.rsplit(".", 1)
    resolved = source.Resolve(mod, name)
    if not resolved:
        raise ValueError(f"Cannot resolve public import {ref}")
    return resolved[0] + "." + resolved[1]


def Audit(repo: Repository, archive: Path, require_alternates: bool, alternate_candidate:Path|None=None) -> None:
    expected = IndexedReferences(archive)
    source = Source(archive)
    index = json.loads(repo.Read("docs/DirectTypeBindings.json"))
    if index["upstreamCommit"] != Pin or index["typeReferenceCount"] != len(expected):
        raise ValueError("Mismatched upstream pin or type denominator")
    known = repo.Declarations()
    direct = {}
    used = set()
    canonical_used = set()
    canonical_duplicates = set()
    for row in index["directMappings"]:
        ref = row["upstream"]
        binding = row["binding"]
        if ref not in expected or ref in direct or binding in used:
            raise ValueError(f"Invalid or duplicated direct row {ref}: {binding}")
        canonical=Canonical(source,ref)
        if canonical != row["canonical"]:
            raise ValueError(f"Canonical import mismatch: {ref}")
        if canonical in canonical_used:canonical_duplicates.add(canonical)
        canonical_used.add(canonical)
        if binding not in known:
            raise ValueError(f"Missing declared Blood binding: {ref} -> {binding}")
        direct[ref] = row
        used.add(binding)
    rest = index["notDirectlyMappedReferences"]
    if len(set(rest)) != len(rest) or set(rest) & set(direct) or set(rest) | set(direct) != expected:
        raise ValueError("Direct/non-direct references do not partition the exact pin")
    if len(direct) != index["directBindingCount"]:
        raise ValueError("Direct mapping count drift")
    if index.get("canonicalUniqueDirect") and canonical_duplicates:
        raise ValueError("Direct ledger repeats canonical aliases: "+", ".join(sorted(canonical_duplicates)))
    print(f"Commit: {repo.commit}")
    print(f"Pinned public names: {len(expected)}")
    print(f"Exact canonical imports and unique direct declarations: {len(direct)}/{len(direct)}")
    if canonical_duplicates:
        print(f"Historical inventory uses distinct declaration names for {len(canonical_duplicates)} repeated canonical source definitions; newer audits reconcile such re-exports as alternates.")
    remaining = set(rest)
    if alternate_candidate is None and not repo.Has("docs/AlternateTypeBindings.json"):
        if require_alternates:
            raise ValueError("Alternate type ledger is required but absent")
        print(f"{len(remaining)} references outside direct named mappings; an alternate ledger was not supplied")
    else:
        if alternate_candidate is not None:
            print("Auditing alternate candidate file, not a representation of committed alternate ledger bytes.")
            ledger=json.loads(alternate_candidate.read_text(encoding="utf-8"))
        else:
            ledger=json.loads(repo.Read("docs/AlternateTypeBindings.json"))
        if ledger["upstreamCommit"]!=Pin or ledger["typeReferenceCount"]!=len(expected):
            raise ValueError("Alternate ledger pin/denominator drift")
        alternative={}
        for row in ledger["alternateMappings"]:
            ref=row["upstream"]
            if ref not in remaining or ref in alternative:
                raise ValueError(f"Invalid or duplicate alternate {ref}")
            if Canonical(source,ref)!=row["canonical"]:
                raise ValueError(f"Canonical alternate import mismatch: {ref}")
            if not row.get("representation") or not row.get("limitations") or not row.get("evidence"):
                raise ValueError(f"Alternate must include representation, evidence and limitations: {ref}")
            targets=row.get("declaredTargets",[])
            if len(set(targets))!=len(targets) or any(target not in known for target in targets):
                raise ValueError(f"Unverified declared alternate target: {ref}")
            if not targets and not row.get("builtinRepresentation"):
                raise ValueError(f"Alternate has no declared or explicit built-in representation: {ref}")
            for path in row["evidence"]:
                if not repo.Has(path):
                    raise ValueError(f"Missing committed alternate evidence: {ref}: {path}")
            alternative[ref]=row
        unresolved=ledger["unreconciledReferences"]
        if len(set(unresolved))!=len(unresolved) or set(unresolved)&set(alternative) or set(unresolved)|set(alternative)!=remaining:
            raise ValueError("Alternate/unreconciled references do not partition the non-direct names")
        if len(alternative)!=ledger["alternateBindingCount"]:
            raise ValueError("Alternate count drift")
        for ref in unresolved:
            Canonical(source,ref)
        print(f"Verified canonical alternate references and declared targets/evidence: {len(alternative)}")
        print(f"Unreconciled indexed references: {len(unresolved)}")
        if unresolved:
            for ref in unresolved:
                print(f"  {ref}")
    print("A mapped declaration or representation is not proof of complete field, coercion, helper or live API parity.")


def Main() -> None:
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", type=Path, required=True)
    cli.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    cli.add_argument("--ref", default="HEAD")
    cli.add_argument("--worktree", action="store_true", help="Explicitly audit a candidate working tree instead of its commit")
    cli.add_argument("--require-alternates", action="store_true")
    cli.add_argument("--alternate-candidate",type=Path,help="Audit proposed alternate ledger against selected source; do not claim ledger itself is committed")
    args=cli.parse_args()
    Audit(Repository(args.repo,None if args.worktree else args.ref),args.archive,args.require_alternates,args.alternate_candidate)


if __name__=="__main__":
    Main()
