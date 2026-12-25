"""Generate source-pinned Agent/Responses schema fixtures using explicit audited Pydantic v2 models.
No OpenAI client imports, no network, no ambient credentials. Developer-only fixture oracle.
"""
from __future__ import annotations
import argparse,ast,copy,hashlib,json,tarfile
import importlib.metadata
from pathlib import Path
from typing import Any,Literal,TypeVar
from typing_extensions import TypeGuard
from enum import Enum
import inspect
import pydantic
from pydantic import BaseModel,Field,HttpUrl,constr

Pin='3e432ed070623e8b2ea7e131d06b297ca0d36b73'
ArchiveSha='8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'
Sources={
 'tests/lib/streaming/agents/test_output.py':'d5ab35421b42968641dcb9122940a3879c428ecb611ec6413939ce5754982ac5',
 'src/openai/lib/_pydantic.py':'2e7bae1a7927ef2272f54501e3f7b7bd6e69a60253abfddae94088c096a933d7',
 'src/openai/_compat.py':'6416f2b2055a3707cb9450cd1543eda23126dfbec472156691b711910273b3bf',
}
OracleVersion='2.13.4'
CoreVersion='2.46.4'
def HashBytes(data):return hashlib.sha256(data).hexdigest()
def Dump(value):return json.dumps(value,ensure_ascii=True,separators=(',',':'))
def RawLiteral(value):return 'r########"'+Dump(value)+'"########'
def LoadSource(archive):
 assert HashBytes(archive.read_bytes())==ArchiveSha,'not the pinned archive'
 out={}
 with tarfile.open(archive,'r:gz') as t:
  for name,expected in Sources.items():
   member=t.getmember(f'openai-python-{Pin}/{name}')
   assert member.isfile() and member.size<1024*1024
   data=t.extractfile(member).read()
   assert HashBytes(data)==expected,name
   out[name]=ast.parse(data)
 return out
def RunNodes(nodes):
 future=ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0)
 module=ast.fix_missing_locations(ast.Module(body=[future,*nodes],type_ignores=[]))
 exec(compile(module,'<verified-pinned-schema-only>','exec'),globals())
def LoadClasses(tree,names):
 for name in names:
  found=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==name]
  assert len(found)==1,name
  RunNodes(found)
def LocalModel(tree,function,name):
 fn=next(n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==function)
 found=[n for n in fn.body if isinstance(n,ast.ClassDef) and n.name==name]
 assert len(found)==1,(function,name)
 RunNodes(found)
 return globals()[name]
def LoadOracle(src):
 # Only the exact reviewed pure functions from the hash-verified pinned
 # source are materialized. No third-party client, modules or tests executed.
 globals().update(PYDANTIC_V1=False,NOT_GIVEN=object(),_is_dict=lambda x:isinstance(x,dict),is_list=lambda x:isinstance(x,list),_ModelT=TypeVar('_ModelT'))
 compat=src['src/openai/_compat.py']
 RunNodes([n for n in compat.body if isinstance(n,ast.FunctionDef) and n.name=='model_json_schema'])
 p=src['src/openai/lib/_pydantic.py']
 selected={'to_strict_json_schema','_ensure_strict_json_schema','_normalize_discriminated_unions','_definition_key','_has_disjoint_tags','resolve_ref','is_basemodel_type','is_dict','has_more_than_n_keys'}
 nodes=[n for n in p.body if isinstance(n,ast.FunctionDef) and n.name in selected]
 assert {n.name for n in nodes}==selected
 RunNodes(nodes)
