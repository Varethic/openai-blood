"""Extract the exact selected published operation contracts; verify pinned tests."""
import argparse,hashlib,json,sys
from pathlib import Path
Pin="3e432ed070623e8b2ea7e131d06b297ca0d36b73"
Sources={
 "test_usage_cache_write.py":"d2608bae291deca156f69bbcd39aef0fd9bc16e2e9c6666afa812fc9f2e42365",
 "test_usage_completion_window.py":"1535844f2b4ae3fc9b316457d63d25c9715bc8da592efffaef2a782d7d65c5fb",
 "test_project_api_key_status.py":"0c4933dd7dc65138b32f8731f15962caa0724a203fb77be06090cbc7bedbc5ce",
 "test_subagent_usage.py":"3837be8ef9be5fc519eb7e3b5897223006b43e23fb9dac22980836df00493308",
}
Names=("OrgProjectsApiKeysRetrieve","OrgProjectsApiKeysList","BetaAgentsSessionsSubagentsRetrieve","BetaAgentsSessionsSubagentsList")
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--sdk",type=Path,required=True);p.add_argument("--upstream",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--check",action="store_true");a=p.parse_args()
for name,sha in Sources.items():assert hashlib.sha256((a.upstream/"tests"/name).read_bytes()).hexdigest()==sha
sys.path.insert(0,str(a.sdk/"tools/Advanced"));from RenderOperationWires import Subset
catalog=json.loads((a.sdk/"docs/AdvancedOperationWires.json").read_text());assert catalog["pin"]==Pin
small=Subset(catalog,Names);text=json.dumps(small,separators=(",",":"),ensure_ascii=True);assert '"#' not in text
out='namespace openai\n\n// Selected pinned operation graph, no upstream Python source is executed.\npriv fn PinnedUsageWireCatalog()->AdvancedOperationWireCatalog fails {AdvancedOperationWireError}{\n    AdvancedOperationWireCatalog.New(r#"'+text+'"#)?\n}\n'
if a.check:assert a.output.read_text()==out
else:
 assert not a.output.exists()
 a.output.write_text(out)
print(len(Names),"exact operation contracts",hashlib.sha256(out.encode()).hexdigest())
