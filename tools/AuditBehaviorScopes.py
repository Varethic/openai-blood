#!/usr/bin/env python3
"""Stratify the pinned behavior review inventory; never infer SDK parity."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import tarfile

from AuditBehaviorParity import (
    ARCHIVE_SHA, PIN, BloodInventory, FixtureFingerprint, Inventory, Normalize,
    NormalizeSourceCases, ReadRows, ReadSourceCases, Summarize,
)

EXAMPLE_PROGRAM_TEST = "tests/test_example_programs.py"
PYTHON_REPOSITORY_WORKFLOW = "tests/test_uv_workflows.py"
SCOPES = (
    "sdk-resource-generated",
    "sdk-library-candidates",
    "sdk-cross-cutting-candidates",
    "example-app",
    "python-repository-workflow",
)


def SourceScope(name: str, source: bytes) -> tuple[str, str]:
    """Module-scope inventory classification, not per-assertion applicability."""
    if name == EXAMPLE_PROGRAM_TEST:
        return "example-app", "Tests execute/inspect example programs under examples/."
    if name == PYTHON_REPOSITORY_WORKFLOW:
        return "python-repository-workflow", "Pinned Python UV, lockfile, packaging/security workflow tests."
    tree = ast.parse(source, filename=name)
    for node in ast.walk(tree):
        imports = []
        if isinstance(node, ast.ImportFrom) and node.level == 0:
            imports = [node.module or ""]
        elif isinstance(node, ast.Import):
            imports = [alias.name for alias in node.names]
        if any(name == "examples" or name.startswith("examples.") for name in imports):
            return "example-app", "Explicit examples or examples.* import in the test module."
    if name.startswith("tests/api_resources/"):
        return "sdk-resource-generated", "Generated resource test declaration."
    if name.startswith("tests/lib/"):
        return "sdk-library-candidates", "Specialized SDK library test declaration."
    return "sdk-cross-cutting-candidates", "Other test declaration; SDK-facing candidate pending assertion-level review."


def ScopedCounts(keys: list[str], reviewed: dict) -> dict:
    # Use the exact original status rubric; N/A only where explicitly proved by review.
    counts = {name:0 for name in ("verified-equivalent","verified-alternate","partial","missing","unverified","not-applicable","not-reviewed")}
    for key in keys:
        counts[reviewed.get(key, {}).get("status", "not-reviewed")] += 1
    total=len(keys)
    denominator=total-counts["not-applicable"]
    full=counts["verified-equivalent"]+counts["verified-alternate"]
    # This is not a statistical CI or an estimated coverage percentage. The
    # optimistic ceiling treats every non-missing remaining definition as
    # potentially verifiable, including partially reviewed obligations.
    rate=lambda n: round(100*n/denominator,6) if denominator else None
    return {**counts, "total":total, "reviewed":total-counts["not-reviewed"],
            "applicableOrUnknown":denominator,
            "strictWholeDefinitionFloorPercent":rate(counts["verified-equivalent"]),
            "wholeDefinitionFloorIncludingAlternatePercent":rate(full),
            "optimisticNonMissingCeilingPercent":rate(denominator-counts["missing"])}


def ScopeSummary(archive: Path, inventory: dict, reviewed: dict) -> dict:
    files=sorted({row["file"] for row in inventory.values()})
    prefix="openai-python-"+PIN+"/"
    classification={}
    with tarfile.open(archive,"r:gz") as tar:
        for name in files:
            member=tar.extractfile(prefix+name)
            if member is None: raise ValueError("Missing pinned test source "+name)
            scope,reason=SourceScope(name,member.read())
            classification[name]={"scope":scope,"reason":reason}
    keys={scope:[] for scope in SCOPES}
    for key,row in inventory.items():
        keys[classification[row["file"]]["scope"]].append(key)
    aggregate=[key for scope,values in keys.items() if scope.startswith("sdk-") for key in values]
    if sum(len(values) for values in keys.values()) != len(inventory): raise ValueError("Scope denominator drift")
    return {"pin":PIN,"archiveSha256":ARCHIVE_SHA,"totalInventory":len(inventory),
            "sdkFacingCandidateUniverse":ScopedCounts(aggregate,reviewed),
            "scopes":{scope:ScopedCounts(values,reviewed) for scope,values in keys.items()},
            "separatedFiles":[{"file":name,**classification[name]} for name in files if not classification[name]["scope"].startswith("sdk-")],
            "reviewCaveat":"Classification is module-level. Portable SDK assertions in example/repository tests remain visible separately and can be audited individually. SDK-facing candidates include internal and unreviewed declarations; they are not proven exclusively public behavior obligations.",
            "intervalCaveat":"The lower bound credits only wholly verified source test declarations. The optimistic non-missing ceiling is not a statistical interval, test count, estimated parity or coverage claim. It assumes all partially reviewed, unverified and unreviewed non-missing declarations may ultimately be verified. Actual semantic coverage is not identified by this count."}


def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream-archive",required=True,type=Path)
    parser.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--evidence",type=Path,help="Otherwise use the exact committed BehaviorEvidence.json")
    options=parser.parse_args()
    inventory,files=Inventory(options.upstream_archive)
    blood=BloodInventory(options.repo)
    ledger=options.evidence or options.repo/"docs/BehaviorEvidence.json"
    reviewed=Normalize(ReadRows(ledger),inventory,files,blood)
    source_cases=NormalizeSourceCases(ReadSourceCases(ledger),files,blood)
    original=json.loads(ledger.read_text(encoding="utf-8"))
    summary=Summarize(inventory,reviewed)
    if original.get("archiveSha256")!=ARCHIVE_SHA or original.get("summary",{}).get("overall")!=summary["overall"]:
        raise ValueError("Committed ledger summary or archive pin differs from recomputation")
    fingerprint=FixtureFingerprint(options.repo,[*reviewed.values(),*source_cases])
    if original["summary"].get("referencedFixtureFiles")!=fingerprint:
        raise ValueError("Referenced fixture fingerprint differs")
    result=ScopeSummary(options.upstream_archive,inventory,reviewed)
    result["ledgerSha256"]=hashlib.sha256(ledger.read_bytes()).hexdigest()
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    Main()