def Build(src):
 t=src['tests/lib/streaming/agents/test_output.py']
 LoadClasses(t,['Report','NestedReport','Cat','Dog','PetReport','RecursiveReport','NullableChild','NullableReport','NullableTree','LocalURLReport'])
 rows=[]
 def Add(definition,model,extra=None,reject=False):
  node=next(n for n in t.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==definition)
  schema=model_json_schema(model)
  original=copy.deepcopy(schema)
  try:expected=to_strict_json_schema(model)
  except ValueError as error:
   assert reject and 'Unexpected $ref format' in str(error)
   expected=None
  else:assert not reject
  assert model_json_schema(model)==original
  rows.append({'upstream':f'tests/lib/streaming/agents/test_output.py::{definition}','sourceLine':node.lineno,'label':f'Pinned Agent explicit schema {definition[5:]}','model':model.__name__,'schema':schema,'expected':expected,'extra':extra})
 Add('test_agents_format',NestedReport)
 Add('test_mapping_schema_matches_responses_without_mutating_tools',LocalModel(t,'test_mapping_schema_matches_responses_without_mutating_tools','WithMap'),'map')
 Add('test_schema_normalizes_defaults_without_mutating_model',LocalModel(t,'test_schema_normalizes_defaults_without_mutating_model','WithDefault'),'default')
 Add('test_unique_items_matches_responses',LocalModel(t,'test_unique_items_matches_responses','WithSet'))
 Add('test_discriminated_union_matches_responses',PetReport)
 Add('test_custom_reference_to_union_branch',LocalModel(t,'test_custom_reference_to_union_branch','WithCat'))
 Add('test_fixed_tuple_matches_responses',LocalModel(t,'test_fixed_tuple_matches_responses','TupleReport'))
 Add('test_recursive_references_preserved',RecursiveReport)
 for name,annotation in [('AnyReport',Any),('URLReport',HttpUrl)]:
  Add('test_field_types_match_responses',type(name,(BaseModel,),{'__annotations__':{'value' if name=='AnyReport' else 'url':annotation}}))
 Add('test_nullable_schema_matches_responses',NullableReport,'nullable')
 Add('test_nullable_recursive_refs_and_aliases_match_responses',NullableTree)
 Add('test_nullable_recursive_refs_and_aliases_match_responses',LocalModel(t,'test_nullable_recursive_refs_and_aliases_match_responses','Aliased'))
 for value in ['say "hello"','two\nlines',(1,2)]:
  enum=Enum('Example',{'A':value,'B':'other'})
  Add('test_enum_literals_match_responses',type('EnumReport',(BaseModel,),{'__annotations__':{'value':enum}}))
 Add('test_property_literals_match_responses',LocalModel(t,'test_property_literals_match_responses','Aliased'))
 keyType=constr(pattern='^item_')
 Add('test_pattern_keyed_mapping_matches_responses',type('PatternMapping',(BaseModel,),{'__annotations__':{'values':dict[keyType,str]}}))
 Add('test_bare_mapping_and_empty_fixed_object_match_responses',type('BareMapping',(BaseModel,),{'__annotations__':{'value':dict}}))
 Add('test_bare_mapping_and_empty_fixed_object_match_responses',type('EmptyReport',(BaseModel,),{}))
 for value in ['say "hello"','two\nlines']:
  Add('test_single_literals_match_responses',type('LiteralReport',(BaseModel,),{'__annotations__':{'value':Literal[value]}}))
 external=pydantic.create_model('ExternalReference',__config__=pydantic.ConfigDict(json_schema_extra={'$ref':'https://example.com/schema.json'}),value=(str,...))
 Add('test_inherited_schema_conversion_errors_are_preserved',external,reject=True)
 Add('test_schema_is_sent_and_api_rejection_is_preserved',pydantic.RootModel[list[str]],'rejection')
 Add('test_schema_is_sent_and_api_rejection_is_preserved',pydantic.create_model('MappingOutput',value=(dict[str,str],...)),'rejection')
 Add('test_schema_is_sent_and_api_rejection_is_preserved',LocalURLReport,'rejection')
 return rows
