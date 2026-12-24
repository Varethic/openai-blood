#!/usr/bin/env python3
"""Run Linux directory-consumer tests with the SDK's pre-fetched, pinned Blood dependencies."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

def Main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blood", default="blood", help="Path to the pinned Blood compiler")
    parser.add_argument("--sdk", default=str(Path(__file__).resolve().parents[2]), help="SDK root")
    args = parser.parse_args()
    checkout = Path(args.sdk).resolve()
    if not (checkout / ".blood/pkgs").is_dir():
        parser.error("The local locked dependency cache is missing. Run the normal project setup first.")
    with tempfile.TemporaryDirectory(prefix="OpenaiBloodDirectoryFixture") as temp:
        scratch = Path(temp)
        (scratch / "sdk").mkdir()
        (scratch / "fixture").mkdir()
        shutil.copyfile(checkout / "package.blood", scratch / "sdk/package.blood")
        shutil.copyfile(checkout / "package.lock", scratch / "package.lock")
        for file in (checkout / "src").rglob("*.blood"):
            if file.is_symlink() or not file.resolve().is_relative_to(checkout / "src"):
                parser.error("Unexpected symlink in SDK source")
            to = scratch / "sdk" / file.relative_to(checkout)
            to.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(file, to)
        shutil.copytree(checkout / ".blood/pkgs", scratch / ".blood/pkgs")
        workspace = (checkout / "workspace.blood").read_text().replace('members: ["."]', 'members: ["sdk", "fixture"]')
        if 'members: ["sdk", "fixture"]' not in workspace:
            parser.error("Unexpected SDK workspace member layout; review this test before running")
        (scratch / "workspace.blood").write_text(workspace)
        (scratch / "fixture/package.blood").write_text(
            'Package {\n    name: "fixture"\n'
            '    ffi: Ffi { symbols: ["open", "openat", "close", "read", "fstat", "fstatat", "lstat", "getdents64", "lseek", "symlink"] }\n'
            '    deps: [Dep { name: "openai", source: .Path { path: "../sdk" }, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }, '
            'Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }]\n}\n')
        src = Path(__file__).with_name("Fixtures") / "AgentDirectoryFixture.blood.in"
        shutil.copyfile(src, scratch / "fixture/Directory.blood")
        upload = src.with_name("AgentLocalPathStageFixture.blood.in")
        shutil.copyfile(upload, scratch / "fixture/UploadPath.blood")
        # The fixture talks to a local HTTP stub and uses private TempDir paths.
        # No API key, endpoint, .env or user's files are needed.
        subprocess.run([args.blood, "check"], cwd=scratch, check=True)
        subprocess.run([args.blood, "--frozen", "test", "-k", "Agent directory"], cwd=scratch, check=True)

if __name__ == "__main__":
    Main()
