#!/usr/bin/env python3
"""Generate bounded pinned agent-budget fixture scenarios from official source literals."""
from pathlib import Path
import argparse,ast,hashlib,json,tarfile
PIN='3e432ed070623e8b2ea7e131d06b297ca0d36b73';SHA='8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'
def H(b):return hashlib.sha256(b).hexdigest()
def evaluate(n,env):
 if isinstance(n,ast.Constant):return n.value
 if isinstance(n,ast.Name):return env[n.id]
 if isinstance(n,ast.Dict):return {evaluate(k,env):evaluate(v,env) for k,v in zip(n.keys,n.values)}
 if isinstance(n,ast.List):return [evaluate(x,env) for x in n.elts]
 if isinstance(n,ast.JoinedStr):return ''.join(str(evaluate(x.value,env)) if isinstance(x,ast.FormattedValue) else str(evaluate(x,env)) for x in n.values)
 if isinstance(n,ast.IfExp):return evaluate(n.body if evaluate(n.test,env) else n.orelse,env)
 if isinstance(n,ast.Compare) and len(n.ops)==1 and isinstance(n.ops[0],ast.Eq):return evaluate(n.left,env)==evaluate(n.comparators[0],env)
 raise ValueError(ast.dump(n))
def func(m,name):return next(n for n in m.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name)
def ret(m,name,e):return evaluate(next(n.value for n in func(m,name).body if isinstance(n,ast.Return)),e)
def br(v):
 s=json.dumps(v,separators=(',',':'));assert '"#' not in s;return 'r#"'+s+'"#'
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args();assert H(a.archive.read_bytes())==SHA
 files=['tests/test_agents_budget_events.py','tests/lib/streaming/agents/test_streams.py','tests/lib/streaming/agents/test_results.py']
 with tarfile.open(a.archive,'r:gz') as t:src=[t.extractfile(t.getmember('openai-python-'+PIN+'/'+f)).read() for f in files]
 budget,streams,results=map(ast.parse,src)
 def session(status='idle',id='session_test'):
  s=ret(streams,'session',dict(status=status));s['id']=id;return s
 def turn(kind):return ret(streams,'turn_event',dict(kind=kind,status='in_progress' if kind=='created' else kind,turn_id='turn_root',subagent_id=None))
 def message():return ret(results,'message',dict(kind='done',text='answer',item_id='message_a',index=0,turn_id='turn_root',phase='final_answer'))
 def limit(id='session_test'):return dict(type='agent.session.budget_reached',session=session('budget_reached',id))
 def warning(percent,id):return ret(budget,'budget_warning',dict(threshold_percentage=percent,event_id=id))
 error=next(n.value for n in func(budget,'test_private_budget_on_agents_entrypoints').body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='error_payload');error=ast.literal_eval(error)
 error0=dict(type='error',session_id='session_test',error=error)
 error1=dict(type='error',session_id='session_test',error=dict(type='server_error',message='Budget exceeded'))
 failed=dict(type='agent.session.failed',session=session('failed'))
 created=dict(type='agent.session.created',session=session())
 low=warning(83,'event_budget_83');high=warning(90,'event_budget_90')
 def frames(events,named=False):return [('event: '+ev['type']+'\n' if named else '')+'data: '+json.dumps({'event_id':str(i),**ev},separators=(',',':'))+'\n\n' for i,ev in enumerate(events)]
 # Scenario order matches the source definitions and each parameter matrix.
 groups={
  'Warning':[(True,False,frames([turn('created'),low,message(),turn('completed'),high,high,limit()]),'completed',7,7),(False,False,frames([turn('created'),low,message(),turn('completed'),high,high,limit()]),'completed',7,6)],
  'Private':[(creation,True,frames(([error0] if preceding else [])+[limit()],named),'incomplete',2 if preceding else 1,2 if preceding else 1) for creation in (False,True) for named in (False,True) for preceding in (False,True)],
  'Boundary':[(creation,False,frames([turn('created'),message(),turn(status),limit()]+([failed] if status=='completed' else [])),status,4,4) for creation in (False,True) for status in ('completed','failed','cancelled')],
  'Foreign':[(creation,False,frames([turn('created'),message(),turn('completed'),limit('session_other'),limit(),failed]),'completed',5,5) for creation in (False,True)],
  'BeforeOutcome':[(creation,False,frames([turn('created'),limit(),message(),turn('completed'),limit()]),'completed',5,5) for creation in (False,True)],
  'BeforeRoot':[(creation,False,frames(([created] if session_created else [])+([limit('session_other')] if session_created or not creation else [])+[error1,limit(),failed]),'incomplete',2+int(session_created)+int(session_created or not creation),2+int(session_created)+int(session_created or not creation)) for creation in (False,True) for session_created in (False,True)],
  'Malformed':[(creation,False,frames([dict(type='agent.session.budget_reached',session=snapshot),failed]),'failed',2,2) for creation in (False,True) for snapshot in (None,{},dict(id=None),dict(id=''),dict(id=123))],
 }
 lines=['namespace openai','',*[f'// {f} SHA256 {H(s)}' for f,s in zip(files,src)],f'priv fn PinnedAgentBudgetSession()->str{{{br(session())}}}']
 for name,rows in groups.items():
  lines.append(f'priv fn PinnedAgentBudget{name}()->Vec<(bool,bool,Vec<str>,str,u64,u64)>{{[')
  for creation,raw,events,status,reads,delivered in rows:
   # JSON string literals preserve actual LF and exact source event payload.
   lines.append(f'    ({str(creation).lower()},{str(raw).lower()},['+','.join(json.dumps(x) for x in events)+f'],"{status}",{reads}u64,{delivered}u64),')
  lines.append(']}')
 raw_create_calls=[n for n in ast.walk(func(budget,'test_nonstreaming_create_omits_event_version_header')) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='create'];assert len(raw_create_calls)==2
 raw_bodies=[{k.arg:ast.literal_eval(k.value) for k in c.keywords} for c in raw_create_calls];assert raw_bodies[0]==raw_bodies[1]=={'environment':{'type':'none'}}
 for name,v in [('Error',error),('LowWarning',low),('HighWarning',high),('NonstreamingCreateBody',raw_bodies[0])]:lines.append(f'priv fn PinnedAgentBudget{name}()->str{{{br(v)}}}')
 out='\n'.join(lines)+'\n';assert sum(map(len,groups.values()))==34
 if a.check:assert a.out.read_text()==out
 else:a.out.write_text(out)
 print('Pinned agent budget 34 fixture scenarios, with raw private named frames and duplicate creation/follow variants')
if __name__=='__main__':main()
