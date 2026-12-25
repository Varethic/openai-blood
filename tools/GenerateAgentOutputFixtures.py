#!/usr/bin/env python3
"""Extract exact synthetic Agent final-output source cases without executing Python upstream."""
from pathlib import Path
import argparse,ast,hashlib,tarfile,json,copy
from GenerateAgentBudgetFixtures import PIN,SHA,H,br,func,ret

def Assigned(f,name):
 return next(n.value for n in f.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name)
def Parameter(f,name):
 return next(ast.literal_eval(n.args[1]) for n in f.decorator_list if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='parametrize' and ast.literal_eval(n.args[0])==name)
def Main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args();assert H(a.archive.read_bytes())==SHA
 paths=['tests/lib/streaming/agents/test_output.py','tests/lib/streaming/agents/test_results.py','tests/lib/streaming/agents/test_streams.py']
 with tarfile.open(a.archive,'r:gz') as t:src=[t.extractfile(t.getmember('openai-python-'+PIN+'/'+file)).read() for file in paths]
 output,results,streams=map(ast.parse,src)
 session=ret(streams,'session',dict(status='idle'))
 def Turn(kind):return ret(streams,'turn_event',dict(kind=kind,status='in_progress' if kind=='created' else kind,turn_id='turn_root',subagent_id=None))
 def Message(text,item_id='message_a',index=0):return ret(results,'message',dict(text=text,item_id=item_id,index=index,turn_id='turn_root',phase='final_answer',kind='done'))
 def Body(messages,status='completed'):
  events=[Turn('created'),*messages,Turn(status),{'type':'agent.session.idle','session':session}]
  return ''.join('data: '+json.dumps({'event_id':str(i),**event},separators=(',',':'))+'\n\n' for i,event in enumerate(events))
 text=ast.literal_eval(Assigned(func(output,'test_typed_result'),'text'));bad=Parameter(func(output,'test_parse_error_preserves_successful_raw_result'),'text');f=func(output,'test_final_text_parts_are_parsed_independently');first=ast.literal_eval(Assigned(f,'first'));second=ast.literal_eval(Assigned(f,'second'));cases=Parameter(f,'case');assert cases==['messages','parts','invalid_later','invalid_first','empty','split_json']
 variants=[[[first],[second]],[[first,second]],[[first],['invalid JSON']],[['invalid JSON'],[second]],[],[[first[:10],first[10:]]]]
 rows=[]
 for case,parts in zip(cases,variants):
  messages=[]
  for i,texts in enumerate(parts):
   event=Message('answer',f'message_{i}',i);event['item']['content']=[{'type':'output_text','text':t,'annotations':[]} for t in texts];messages.append(event)
  rows.append((case,Body(messages),''.join(t for texts in parts for t in texts),parts,case in ('messages','parts')))
 def Literal(v):return json.dumps(v,ensure_ascii=True,separators=(',',':'))
 def Arr(v):return Literal(v)
 lines=['namespace openai','',*[f'// {f} SHA256 {H(s)}' for f,s in zip(paths,src)],f'priv fn PinnedAgentOutputTypedText()->str{{{Literal(text)}}}',f'priv fn PinnedAgentOutputTypedBody()->str{{{Literal(Body([Message(text)]))}}}']
 lines.append('priv fn PinnedAgentOutputParseErrors()->Vec<(str,str)>{['+','.join(f'({Literal(t)},{Literal(Body([Message(t)]))})' for t in bad)+']}')
 lines.append(f'priv fn PinnedAgentOutputFailedBody()->str{{{Literal(Body([Message("not json")],"failed"))}}}')
 lines.append(f'priv fn PinnedAgentOutputURLBody()->str{{{Literal(Body([Message(json.dumps({"url":"https://example.com/"},separators=(",",":")))]))}}}')
 lines.append(f'priv fn PinnedAgentOutputListBody()->str{{{Literal(Body([Message(json.dumps(["one"],separators=(",",":")))]))}}}')
 f=func(output,'test_pydantic_dataclass_output')
 messageCall=next(n for n in ast.walk(f) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='message')
 dataclassText=ast.literal_eval(messageCall.args[0]);assert dataclassText=='{"summary":"done"}'
 lines.append(f'priv fn PinnedAgentOutputDataclassBody()->str{{{Literal(Body([Message(dataclassText)]))}}}')

 warning=func(results,'test_result_schema_warning');values=[]
 for node in warning.body:
  if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Subscript) and ast.unparse(node.targets[0])=="event['item']['content'][0]['text']":values.append(ast.literal_eval(node.value))
 assert values==[['synthetic-answer'],'synthetic-answer']
 lines.append('priv fn PinnedAgentOutputSchemaCases()->Vec<(bool,str)>{[')
 for value in values:
  event=Message('answer');event['item']['content'][0]['text']=value
  lines.append('    ('+str(isinstance(value,str)).lower()+','+Literal(Body([event]))+'),')
 lines.append(']}')
 lines.append('priv fn PinnedAgentOutputPartCases()->Vec<(str,str,str,Vec<Vec<str>>,bool)>{[')
 for case,wire,joined,parts,valid in rows:lines.append('    ('+','.join([Literal(case),Literal(wire),Literal(joined),Arr(parts),str(valid).lower()])+'),')
 lines.append(']}');out='\n'.join(lines)+'\n'
 if a.check:assert a.out.read_text()==out
 else:a.out.write_text(out)
 print('Exact synthetic Agent output: typed result, two parse failures, failed turn, URL/list output and all six final-part layouts')
if __name__=='__main__':Main()
