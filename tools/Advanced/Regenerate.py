#!/usr/bin/env python3
"""Regenerate or check advanced resources from a local copy of the pinned upstream archive."""
import argparse
import hashlib
import pathlib
import subprocess
import sys
import tarfile
import tempfile

Pin = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"
ArchiveDigest = "8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949"

def VerifySource(source, scratch):
    if source.is_dir():
        revision = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
        if revision != Pin:
            raise ValueError("OpenAI Python checkout does not match the pinned commit")
        dirty = subprocess.check_output(["git", "-C", str(source), "status", "--porcelain", "--", "api.md", "src/openai"], text=True)
        if dirty.strip():
            raise ValueError("The upstream API index or source has local edits; use a clean checkout")
        return source
    if not source.is_file() or hashlib.sha256(source.read_bytes()).hexdigest() != ArchiveDigest:
        raise ValueError("Expected an untouched source archive for the pinned upstream commit")
    prefix = "openai-python-" + Pin + "/"
    with tarfile.open(source, "r:gz") as archive:
        for member in archive:
            if not member.isfile() or not member.name.startswith(prefix):
                continue
            relative = pathlib.PurePosixPath(member.name[len(prefix):])
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("Unexpected source archive path")
            if str(relative) != "api.md" and not (relative.parts[:2] == ("src", "openai") and relative.suffix in (".py", ".md")):
                continue
            dest = scratch.joinpath(*relative.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            file = archive.extractfile(member)
            if file is None:
                raise ValueError("Archive source unavailable")
            dest.write_bytes(file.read())
    return scratch

def Run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=pathlib.Path, required=True, help="Clean pinned Git checkout or exact GitHub tar.gz; never downloaded automatically")
    dest = parser.add_mutually_exclusive_group(required=True)
    dest.add_argument("--check", type=pathlib.Path, help="Compare generated output against this SDK checkout; do not modify it")
    dest.add_argument("--output", type=pathlib.Path, help="Render changes to a new or empty directory for review")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="OpenaiBloodAdvanced") as temp:
        tmp = pathlib.Path(temp)
        upstream = VerifySource(args.source.resolve(), tmp / "source")
        target = args.output.resolve() if args.output else tmp / "rendered"
        if target.exists() and (not target.is_dir() or any(target.iterdir())):
            raise ValueError("Output must be a new or empty directory; the live SDK is never overwritten")
        (target / "docs").mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-B", str(pathlib.Path(__file__).with_name("Render.py")), str(upstream), str(target)], check=True)
        files = sorted(p for p in target.rglob("*") if p.is_file())
        if args.check:
            mismatch = []
            for f in files:
                rel = f.relative_to(target)
                actual = args.check / rel
                if not actual.is_file() or actual.read_bytes().replace(b"\r\n", b"\n") != f.read_bytes().replace(b"\r\n", b"\n"):
                    mismatch.append(str(rel))
            if mismatch:
                raise ValueError("Generated files differ:\n" + "\n".join(mismatch))
        print(f"Verified {len(files)} generated files against {Pin}" if args.check else f"Rendered {len(files)} generated files to {target}")

if __name__ == "__main__":
    try:
        Run()
    except (OSError, ValueError, subprocess.CalledProcessError, tarfile.TarError) as error:
        sys.exit(str(error))
