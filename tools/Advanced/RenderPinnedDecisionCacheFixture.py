"""Generate literal Decision prompt-cache requests from the exact pinned test source."""
from pathlib import Path
import argparse,ast,hashlib,json,sys
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sdk',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args()
src=a.source.read_bytes()
pin=hashlib.sha256(src).hexdigest()
assert pin=='999c4ac3b8651e9e9bd2e4c542222704034c263f90e765779535af4cab681395'
tree=ast.parse(src)
fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='request_body')
content=ast.literal_eval(fn.body[0].value)
literal=lambda x:'r#"'+json.dumps(x,separators=(',',':'),ensure_ascii=False)+'"#'
# The second dict has one reference to the literal content from the previous
# statement; expand only this exact known AST name, no Python execution.
rows=[]
for mode in ['explicit','implicit','nulls','omitted']:
 parts=json.loads(json.dumps(content))
 body={}
 assert isinstance(fn.body[1].value,ast.Dict)
 for k,v in zip(fn.body[1].value.keys,fn.body[1].value.values):
  key=ast.literal_eval(k)
  if key=='input':
   assert ast.unparse(v)=="[{'role': 'user', 'content': content}]"
   body[key]=[{'role':'user','content':parts}]
  else:body[key]=ast.literal_eval(v)
 if mode!='omitted':
  body['prompt_cache_key']=None if mode=='nulls' else 'synthetic-key'
  body['prompt_cache_options']=None if mode=='nulls' else {'mode':mode,'ttl':'30m'}
  for part in parts:part['prompt_cache_breakpoint']=None if mode=='nulls' else {'mode':'explicit'}
 rows.append(body)
assert ast.unparse(fn.body[2].test)=="mode != 'omitted'" and len(fn.body[2].body)==3
sys.path.insert(0,str(a.sdk/'tools/Advanced'))
from RenderOperationWires import Subset
graph=Subset(json.loads((a.sdk/'docs/AdvancedOperationWires.json').read_text()),('DecisionsCreate',))
out='namespace openai\n\n// Exact pinned test request fixtures; never execute the source module.\npriv fn PinnedDecisionCacheRegistry()->AdvancedWireRegistry fails {AdvancedWireError}{AdvancedWireRegistry.New('+literal(graph)+')?}\npriv fn PinnedDecisionCacheRequests()->Vec<str>{[\n'+''.join('    '+literal(row)+',\n' for row in rows)+']}\n'
if a.check:assert a.output.read_text()==out
else:
 assert not a.output.exists();a.output.write_text(out)
print(len(rows),'pinned literal requests, SHA',hashlib.sha256(out.encode()).hexdigest())
