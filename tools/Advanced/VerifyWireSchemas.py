#!/usr/bin/env python3
"""Run all pinned wire-schema fixtures in a local native package using SDK source unchanged."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

def Main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blood", default="blood", help="Path to pinned Blood compiler")
    parser.add_argument("--sdk", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    checkout = args.sdk.resolve()
    variants = ["src/Models/Advanced/WireValidation.blood",
                "docs/AdvancedWireSchemas.json",
                "tools/Advanced/Fixtures/WireSchemaSamples.json",
                "tools/Advanced/Fixtures/WireValidationSourceFixture.blood.in"]
    for relative in variants:
        file = checkout / relative
        if not file.is_file() or file.is_symlink() or not file.resolve().is_relative_to(checkout):
            parser.error("Missing or unexpected SDK fixture path: " + relative)
    with tempfile.TemporaryDirectory(prefix="OpenaiBloodWireFixture") as tmp:
        root = Path(tmp)
        (root / "src").mkdir()
        (root / "tests").mkdir()
        (root / "fixtures").mkdir()
        (root / "package.blood").write_text('Package { name: "openai", version: "0.0.0" }\n')
        (root / "workspace.blood").write_text('Workspace { members: ["."], toolchain: "0.0.20" }\n')
        for source, target in zip(variants, ["src/WireValidation.blood",
                "fixtures/AdvancedWireSchemas.json", "fixtures/WireSchemaSamples.json",
                "tests/WireValidationSourceFixture.blood"]):
            shutil.copyfile(checkout / source, root / target)
        # No external package dependencies, provider endpoints, credentials, or user files.
        subprocess.run([args.blood, "check"], cwd=root, check=True)
        subprocess.run([args.blood, "test", "-k", "Every pinned Advanced wire schema"], cwd=root, check=True)
        subprocess.run([args.blood, "lint"], cwd=root, check=True)
    counts = json.loads((checkout / variants[2]).read_text(encoding="utf-8"))["expected"]
    total = sum(counts.values()) + counts["extra"] + counts["tagged"]
    print(f"{total:,} pinned source-derived validation checks passed ({counts['positive']:,} named schemas).")

if __name__ == "__main__":
    Main()
