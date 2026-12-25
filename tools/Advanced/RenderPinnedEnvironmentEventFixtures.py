"""Extract selected exact pinned event contracts from the published canonical graph."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sdk',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args()
assert hashlib.sha256(a.source.read_bytes()).hexdigest()=='62ca9d278c45d6356f604f8e6481955138e5505a932607792483961352deadbd'
parent=json.loads((a.sdk/'docs/AdvancedWireSchemas.json').read_text());assert parent['pin']=='3e432ed070623e8b2ea7e131d06b297ca0d36b73';roots={};indices={}
def include(i):
 if i in indices:return
 indices[i]=len(indices);node=parent['nodes'][i]
 for x in node.get('items',[]):include(x)
 for f in node.get('fields',[]):include(f['schema'])
for suffix in ('Reset','Suspended','Expired'):
 name='AdvBetaAgentSessionEnvironment'+suffix+'Event';i=parent['roots'][name];include(i);roots[name]=indices[i]
nodes=[]
for i in indices:
 n=parent['nodes'][i].copy()
 if 'items' in n:n['items']=[indices[x] for x in n['items']]
 if 'fields' in n:n['fields']=[{**f,'schema':indices[f['schema']]} for f in n['fields']]
 nodes.append(n)
small={'format':1,'pin':parent['pin'],'roots':roots,'nodes':nodes};wire=json.dumps(small,separators=(',',':'));assert '"##' not in wire
text='namespace openai\n\n// Three exact canonical source event graphs.\npriv fn PinnedEnvironmentEventRegistry()->AdvancedWireRegistry fails {AdvancedWireError}{AdvancedWireRegistry.New(r##"'+wire+'"##)?}\n'
if a.check:assert a.output.read_text()==text
else:assert not a.output.exists();a.output.write_text(text)
print(len(roots),'exact source roots',len(nodes),'nodes',hashlib.sha256(text.encode()).hexdigest())
