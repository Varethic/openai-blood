#!/usr/bin/env python3
"""Rebuild a separate public-only consumer workspace and test exact names in bounded native shards."""
from __future__ import annotations
import argparse,hashlib,json,re,shutil,subprocess,time
from pathlib import Path
from TestNativeShards import ValidateShard

# These existing fixtures use explicit openai. public namespace references.
FIXTURES = (
    "SdkClientTests", "SdkProviderTests", "BedrockCopyTests", "CloudProviderTests",
    "WorkloadIdentityTests", "RedirectPolicyTests", "SdkPageTests", "RetryRequestTests",
    "ConcurrentRequestTests", "ClientTasksTests", "OpenAIJsonSchemaTests",
    "OpenAIJsonEnvelopeTests", "AzureConcurrentTests",
)

def H(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def Prepare(sdk: Path, workspace: Path) -> list[str]:
    workspace.mkdir(parents=True, exist_ok=False)
    child = workspace / "sdk"
    consumer = workspace / "consumer"
    child.mkdir()
    consumer.mkdir()
    shutil.copytree(sdk / "src", child / "src")
    shutil.copyfile(sdk / "package.blood", child / "package.blood")
    shutil.copyfile(sdk / "package.lock", workspace / "package.lock")
    packages = sdk / ".blood/pkgs"
    if not packages.is_dir():
        raise ValueError("Fetch verified locked dependency packages in SDK first")
    shutil.copytree(packages, workspace / ".blood/pkgs", symlinks=False)
    version_match = re.search(r'toolchain:\s*"([^"]+)"', (sdk / "workspace.blood").read_text())
    if not version_match:
        raise ValueError("SDK toolchain pin absent")
    version = version_match.group(1)
    grants = (sdk / "workspace.blood").read_text().split("grants:", 1)[1]
    (workspace / "workspace.blood").write_text('Workspace {\n    members: ["sdk", "consumer"]\n    toolchain: "' + version + '"\n    grants:' + grants)
    (consumer / "package.blood").write_text('Package {\n    name: "consumer"\n    deps: [\n        Dep { name: "openai", source: .Path {path: "../sdk"}, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] },\n        Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }\n    ]\n}\n')
    for name in FIXTURES:
        src = sdk / "tests" / (name + ".blood")
        dst = consumer / (name + ".blood")
        shutil.copyfile(src, dst)
        assert H(src) == H(dst)
    shutil.copyfile(sdk / "tools/Fixtures/ExternalParityV24.blood.in", consumer / "ExternalParityV24.blood")
    shutil.copyfile(sdk / "tools/Fixtures/ExternalParityV25.blood.in", consumer / "ExternalParityV25.blood")
    shutil.copyfile(sdk / "tools/Fixtures/ExternalParityV26.blood.in", consumer / "ExternalParityV26.blood")
    shutil.copyfile(sdk / "tools/Fixtures/ExternalParityV27.blood.in", consumer / "ExternalParityV27.blood")
    shutil.copyfile(sdk / "tools/Fixtures/ExternalParityV28.blood.in", consumer / "ExternalParityV28.blood")
    shutil.copyfile(sdk / "tools/Fixtures/ExternalParityV29.blood.in", consumer / "ExternalParityV29.blood")
    shutil.copyfile(sdk / "tools/Fixtures/ExternalParityV30.blood.in", consumer / "ExternalParityV30.blood")
    shutil.copyfile(sdk / "tools/Fixtures/ExternalParityV31.blood.in", consumer / "ExternalParityV31.blood")
    shutil.copyfile(sdk / "tools/Fixtures/ExternalParityV32.blood.in", consumer / "ExternalParityV32.blood")
    names = []
    for f in sorted(consumer.glob("*.blood")):
        source = f.read_text()
        tests = re.findall(r'^test\s+("(?:[^"\\]|\\.)*")', source, re.M)
        if not tests:
            continue
        namespace = re.findall(r'^namespace\s+([\w.]+)', source, re.M)
        assert len(namespace)==1 and namespace[0]!="openai"
        names.extend(namespace[0]+"."+json.loads(test) for test in tests)
    assert names and len(set(names))==len(names)
    return sorted(names)

def Run(workspace: Path, sdk: Path, blood: str, names: list[str], report: Path, chunk: int) -> None:
    report.mkdir(parents=True,exist_ok=False)
    (report/"Inventory.json").write_text(json.dumps(names,indent=2)+"\n")
    lock=H(sdk/"package.lock")
    for label,args in [("Fetch",["--frozen","pkg","fetch","--offline"]),("Check",["check"])]:
        r=subprocess.run([blood,*args],cwd=workspace,capture_output=True,text=True,encoding="utf-8")
        (report/(label+".log")).write_text(r.stdout+r.stderr)
        if r.returncode:raise RuntimeError(label+" failed")
    assert H(workspace/"package.lock")==lock
    for f in (sdk/"src").rglob("*.blood"):
        assert H(f)==H(workspace/"sdk"/f.relative_to(sdk))
    seen=set();graph={};fresh=cached=0
    for i in range(0,len(names),chunk):
        group=names[i:i+chunk]
        args=[blood,"--json","test","--exact","--all-reaching","--engine","native"]
        for name in group:args+=["-k",name]
        start=time.monotonic();r=subprocess.run(args,cwd=workspace,capture_output=True,text=True,encoding="utf-8")
        (report/f"Part{i:04d}.json").write_text(r.stdout)
        (report/f"Part{i:04d}.stderr").write_text(r.stderr)
        if r.returncode:raise RuntimeError(f"Consumer shard failed: {i}")
        count,cache=ValidateShard(json.loads(r.stdout),group,seen,graph);fresh+=count;cached+=cache
        print(f"Verified consumer {len(seen)}/{len(names)} ({count} fresh, {cache} cached; {time.monotonic()-start:.1f}s)",flush=True)
    assert set(names)==seen and fresh==len(names) and cached==0
    summary={**graph,"passed":len(seen),"executed":fresh,"cached":cached,"failed":0,"skipped":0,"refused":0,"lockSha256":lock}
    (report/"Summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sdk",type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument("--workspace",type=Path,required=True)
    p.add_argument("--report-dir",type=Path,required=True)
    p.add_argument("--blood",default="blood")
    p.add_argument("--chunk",type=int,default=8)
    a=p.parse_args()
    if not 1<=a.chunk<=16:raise ValueError("Choose a bounded 1..16 native consumer shard")
    sdk=a.sdk.resolve();workspace=a.workspace.resolve()
    if workspace.is_relative_to(sdk):raise ValueError("Use a separate consumer workspace")
    names=Prepare(sdk,workspace)
    Run(workspace,sdk,a.blood,names,a.report_dir.resolve(),a.chunk)
if __name__=="__main__":main()