Prefix='''namespace openai

// Generated using the pinned Python strict-schema normalizer and Pydantic
// v2.13.4, then consumed by actual native Agent and Responses wire builders.
@derive(std.Json)
priv struct PinnedAgentSchemaMap {pub value:Map<str,str>}
@derive(std.Json)
priv struct PinnedAgentSchemaDefault {pub value:str="default"}
@derive(std.Json)
priv struct PinnedAgentSchemaNullable {pub optional:Option<str>=.None;pub values:Vec<Option<str>>}

priv fn CheckPinnedAgentSchema(raw:str,expected:str)->std.json.Value fails {SdkError,std.json.Bad,std.NotFound}{
    let schema=std.json.Value.parse(raw)?
    let before=schema.encode()
    let request=WithStrictAgentOutputSchema(BetaAgentsSessionsCreateRequest {},schema)?
    let .Some(agent)=request.agent else{fail SdkError.InvalidResponse}
    let .Some(.Some(text))=agent.text else{fail SdkError.InvalidResponse}
    let .Some(.Some(format))=text.format else{fail SdkError.InvalidResponse}
    assert format.value.len()==2 && format.value.get("type")? is .Str {value:"json_schema"}
    assert format.value.get_view("strict").is_none() && format.value.get_view("name").is_none()
    let parsed=format.value.get("schema")?
    let target=std.json.Value.parse(expected)?
    assert ResponseTypedWireEqual(parsed,target)
    let responses=PrepareStrictResponseSchema(ResponseJsonSchemaFormat {name:"fixture",schema:schema.clone()})?
    assert responses.strict==.Some(true) && ResponseTypedWireEqual(responses.schema,target)
    assert schema.encode()==before
    parsed
}
@derive(Copy)
priv enum PinnedAgentSchemaRejectionIssue {Unexpected}
priv fn CheckPinnedAgentSchemaRejection(raw:str,expected:str)->bool fails {PinnedAgentSchemaRejectionIssue}{
    try{
        let schema=std.json.Value.parse(raw)?
        let target=std.json.Value.parse(expected)?
        let errorBody=r#"{"message":"This schema is not supported","type":"invalid_request_error","code":"invalid_json_schema"}"#
        let route=http.StubRoute.text(.Post,.Target {target:"/v1/agents/sessions"},400,r#"{"error":{"message":"This schema is not supported","type":"invalid_request_error","code":"invalid_json_schema"}}"#)
        provide {http.Client.Stub(http.ClientStubConfig.empty().with_route(route)),std.sim.SimClockStore,std.sim.SimClock}{
            let config=SdkConfig {apiKey:"synthetic",baseUrl:"https://example.test/v1"}
            let base=std.json.decode<BetaAgentsSessionsCreateRequest>(r#"{"agent":{"model":"test-model"},"environment":{"type":"none"},"input":"Summarize the document.","stream":true}"#)?
            let typed=WithStrictAgentOutputSchema(base,schema)?
            let call=PrepareBetaAgentsSessionsCreate(config,typed)?.WithHeaders([QueryParam {name:"Accept",value:"text/event-stream"}]).Prepared<std.json.Value>()
            let client=NewSdkClient(config)?.WithOptions(SdkClientOptions {maxRetries:.Some(0)})?
            let attempted=try client.Open(call)
            match move attempted{
                .Err(.Status {error})=>{
                    assert error.statusCode==400 && error.code==.Some("invalid_json_schema") && error.message==.Some("This schema is not supported")
                    let .Json {value}=error.ErrorDetailBody() else{fail PinnedAgentSchemaRejectionIssue.Unexpected}
                    assert ResponseTypedWireEqual(value,std.json.Value.parse(errorBody)?)
                },
                .Ok(opened)=>{http.OpenedResponse.close_quiet(move opened);fail PinnedAgentSchemaRejectionIssue.Unexpected},
                .Err(_)=>fail PinnedAgentSchemaRejectionIssue.Unexpected,
            }
            assert http.ClientStubCtrl.request_count()==1 && http.ClientStubCtrl.open_body_count()==0
            let requests=http.ClientStubCtrl.requests();assert requests[0].headers.get("OpenAI-Beta")==.Some("agents=v1")
            let .Json {data}=requests[0].body else{fail PinnedAgentSchemaRejectionIssue.Unexpected}
            let body=std.json.Value.parse(data)?
            let format=body.get("agent")?.get("text")?.get("format")?
            assert body.get_view("output_type").is_none() && format.len()==2 && format.get("type")? is .Str {value:"json_schema"}
            assert ResponseTypedWireEqual(format.get("schema")?,target)
        }
        true
    }catch{_=>fail PinnedAgentSchemaRejectionIssue.Unexpected}
}
'''
def Render(rows):
 groups={}
 for r in rows:groups.setdefault(r['label'],[]).append(r)
 out=[Prefix]
 for name,rs in groups.items():
  out.append(f'test "{name}" {{')
  if rs[0]['extra']=='rejection':
   pairs=','.join(f'({RawLiteral(x["schema"])},{RawLiteral(x["expected"])})' for x in rs)
   out.extend([f'    let cases:Vec<(str,str)>=[{pairs}]',
    '    for (schema,expected) in cases{assert CheckPinnedAgentSchemaRejection(schema,expected)?}',
    '    provide {std.tasks.Tasks=std.tasks.PoolTasks}{let results=std.tasks.for_n_bounded<Result<bool,PinnedAgentSchemaRejectionIssue>>(cases.len(),2,|i:u64|try CheckPinnedAgentSchemaRejection(cases[i].0,cases[i].1));assert results.len()==cases.len();for r in results{assert r is .Ok(true)}}',
    '}\n'])
   continue
  for i,r in enumerate(rs):
   if r['expected'] is None:
    out.append(f'    let invalid=std.json.Value.parse({RawLiteral(r["schema"])})?')
    out.append('    assert (try WithStrictAgentOutputSchema(BetaAgentsSessionsCreateRequest {},invalid)) is .Err(SdkError.InvalidRequest)')
    out.append('    assert (try PrepareStrictResponseSchema(ResponseJsonSchemaFormat {name:"fixture",schema:invalid})) is .Err(SdkError.InvalidRequest)')
    continue
   out.append(f'    let _result{i}=CheckPinnedAgentSchema({RawLiteral(r["schema"])},{RawLiteral(r["expected"])})?')
   if r['extra']=='map':
    out.extend([
      f'    let source=std.json.Value.parse({RawLiteral(r["schema"])})?',
      '    let tool=AgentFunctionTool.New("lookup","fixture",source)?',
      '    let before=tool.Wire()?.value.get("parameters")?',
      f'    let _=CheckPinnedAgentSchema({RawLiteral(r["schema"])},{RawLiteral(r["expected"])})?',
      '    assert ResponseTypedWireEqual(before,tool.Wire()?.value.get("parameters")?) && ResponseTypedWireEqual(before,source)',
      '    let call=AdvBetaAgentSessionRequiredActionSessionRequiredActionResourceFunctionCall {typeValue:"function_call",name:"lookup",callId:"fixture",turnId:"fixture",arguments:std.json.Value.parse(r#"{"value":{"label":"example"}}"#)?}',
      '    let arguments=tool.DecodeArguments<PinnedAgentSchemaMap>(call)?',
      '    assert tool.OutputFromJson(arguments.value)? is .Text {text:r#"{"label":"example"}"#}',
      '    let ledger=AgentExplicitInvocationLedger.New()?;let callbacks:u64=0',
      '    let receipt=ledger.InvokeOnce<PinnedAgentSchemaMap>(tool,call,|_value:PinnedAgentSchemaMap,_raw:std.json.Value|->bool{true},|value:PinnedAgentSchemaMap|->Option<std.json.Value>{callbacks+=1;let output:Option<std.json.Value>=try std.json.Value.parse(std.json.encode(value.value));output})?',
      '    assert callbacks==1 && receipt.state==.Succeeded && receipt.submission is .Some(sub) && sub.completion is .Succeeded {output:.Text {text:r#"{"label":"example"}"#}}',

    ])
   if r['extra']=='default':
    out.append('    assert std.json.decode<PinnedAgentSchemaDefault>("{}")?.value=="default"')
   if r['extra']=='nullable':
    out.append('    let local=std.json.decode<PinnedAgentSchemaNullable>(r#"{"values":[null]}"#)?')
    out.append('    assert local.optional.is_none() && local.values.len()==1 && local.values[0].is_none()')
  out.append('}\n')
 return '\n'.join(out).replace('pub optional:Option<str>=.None;pub values:Vec<Option<str>>','pub optional:Option<str>=.None\n    pub values:Vec<Option<str>>')
def Main():
 ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--check',action='store_true');a=ap.parse_args()
 assert pydantic.__version__==OracleVersion,('oracle version',pydantic.__version__)
 assert importlib.metadata.version('pydantic_core')==CoreVersion
 src=LoadSource(a.archive);LoadOracle(src);rows=Build(src)
 paths={
  'tests/Advanced/PinnedAgentOutputSchemaParityTests.blood':Render(rows).encode(),
  'docs/AgentOutputSchemaParityCases.json':(json.dumps({'pin':Pin,'archiveSha256':ArchiveSha,'pydanticOracle':OracleVersion,'pydanticCoreOracle':CoreVersion,'sources':Sources,'rows':rows},ensure_ascii=True,indent=2)+'\n').encode(),
 }
 for name,data in paths.items():
  p=a.repo/name
  if a.check:assert p.read_bytes()==data,name
  else:p.write_bytes(data)
 print(len(rows),'source-derived schema inputs,',len({x['upstream'] for x in rows}),'pinned test definitions')
if __name__=='__main__':Main()
