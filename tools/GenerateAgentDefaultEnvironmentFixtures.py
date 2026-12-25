#!/usr/bin/env python3
"""Extract pinned synthetic default-environment source literals without executing upstream."""
import argparse,ast,hashlib,json,tarfile,copy
from pathlib import Path
PIN='3e432ed070623e8b2ea7e131d06b297ca0d36b73';SHA='8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'
def h(p):return hashlib.sha256(p).hexdigest()
def function(t,name):return next(n for n in t.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name)
def assignment(nodes,name):return next(n.value for n in nodes if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id==name)
def br(v):
 s=json.dumps(v,separators=(',',':'));assert '"#' not in s;return 'r#"'+s+'"#'
class LiteralReplace(ast.NodeTransformer):
 def visit_Name(self,n):
  assert n.id=='status';return ast.copy_location(ast.Constant('idle'),n)
def subset(graph,roots):
 old=graph['nodes'];seen=set()
 def visit(i):
  if i in seen:return
  seen.add(i);node=old[i]
  for child in node.get('items',[]):visit(child)
  for f in node.get('fields',[]):visit(f['schema'])
 for root in roots:visit(graph['roots'][root])
 ids={i:n for n,i in enumerate(sorted(seen))};nodes=[]
 for i in sorted(seen):
  node=dict(old[i])
  if 'items' in node:node['items']=[ids[j] for j in node['items']]
  if 'fields' in node:node['fields']=[{**f,'schema':ids[f['schema']]} for f in node['fields']]
  nodes.append(node)
 return {'format':1,'pin':PIN,'roots':{n:ids[graph['roots'][n]] for n in roots},'nodes':nodes}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args();assert h(a.archive.read_bytes())==SHA
 def read(t,f):
  n=t.getmember('openai-python-'+PIN+'/'+f);assert n.isfile();return t.extractfile(n).read()
 with tarfile.open(a.archive,'r:gz') as t:
  env=read(t,'tests/test_agent_default_environment.py');stream=read(t,'tests/lib/streaming/agents/test_streams.py')
 mod=ast.parse(env);st=ast.parse(stream)
 session=ast.literal_eval(LiteralReplace().visit(copy.deepcopy(next(n.value for n in function(st,'session').body if isinstance(n,ast.Return)))))
 ag=next(n.value for n in function(mod,'saved_agent').body if isinstance(n,ast.Return));assert isinstance(ag,ast.Dict) and ag.keys[0] is None and isinstance(ag.values[0],ast.Name) and ag.values[0].id=='agent'
 saved={**session['agent'],**{ast.literal_eval(k):ast.literal_eval(v) for k,v in zip(ag.keys[1:],ag.values[1:])}}
 creates=ast.literal_eval(assignment(mod.body,'SESSION_REQUESTS'));replay={**saved,'default_environment':{'type':'none'}}
 retrieve=function(mod,'test_retrieve_hosted_default_environment');hosted=ast.literal_eval(assignment(retrieve.body,'hosted'))
 conf=next(n for n in ast.walk(retrieve) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='update');settings={k.arg:ast.literal_eval(k.value) for k in conf.keywords}
 variants=[{**hosted,**settings},{**hosted,'skills':None},hosted]
 json_schema=next(n.value for n in function(mod,'test_replay_json_schema_via_to_dict').body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='schema');schema=ast.literal_eval(json_schema)
 schema_replay={**replay,'text':{'format':{'type':'json_schema','schema':schema},'verbosity':'low'}}
 streaming=ast.literal_eval(assignment(function(mod,'test_stream_without_explicit_environment').body,'params'))
 update=function(mod,'test_update_default_environment');deco=next(n for n in update.decorator_list if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='parametrize');assert ast.literal_eval(deco.args[0])==('params','fields');updates=ast.literal_eval(deco.args[1])
 vals={'Session':session,'StreamRequest':streaming,'StreamEvent':{'type':'agent.session.created','event_id':'event_test','session':session}}
 lines=['namespace openai','',f'// Source SHA256 tests/test_agent_default_environment.py {h(env)}',f'// Source SHA256 tests/lib/streaming/agents/test_streams.py {h(stream)}']
 g=json.loads((a.repo/'docs/AdvancedOperationWires.json').read_text());assert g['pin']==PIN
 registry=subset(g,['BetaAgentsRetrieve.response','BetaAgentsUpdate.request','BetaAgentsUpdate.response','BetaAgentsSessionsCreate.request','BetaAgentsSessionsCreate.response'])
 lines.append(f'priv fn PinnedAgentEnvironmentRegistry()->AdvancedWireRegistry fails {{AdvancedWireError}}{{AdvancedWireRegistry.New({br(registry)})?}}')
 for k,v in vals.items():lines.append(f'priv fn PinnedAgentEnvironment{k}()->str{{{br(v)}}}')
 def group(name,rows):lines.extend([f'priv fn PinnedAgentEnvironment{name}()->Vec<(str,str)>{{[',*[f'    ({br(a)},{br(b)}),' for a,b in rows],']}'])
 group('CreateCases',[(v,session) for v in creates]);group('HostedCases',[(v,{**saved,'default_environment':v}) for v in variants]);lines.extend(['priv fn PinnedAgentEnvironmentReplayCases()->Vec<(str,str,str)>{[',*[f'    ({br(v)},{br({"agent":v,"input":"Hello"})},{br(response)}),' for v,response in ((replay,{**session,'agent':replay}),(schema_replay,session))],']}']);group('UpdateCases',[(p,{**saved,**fields}) for p,fields in updates])
 out='\n'.join(lines)+'\n'
 if a.check:assert a.out.read_text()==out
 else:a.out.write_text(out)
 print('Extracted 2 create,3 hosted,2 replay,1 stream,3 update source cases; no upstream execution')
if __name__=='__main__':main()
