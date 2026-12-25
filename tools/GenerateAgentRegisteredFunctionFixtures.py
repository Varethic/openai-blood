#!/usr/bin/env python3
"""Restricted pinned source-literal construction; never execute upstream SDK."""
import argparse,ast,copy,json,tarfile
from pathlib import Path
from GenerateAgentBudgetFixtures import PIN,SHA,H,func,ret
def Main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--check',action='store_true');a=p.parse_args();assert H(a.archive.read_bytes())==SHA
 names=['tests/lib/streaming/agents/test_streams.py','tests/lib/streaming/agents/test_results.py','tests/lib/streaming/agents/test_creation_tools.py']
 with tarfile.open(a.archive,'r:gz') as tar:
  src=[tar.extractfile(tar.getmember('openai-python-'+PIN+'/'+f)).read() for f in names]
 streams,results,creation=map(ast.parse,src)
 def Session(status='idle'):return ret(streams,'session',dict(status=status))
 def Turn(kind,turn_id='turn_root',subagent_id=None):return ret(streams,'turn_event',dict(kind=kind,status='in_progress' if kind=='created' else kind,turn_id=turn_id,subagent_id=subagent_id))
 def Call(arguments='{"query":"test"}',call_id='call_test'):return ret(streams,'call',dict(arguments=arguments,call_id=call_id))
 def Message(text='answer'):return ret(results,'message',dict(text=text,item_id='message_a',index=0,turn_id='turn_root',phase='final_answer',kind='done'))
 def Idle():return dict(type='agent.session.idle',session=Session())
 fs={'session':Session,'turn_event':Turn,'call':Call,'message':Message,'idle':Idle}
 def Eval(n,env):
  if isinstance(n,ast.Constant):return n.value
  if isinstance(n,ast.Name):return copy.deepcopy(env[n.id])
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in fs:return fs[n.func.id](*[Eval(v,env) for v in n.args],**{k.arg:Eval(k.value,env) for k in n.keywords})
  if isinstance(n,ast.List):return [Eval(x,env) for x in n.elts]
  if isinstance(n,ast.Dict):
   d={}
   for k,v in zip(n.keys,n.values):
    if k is None:d.update(Eval(v,env))
    else:d[Eval(k,env)]=Eval(v,env)
   return d
  raise ValueError(ast.dump(n))
 def FrameBody(tree,name,env={}):
  fn=func(tree,name)
  v=next(n.value for n in fn.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Attribute) and n.targets[0].attr=='body');assert v.func.id=='EventBody'
  return Eval(v.args[0],env)
 def Parameter(tree,name,key):
  f=func(tree,name);return ast.literal_eval(next(d.args[1] for d in f.decorator_list if isinstance(d,ast.Call) and isinstance(d.func,ast.Attribute) and d.func.attr=='parametrize' and ast.literal_eval(d.args[0])==key))
 def Wire(events):return ''.join('data: '+json.dumps({'event_id':str(i),**event},separators=(',',':'))+'\n\n' for i,event in enumerate(events))
 def Lit(text):return json.dumps(text,ensure_ascii=True)
 rows=[]
 fn=func(creation,'test_creation_dispatches_and_collects')
 state=Session('requires_action')
 actions=next(n.value for n in fn.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Subscript) and isinstance(n.targets[0].value,ast.Name) and n.targets[0].value.id=='state')
 state['required_actions']=Eval(actions,{})
 rows.append(('creation-dispatch',Wire(FrameBody(creation,fn.name,dict(state=state)))))
 for name,label in [('test_creation_handler_retry_uses_distinct_key','creation-retry'),('test_close_before_resuming_does_not_dispatch','creation-close'),('test_handler_failure_sanitized_and_api_failure_propagates','creation-failure'),('test_raw_wrapper_does_not_forward_response_control','creation-raw'),('test_raw_iteration_cancellation_closes_creation','creation-cancel')]:
  rows.append((label,Wire(FrameBody(creation,name))))
 for name,label in [('test_tool_result_retry','follow-retry'),('test_missing_handler_does_not_submit_result','follow-no-handler'),('test_handler_error_is_redacted','follow-handler-error')]:
  rows.append((label,Wire(FrameBody(streams,name))))
 rows.append(('getter-dispatch',Wire(FrameBody(results,'test_getter_dispatches_existing_handler_once'))))
 dup=[];fn=func(streams,'test_tool_results_and_duplicates')
 repeated=next(n.value for n in fn.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='repeated')
 for arguments in Parameter(streams,fn.name,'arguments'):
  env={'arguments':arguments};env['repeated']=Eval(repeated,env)
  body=Wire(FrameBody(streams,fn.name,env))
  for result in Parameter(streams,fn.name,'result'):
   dup.append((body,json.dumps(result,separators=(',',':'))))
 assert len(dup)==8
 lines=['namespace openai','',*[f'// {f} SHA256 {H(s)}' for f,s in zip(names,src)],'priv fn PinnedAgentRegisteredFrames()->Vec<(str,str)>{[']
 lines += ['    ('+Lit(k)+','+Lit(v)+'),' for k,v in rows];lines += [']}','priv fn PinnedAgentRegisteredDuplicates()->Vec<(str,str)>{[']
 lines += ['    ('+Lit(k)+','+Lit(v)+'),' for k,v in dup];lines += [']}','']
 data='\n'.join(lines).encode()
 if a.check:assert a.out.read_bytes()==data
 else:a.out.write_bytes(data)
 print(len(rows),'exact synthetic single cases and',len(dup),'argument/result duplicate combinations')
if __name__=='__main__':Main()
