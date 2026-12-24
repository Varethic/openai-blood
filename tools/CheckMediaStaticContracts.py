"""Check public Media/Azure typed entrypoint refusals with an isolated Blood compiler."""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

SETUP = '''    let client=NewAzureClient(AzureSettings {location:.Resource {endpoint:"https://azure.example.invalid",deployment:.None},apiVersion:"2024-02-01",trustedCustomOrigin:.Some("https://azure.example.invalid")},.ApiKey {value:"fixture-key"})?
'''
IDENTITY = '''    let identity=WorkloadIdentitySettings {mode:.X509,identityProviderId:"idp_123",serviceAccountId:"svc_acct_123"}
'''
POSITIVE = '''namespace openai

test "MediaStaticPositiveSupportedContracts" {
''' + SETUP + IDENTITY + '''    let _=identity
    let copied=client.Copy(AzureCopyOptions {})?
    let changed=copied.WithOptions(AzureCopyOptions {})?
    let _=changed
    let file=MediaFileFromBytes(std.bytes.of_str("synthetic"))?
    let _=file
}
'''
NEGATIVE = '''namespace openai

test "MediaStaticRejectAzureX509Copy" {
''' + SETUP + IDENTITY + '''    let _=client.Copy(AzureCopyOptions {workloadIdentity:identity})?
}
test "MediaStaticRejectAzureX509WithOptions" {
''' + SETUP + IDENTITY + '''    let _=client.WithOptions(AzureCopyOptions {workloadIdentity:identity})?
}
test "MediaStaticRejectBareStringFile" {
    let _=MediaFileFromBytes("foo")?
}
'''
EXPECTED = {
    "MediaStaticRejectAzureX509Copy": ("extra_struct_field", "workloadIdentity"),
    "MediaStaticRejectAzureX509WithOptions": ("extra_struct_field", "workloadIdentity"),
    "MediaStaticRejectBareStringFile": ("type_mismatch", "std.Vec<u8>", "str"),
}


def CopySdkSource(sdk: Path, trial: Path) -> str:
    for name in ("package.blood", "workspace.blood", "package.lock"):
        source = sdk / name
        if source.is_symlink() or not source.is_file():
            raise ValueError(f"Expected regular SDK file: {name}")
        shutil.copyfile(source, trial / name)
    if not re.search(r'\bname\s*:\s*"openai"', (trial / "package.blood").read_text()):
        raise ValueError("Expected the openai SDK package")
    version = re.search(r'\btoolchain\s*:\s*"([0-9.]+)"', (trial / "workspace.blood").read_text())
    if not version:
        raise ValueError("Expected a pinned Blood toolchain")
    sourceRoot = sdk / "src"
    if sourceRoot.is_symlink() or not sourceRoot.is_dir():
        raise ValueError("Expected a regular SDK src directory")
    count = 0
    for source in sorted(sourceRoot.rglob("*.blood")):
        if source.is_symlink() or not source.is_file() or not source.resolve().is_relative_to(sourceRoot.resolve()):
            raise ValueError(f"Unexpected linked or nonregular source: {source.relative_to(sdk)}")
        target = trial / source.relative_to(sdk)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        count += 1
    if count == 0:
        raise ValueError("SDK src contains no Blood code")
    return version.group(1)


def RunCompiler(compiler: str, trial: Path, args: list[str], timeout: float) -> subprocess.CompletedProcess[str]:
    # The probe contains only synthetic values and deliberately cannot use API credentials.
    env = os.environ.copy()
    for key in ("OPENAI_API_KEY", "OPENAI_ADMIN_KEY", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_AD_TOKEN", "Token"):
        env.pop(key, None)
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run([compiler, *args], cwd=trial, env=env, shell=False, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=timeout, check=False)


def ValidateRefusal(stdout: str) -> dict[str, str]:
    diagnosticLines = [line for line in stdout.splitlines() if re.search(r"\[check\] rejected [^:]+:", line)]
    evidence: dict[str, str] = {}
    for name, terms in EXPECTED.items():
        matching = [line for line in diagnosticLines if re.search(r"\b" + re.escape(name) + r"\b", line)]
        if len(matching) != 1 or not all(term in matching[0] for term in terms):
            raise RuntimeError(f"Missing exact expected diagnostic for {name}")
        evidence[name] = next(line for line in matching if all(term in line for term in terms))
    if any(not any(re.search(r"\b" + re.escape(name) + r"\b", line) for name in EXPECTED) for line in diagnosticLines):
        raise RuntimeError("Unexpected compiler rejection unrelated to negative contracts")
    if not re.search(r"\b3 definition\(s\) refused\b", stdout):
        raise RuntimeError("Expected exactly three refused definitions")
    return evidence


def Main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--blood", default="blood", help="Already installed verified Blood compiler executable")
    parser.add_argument("--timeout", type=float, default=180)
    args = parser.parse_args()
    if not 1 <= args.timeout <= 600:
        parser.error("timeout must be 1–600 seconds")
    compiler = shutil.which(args.blood)
    if not compiler:
        raise SystemExit("Blood compiler unavailable; use the already verified pinned toolchain")
    with tempfile.TemporaryDirectory(prefix="OpenaiBloodMediaStatic") as path:
        trial = Path(path)
        version = CopySdkSource(args.sdk.resolve(strict=True), trial)
        found = RunCompiler(compiler, trial, ["--version"], args.timeout)
        if found.returncode or not re.search(r"\bblood\s+" + re.escape(version) + r"\b", found.stdout):
            raise SystemExit(f"Expected pinned Blood {version}")
        fetched = RunCompiler(compiler, trial, ["pkg", "fetch", "--offline"], args.timeout)
        if fetched.returncode:
            raise SystemExit("Offline pinned dependencies unavailable; no network fallback")
        probe = trial / "tests" / "MediaStaticContractProbe.blood"
        probe.parent.mkdir()
        probe.write_text(POSITIVE, encoding="utf-8", newline="\n")
        command = ["check", "tests/MediaStaticContractProbe.blood", "--all-errors"]
        positive = RunCompiler(compiler, trial, command, args.timeout)
        if positive.returncode:
            print("\n".join(line for line in (positive.stdout + "\n" + positive.stderr).splitlines() if " rejected " in line)[:8000])
            raise SystemExit("Positive typed contracts failed; refusing to count negative diagnostics")
        probe.write_text(NEGATIVE, encoding="utf-8", newline="\n")
        refused = RunCompiler(compiler, trial, command, args.timeout)
        if refused.returncode == 0:
            raise SystemExit("Invalid typed contracts were unexpectedly accepted")
        evidence = ValidateRefusal(refused.stdout + "\n" + refused.stderr)
        for line in evidence.values():
            print(line)
        print("Positive typed contract accepted; 3/3 expected compile-time refusals verified. No native runtime test was counted.")


if __name__ == "__main__":
    Main()
