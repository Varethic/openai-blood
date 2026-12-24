#!/usr/bin/env python3
"""Run all pinned operation JSON-shape fixtures using the actual SDK wire validator."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

def Main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blood",default="blood")
    parser.add_argument("--sdk",type=Path,default=Path(__file__).resolve().parents[2])
    args=parser.parse_args()
    sdk=args.sdk.resolve()
    version=re.search(r'(?m)^\s*toolchain:\s*"([0-9]+\.[0-9]+\.[0-9]+)"', (sdk/"workspace.blood").read_text(encoding="utf-8"))
    if not version:parser.error("Expected exact numerical Blood toolchain in SDK workspace")
    copies={
        "src/Models/Advanced/WireValidation.blood":"src/WireValidation.blood",
        "docs/AdvancedOperationWires.json":"fixtures/AdvancedWireSchemas.json",
        "tools/Advanced/Fixtures/OperationWireSamples.json":"fixtures/WireSchemaSamples.json",
        "tools/Advanced/Fixtures/WireValidationSourceFixture.blood.in":"tests/WireFixture.blood",
    }
    with tempfile.TemporaryDirectory(prefix="OpenaiOperationFixture") as temp:
        root=Path(temp)
        for source,dest in copies.items():
            file=sdk/source
            if file.is_symlink() or not file.is_file() or not file.resolve().is_relative_to(sdk):parser.error("Unexpected fixture path: "+source)
            target=root/dest
            target.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(file,target)
        (root/"package.blood").write_text('Package { name: "openai", version: "0.0.0" }\n')
        (root/"workspace.blood").write_text(f'Workspace {{ members: ["."], toolchain: "{version[1]}" }}\n')
        subprocess.run([args.blood,"check"],cwd=root,check=True)
        subprocess.run([args.blood,"test","-k","Every pinned Advanced wire schema"],cwd=root,check=True)
        subprocess.run([args.blood,"lint"],cwd=root,check=True)
    counts=json.loads((sdk/"tools/Advanced/Fixtures/OperationWireSamples.json").read_text(encoding="utf-8"))["expected"]
    print(f"Verified {sum(counts.values())+counts['extra']+counts['tagged']:,} source-derived request/result wire checks on Blood {version[1]}.")

if __name__=="__main__":Main()
