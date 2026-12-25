#!/usr/bin/env python3
"""Read exact pinned AST-literal Agent result collections, no upstream execution."""
import argparse,ast,copy,json,tarfile
from pathlib import Path
from GenerateAgentBudgetFixtures import PIN,SHA,H,func,ret

def Main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args();assert H(a.archive.read_bytes())==SHA
 files=['tests/lib/streaming/agents/test_results.py','tests/lib/streaming/agents/test_streams.py']
 with tarfile.open(a.archive,'r:gz') as t:src=[t.extractfile(t.getmember('openai-python-'+PIN+'/'+f)).read() for f in files]
 results,streams=map(ast.parse,src)
 def Session(status='idle'):return ret(streams,'session',dict(status=status))
 def Turn(kind,turn_id='turn_root',subagent_id=None):return ret(streams,'turn_event',dict(kind=kind,status='in_progress' if kind=='created' else kind,turn_id=turn_id,subagent_id=subagent_id))
 def Message(text='answer',item_id='message_a',index=0,turn_id='turn_root',phase='final_answer',kind='done'):return ret(results,'message',dict(text=text,item_id=item_id,index=index,turn_id=turn_id,phase=phase,kind=kind))
 def Call(arguments='{"query":"test"}',call_id='call_test'):return ret(streams,'call',dict(arguments=arguments,call_id=call_id))
 def Idle():return {'type':'agent.session.idle','session':Session()}
 funcs={'session':Session,'turn_event':Turn,'message':Message,'call':Call,'idle':Idle}
 def Evaluate(n,env):
  if isinstance(n,ast.Constant):return n.value
  if isinstance(n,ast.Name):return copy.deepcopy(env[n.id])
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in funcs:return funcs[n.func.id](*[Evaluate(v,env) for v in n.args],**{k.arg:Evaluate(k.value,env) for k in n.keywords})
  if isinstance(n,ast.List):
   out=[]
   for x in n.elts:
    if isinstance(x,ast.Starred):out.extend(Evaluate(x.value,env))
    else:out.append(Evaluate(x,env))
   return out
  if isinstance(n,ast.Dict):
   d={}
   for k,v in zip(n.keys,n.values):
    if k is None:d.update(Evaluate(v,env))
    else:d[Evaluate(k,env)]=Evaluate(v,env)
   return d
  raise ValueError(ast.dump(n))
 def Body(name,env={}):
  f=func(results,name);n=next(x.value for x in f.body if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Attribute) and x.targets[0].attr=='body');assert isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ('EventBody','BrokenBody');return Evaluate(n.args[0],env)
 def Parameter(name,key):
  f=func(results,name);return next(d.args[1] for d in f.decorator_list if isinstance(d,ast.Call) and isinstance(d.func,ast.Attribute) and d.func.attr=='parametrize' and ast.literal_eval(d.args[0])==key)
 def StateFor(name):
  f=func(results,name);state=Evaluate(next(n.value for n in f.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='state'),{})
  literal=next(n.value for n in f.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Subscript) and isinstance(n.targets[0].value,ast.Name) and n.targets[0].value.id=='state');state['required_actions']=Evaluate(literal,{});return state
 def Frames(events):return ['data: '+json.dumps({'event_id':str(i),**event},separators=(',',':'))+'\n\n' for i,event in enumerate(events)]
 rows=[]
 def Add(label,events,reason,text,reads,messages,actions=0,broken=False,turn_status='completed'):
  rows.append((label,Frames(events),reason,text,reads,messages,actions,broken,turn_status))
 Add('ordered',Body('test_result_selects_ordered_final_messages'),'completed','firstsecond',12,2)
 server=next(n for n in streams.body if isinstance(n,ast.ClassDef) and n.name=='Server');ctor=func(server,'__init__');default=next(n.value for n in ctor.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Attribute) and n.targets[0].attr=='body');assert default.func.id=='EventBody';Add('empty',Evaluate(default.args[0],{}),'completed','',3,0)
 for status in ast.literal_eval(Parameter('test_unsuccessful_turn','status')):Add('unsuccessful-'+status,Body('test_unsuccessful_turn',dict(status=status)),status,'answer',4,1,turn_status=status)
 tails=Evaluate(Parameter('test_incomplete_answer','tail'),{});
 for tail in tails:Add('incomplete-'+str(len(tail)),Body('test_incomplete_answer',dict(tail=tail)),'incomplete','',len(tail)+1,0,turn_status='completed' if tail else 'in_progress')
 Add('legacy-null-phase',Body('test_legacy_null_phase_is_collected'),'completed','answer',4,1)
 Add('unhandled-action',Body('test_unhandled_action',dict(state=StateFor('test_unhandled_action'))),'requires-action','',3,0,1,turn_status='in_progress')
 Add('transport-partial',Body('test_transport_error_retains_partial_answer'),'incomplete','answer',2,1,broken=True,turn_status='in_progress')
 Add('first-boundary',Body('test_result_stops_at_first_turn_boundary'),'completed','answer',4,1)
 Add('late-added',Body('test_late_added_snapshot_does_not_reopen_completed_message'),'completed','answer',5,1)
 for phase in ast.literal_eval(Parameter('test_completed_commentary_is_excluded','initial_phase')):Add('commentary-'+str(phase),Body('test_completed_commentary_is_excluded',dict(initial_phase=phase)),'completed','',5,0)
 f=func(results,'test_only_completed_message_snapshots_supply_text');delta=next(n.value for n in f.body if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id=='text_event');delta=Evaluate(delta,{})
 key=next(d for d in f.decorator_list if isinstance(d,ast.Call) and isinstance(d.func,ast.Attribute) and d.func.attr=='parametrize');assert ast.literal_eval(key.args[0])=='phase,turn_id,expected'
 for phase,turn_id,expected in ast.literal_eval(key.args[1]):Add('completed-only-'+phase+'-'+turn_id,Body('test_only_completed_message_snapshots_supply_text',dict(phase=phase,turn_id=turn_id,text_event=delta)),'completed',expected,6,int(bool(expected)))
 f=func(results,'test_resolved_action_is_not_reported_again');state=StateFor('test_resolved_action_is_not_reported_again');initial=next(n.value for n in f.body if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id=='events');conditional=next(n for n in f.body if isinstance(n,ast.If) and isinstance(n.test,ast.Name) and n.test.id=='resumed');append=conditional.body[0].value;assert append.func.attr=='append';extend=next(n.value for n in f.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='extend')
 for resumed in ast.literal_eval(Parameter('test_resolved_action_is_not_reported_again','resumed')):
  events=Evaluate(initial,dict(state=state));events+=([Evaluate(append.args[0],{})] if resumed else []);events+=Evaluate(extend.args[0],{});Add('resolved-'+str(resumed),events,'completed','answer',len(events),1)
 assert len(rows)==18
 def Literal(v):return json.dumps(v,ensure_ascii=True,separators=(',',':'))
 lines=['namespace openai','',*[f'// {f} SHA256 {H(s)}' for f,s in zip(files,src)],'priv fn PinnedAgentCollectionCases()->Vec<(str,Vec<str>,str,str,u64,u64,u64,bool,str)>{[']
 for label,events,reason,text,reads,messages,actions,broken,status in rows:lines.append(f'    ({Literal(label)},{Literal(events)},{Literal(reason)},{Literal(text)},{reads}u64,{messages}u64,{actions}u64,{str(broken).lower()},{Literal(status)}),')
 lines.append(']}');out='\n'.join(lines)+'\n'
 if a.check:assert a.out.read_text()==out
 else:a.out.write_text(out)
 print('Exact pinned Agent result collection 18 frame scenarios, including actual partial read fault fixture')
if __name__=='__main__':Main()
