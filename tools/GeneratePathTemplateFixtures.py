#!/usr/bin/env python3
"""Read the pinned path template parameter literals; never execute upstream."""
import argparse,ast,hashlib,json,tarfile
from pathlib import Path
PIN='3e432ed070623e8b2ea7e131d06b297ca0d36b73';SHA='8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'
def Hash(b):return hashlib.sha256(b).hexdigest()
def Evaluate(node):
 if isinstance(node,ast.Call):
  assert isinstance(node.func,ast.Name) and node.func.id=='dict' and not node.args and all(k.arg for k in node.keywords)
  return {k.arg:ast.literal_eval(k.value) for k in node.keywords}
 return ast.literal_eval(node)
def Main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--check',action='store_true');a=p.parse_args();assert Hash(a.archive.read_bytes())==SHA
 source='tests/test_utils/test_path.py';impl='src/openai/_utils/_path.py'
 with tarfile.open(a.archive,'r:gz') as t:
  blobs={name:t.extractfile(t.getmember('openai-python-'+PIN+'/'+name)).read() for name in (source,impl)}
  tree=ast.parse(blobs[source])
 def Cases(name):
  f=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
  rows=f.decorator_list[0].args[1];assert isinstance(rows,ast.List)
  return [tuple(Evaluate(x) for x in row.elts) for row in rows.elts]
 def Q(text):return json.dumps(text,ensure_ascii=True)
 a1=Cases('test_interpolation');a2=Cases('test_dot_segment_rejected');assert len(a1)==32 and len(a2)==14
 out=['namespace openai','',*[f'// Pinned SHA256 {name} {Hash(blob)}' for name,blob in blobs.items()],'priv fn PinnedPathTemplateRenderCases()->Vec<(str,str,str)>{[']
 out+=['    ('+Q(t)+','+Q(json.dumps(v,separators=(',',':')))+','+Q(e)+'),' for t,v,e in a1]
 out+= [']}','priv fn PinnedPathTemplateDotCases()->Vec<(str,str)>{[']
 out+=['    ('+Q(t)+','+Q(json.dumps(v,separators=(',',':')))+'),' for t,v in a2];out+= [']}','']
 data='\n'.join(out).encode()
 if a.check:assert a.out.read_bytes()==data
 else:a.out.write_bytes(data)
 print(len(a1),'exact path render cases and',len(a2),'dot rejection cases')
if __name__=='__main__':Main()
