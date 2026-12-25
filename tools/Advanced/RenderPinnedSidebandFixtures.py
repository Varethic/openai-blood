"""Extract the exact literal sideband frame matrix, without Python execution."""
import argparse,ast,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args()
assert hashlib.sha256(a.source.read_bytes()).hexdigest()=='82e8c126c0b00d4bbb74073231d4c8ecd484b701f64f128116538e1318c0599e'
fn=next(x for x in ast.parse(a.source.read_text()).body if isinstance(x,ast.AsyncFunctionDef) and x.name=='test_sideband_typed_events_and_cleanup');assign=next(x for x in fn.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='frames' for y in x.targets));frames=ast.literal_eval(assign.value);assert len(frames)==11
wire=[json.dumps(frame,separators=(',',':'),ensure_ascii=False) for frame in frames];assert all('"##' not in v for v in wire)
text='namespace openai\n\n// Exact pinned source frame literals.\npriv fn PinnedSidebandFrames()->Vec<str>{[\n'+''.join('    r##"'+v+'"##,\n' for v in wire)+']}\n'
if a.check:assert a.output.read_text()==text
else:assert not a.output.exists();a.output.write_text(text)
print('11 pinned sideband frames',hashlib.sha256(text.encode()).hexdigest())
