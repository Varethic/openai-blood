"""Extract only pinned pure JSON fixtures, never import or execute upstream tests."""
import argparse,ast,hashlib,json
from pathlib import Path
PIN='65a6e79c8a9d1f35a5c14185f76f1392a38d4da4ce58898e7d8e0e91864690c6'
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--source',type=Path,required=True);parser.add_argument('--out',type=Path,required=True);parser.add_argument('--check',action='store_true');args=parser.parse_args()
raw=args.source.read_bytes();assert hashlib.sha256(raw).hexdigest()==PIN;tree=ast.parse(raw)
funcs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
constants={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('INDEX','ITEM_ID','LANE')}
assert constants=={'INDEX':7,'ITEM_ID':'rich_item','LANE':'rich_lane'}
def data(node,env=None):
 env={**constants,**(env or {})}
 if isinstance(node,ast.Constant):return node.value
 if isinstance(node,ast.Name):return env[node.id]
 if isinstance(node,(ast.List,ast.Tuple)):return [data(n,env) for n in node.elts]
 if isinstance(node,ast.Dict):
  out={}
  for k,v in zip(node.keys,node.values):
   if k is None:out.update(data(v,env))
   else:out[data(k,env)]=data(v,env)
  return out
 if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in ('item','reasoning','interpreter','response','shell','shell_output'):
  f=funcs[node.func.id];params=f.args;assert len(f.body)==1 and isinstance(f.body[0],ast.Return)
  bound={arg.arg:data(val,env) for arg,val in zip(params.args,node.args)};assert len(node.args)<=len(params.args)
  kw={}
  for k in node.keywords:
   if k.arg is None:kw.update(data(k.value,env))
   else:kw[k.arg]=data(k.value,env)
  for p,d in zip(params.args[-len(params.defaults):] if params.defaults else [],params.defaults):bound.setdefault(p.arg,data(d,env))
  for p in params.args:
   if p.arg in kw:bound[p.arg]=kw.pop(p.arg)
  if params.kwarg:bound[params.kwarg.arg]=kw
  else:assert not kw
  return data(f.body[0].value,bound)
 raise ValueError(ast.dump(node)[:200])
def dump(v):return json.dumps(v,separators=(',',':'),ensure_ascii=False)
def literal(v):
 string=dump(v);assert '"#' not in string;return 'r#"'+string+'"#'
fn=funcs['rich_cases'];assigns={n.targets[0].id:n.value for n in fn.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)}
fixture=[]
for node in assigns['cases'].elts:
 assert isinstance(node,ast.Tuple) and len(node.elts)==6
 _,tag,source,fields,path,expected=node.elts;tag=data(tag)
 fixture.append((tag,data(source),data(fields),data(path),data(expected)))
for node in assigns['status_families'].elts:
 source,statuses,family=node.elts
 for entry in statuses.elts:
  model,status=entry.elts;assert ast.unparse(model).startswith('events.');status=data(status);familyname=data(family)
  fixture.append((f'response.{familyname}.{status}',data(source),{},['item','status'],status))
assert len(fixture)==28 and len({r[0] for r in fixture})==28
header='namespace openai\n\n// Generated from the pinned source AST; no upstream code executed.\n'
seed=data(ast.parse('response()',mode='eval').body)
header+='priv fn PinnedRichProgressSeedResponse()->str{'+literal(seed)+'}\n'
header+='priv fn PinnedRichProgressCases()->Vec<(str,str,str,str,str)>{[\n'
lines=[]
for tag,source,fields,path,expected in fixture:
 event={'type':tag,'sequence_number':2,'stream_id':constants['LANE'],'output_index':constants['INDEX'],**({} if tag.startswith('response.shell_call_command.') else {'item_id':constants['ITEM_ID']}),**fields}
 lines.append('    ('+','.join([json.dumps(tag),literal(source),literal(event),literal(path),literal(expected)])+'),')
result=header+'\n'.join(lines)+'\n]}\n'
if args.check:assert args.out.read_text()==result
else:args.out.write_text(result)
print('Pinned rich progress: 28 exact parameter variants, source',PIN,'generated',hashlib.sha256(result.encode()).hexdigest())
