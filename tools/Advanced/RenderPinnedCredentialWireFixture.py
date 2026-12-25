"""Extract the exact selected published operation contracts; verify pinned tests."""
import argparse,hashlib,json,sys
from pathlib import Path
Pin="3e432ed070623e8b2ea7e131d06b297ca0d36b73"
Sources={"test_environment_credentials.py":"02892a39c69b1bb2ed4130ede6943bd9f8bd7840a3ad06f8f5517ef09e3e2a68"}
Names=("BetaAgentsVaultsCredentialsCreate","BetaAgentsVaultsCredentialsUpdate")
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--sdk",type=Path,required=True);p.add_argument("--upstream",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--check",action="store_true");a=p.parse_args()
for name,sha in Sources.items():assert hashlib.sha256((a.upstream/"tests"/name).read_bytes()).hexdigest()==sha
sys.path.insert(0,str(a.sdk/"tools/Advanced"));from RenderOperationWires import Subset
catalog=json.loads((a.sdk/"docs/AdvancedOperationWires.json").read_text());assert catalog["pin"]==Pin
small=Subset(catalog,Names);text=json.dumps(small,separators=(",",":"),ensure_ascii=True);assert '"#' not in text
out='namespace openai\n\n// Selected pinned operation graph, no upstream Python source is executed.\npriv fn PinnedCredentialWireCatalog()->AdvancedOperationWireCatalog fails {AdvancedOperationWireError}{\n    AdvancedOperationWireCatalog.New(r#"'+text+'"#)?\n}\n'
if a.check:assert a.output.read_text()==out
else:
 assert not a.output.exists()
 a.output.write_text(out)
print(len(Names),"exact operation contracts",hashlib.sha256(out.encode()).hexdigest())
