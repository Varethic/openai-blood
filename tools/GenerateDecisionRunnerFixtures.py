#!/usr/bin/env python3
"""Extract literal pinned Decisions runner wire and parameter matrices without upstream execution."""
from pathlib import Path
import argparse,ast,hashlib,json,tarfile,copy
PIN='3e432ed070623e8b2ea7e131d06b297ca0d36b73';SHA='8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'
def H(x):return hashlib.sha256(x).hexdigest()
def func(t,name):return next(n for n in t.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name)
def literals(t,name,param):
 for d in func(t,name).decorator_list:
  if isinstance(d,ast.Call) and isinstance(d.func,ast.Attribute) and d.func.attr=='parametrize' and ast.literal_eval(d.args[0])==param:return ast.literal_eval(d.args[1])
 raise ValueError(name)
def br(x):return 'r#"'+json.dumps(x,separators=(',',':'))+'"#'
class Substitute(ast.NodeTransformer):
 def __init__(self,env):self.env=env
 def visit_Name(self,n):return ast.copy_location(ast.Constant(self.env[n.id]),n)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args();assert H(a.archive.read_bytes())==SHA
 with tarfile.open(a.archive,'r:gz') as t:source=t.extractfile(t.getmember('openai-python-'+PIN+'/tests/lib/test_decisions_tool_runner.py')).read()
 tree=ast.parse(source);template=next(n.value for n in func(tree,'decision').body if isinstance(n,ast.Return))
 def decision(value,name='next_action',kind='choice'):return ast.literal_eval(Substitute(dict(value=value,name=name,kind=kind)).visit(copy.deepcopy(template)))
 invalid=[]
 for field,missing,value in literals(tree,'test_requires_complete_decision_metadata_before_dispatch',('field','missing','value')):
  row=decision('act');owner=row if field in ('model','usage') else row['usage']['input_tokens_details'] if field=='cached_tokens' else row['usage']['output_tokens_details'] if field=='reasoning_tokens' else row['usage']
  if missing:del owner[field]
  else:owner[field]=value
  invalid.append(row)
 for fields in literals(tree,'test_complete_choice_required_before_dispatch','fields'):
  row=decision('act');answer=row['answers'][0]
  if 'omit' in fields:del answer[fields['omit']]
  else:answer.update(fields)
  invalid.append(row)
 second=[]
 for value in literals(tree,'test_non_action_response_after_effect_preserves_evidence','value'):
  row=decision(value)
  if value=='other_kind':row=decision('act',kind='predicate')
  if value=='wrong_name':row=decision('act',name='other')
  if value=='refusal':row=decision(None,kind='refusal')
  if value=='extra':row['answers']+=row['answers'][:]
  if value=='missing':row['answers']=[]
  second.append((value=='refusal',row))
 extra=decision('finish');extra['model']='fixture-model-not-from-a-list';extra['extra']=None;extra['usage'].update(input_tokens=-4,output_tokens=9,total_tokens=0,future={'note':'keep'});extra['usage']['input_tokens_details']['future']=None
 valid=func(tree,'test_complete_choice_probability_values_and_extras_remain_native');probabilities=next(n.value for n in valid.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Subscript) and isinstance(n.targets[0].value,ast.Name) and n.targets[0].value.id=='first' and ast.literal_eval(n.targets[0].slice)=='probabilities');extra_answer=decision('finish');extra_answer['answers'][0]['probabilities']=ast.literal_eval(probabilities)
 vals={'Act':decision('act'),'Done':decision('finish'),'Refusal':decision(None,kind='refusal')}
 lines=['namespace openai','',f'// tests/lib/test_decisions_tool_runner.py SHA256 {H(source)}']
 for k,v in vals.items():lines.append(f'priv fn PinnedDecision{k}()->str{{{br(v)}}}')
 lines.append('priv fn PinnedDecisionInvalid()->Vec<str>{['+','.join(br(v) for v in invalid)+']}')
 lines.append('priv fn PinnedDecisionExtras()->Vec<str>{['+','.join(br(v) for v in [extra,extra_answer])+']}')
 lines.append('priv fn PinnedDecisionAfterEffect()->Vec<(bool,str)>{['+','.join('('+str(k).lower()+','+br(v)+')' for k,v in second)+']}')
 out='\n'.join(lines)+'\n';assert len(invalid)==19 and len(second)==7
 if a.check:assert a.out.read_text()==out
 else:a.out.write_text(out)
 print('Pinned Decisions 19 invalid metadata/answer variants, 7 after-effect cases, 2 exact raw extras')
if __name__=='__main__':main()
