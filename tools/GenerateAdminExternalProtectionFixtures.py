#!/usr/bin/env python3
"""Render exact literal pinned external-key and external-storage mock fixtures.

No upstream module execution or real provider requests. Both source inputs are
read only from the checksum-pinned official Python archive.
"""
from pathlib import Path
import argparse,ast,hashlib,json,tarfile
PIN='3e432ed070623e8b2ea7e131d06b297ca0d36b73'
ARCHIVE_SHA='8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compact(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def br(v):
 s=compact(v);assert '"#' not in s;return 'r#"'+s+'"#'
def subset(graph,roots):
 old=graph['nodes'];seen=set()
 def visit(i):
  if i in seen:return
  seen.add(i);node=old[i]
  for child in node.get('items',[]):visit(child)
  for f in node.get('fields',[]):visit(f['schema'])
 for name in roots:visit(graph['roots'][name])
 ids={i:n for n,i in enumerate(sorted(seen))};nodes=[]
 for i in sorted(seen):
  node=dict(old[i]);
  if 'items' in node:node['items']=[ids[j] for j in node['items']]
  if 'fields' in node:node['fields']=[{**f,'schema':ids[f['schema']]} for f in node['fields']]
  nodes.append(node)
 return {'format':1,'pin':PIN,'roots':{n:ids[graph['roots'][n]] for n in roots},'nodes':nodes}
def literal_module(tar,file):
 entry=tar.getmember('openai-python-'+PIN+'/'+file);assert entry.isfile();s=tar.extractfile(entry).read();tree=ast.parse(s)
 node=next(n for n in tree.body if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id=='PROVIDERS')
 return ast.literal_eval(node.value),hashlib.sha256(s).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args()
 assert H(a.archive)==ARCHIVE_SHA
 with tarfile.open(a.archive,'r:gz') as t:
  storage,storage_sha=literal_module(t,'tests/test_external_storage.py');keys,keys_sha=literal_module(t,'tests/test_external_keys_contract.py')
 assert [x[0]['type'] for x in storage]==['aws','azure','gcp','oci'] and [x['type'] for x in keys]==['aws','gcp','azure']
 def storage_response(provider,id='extstorage_test'):
  return dict(id=id,object='organization.external_storage',project_id='proj_test',provider=provider,geography='US',status='validated',created_at=123,future_configuration_field={'retained':True})
 def key_response(id='extkey_test',object='organization.external_key'):
  return dict(id=id,object=object,type='aws',name='test',api_project_ids=[],workspace_id='',created_at=123)
 def page(item,id,more):return dict(object='list',data=[item],first_id=id,last_id=id,has_more=more)
 audit=dict(id='audit_test',effective_at=123,type='external_storage.registered',future_audit_field={'retained':True});audit['external_storage.registered']={'id':'extstorage_test','data':{'provider':storage[3][1]}}
 model_graph=json.loads((a.repo/'docs/AdvancedWireSchemas.json').read_text());op_graph=json.loads((a.repo/'docs/AdvancedOperationWires.json').read_text());assert model_graph['pin']==op_graph['pin']==PIN
 m=subset(model_graph,['AdvAdminOrganizationExternalStorageConfigurationProvider','AdvAdminOrganizationAuditLogListResponseExternalStorageRegisteredDataProvider','AdvAdminOrganizationExternalStorageConfiguration']);o=subset(op_graph,['OrgExternalStorageCreate.request','OrgExternalStorageCreate.response','OrgExternalStorageList.response','OrgAuditLogsList.response','OrgExternalKeysCreate.request','OrgExternalKeysCreate.response','OrgExternalKeysList.response','OrgExternalKeysRetrieve.response','OrgExternalKeysValidate.response','OrgExternalKeysDelete.response'])
 content=['namespace openai','',f'// Exact literal sources: tests/test_external_storage.py SHA256 {storage_sha}',f'// tests/test_external_keys_contract.py SHA256 {keys_sha}',f'priv fn AdminProtectionModels()->AdvancedWireRegistry fails {{AdvancedWireError}}{{AdvancedWireRegistry.New({br(m)})?}}',f'priv fn AdminProtectionOperations()->AdvancedWireRegistry fails {{AdvancedWireError}}{{AdvancedWireRegistry.New({br(o)})?}}','priv fn AdminProtectionStorageCases()->Vec<(str,str,str)>{[']
 for req,resp in storage:content.append('    ('+json.dumps(req['type'])+','+br({'project_id':'proj_test','provider':req})+','+br(storage_response(resp))+'),')
 content+= [']}','priv fn AdminProtectionKeyCases()->Vec<str>{[',*['    '+br(k)+',' for k in keys],']}']
 values={'StoragePageOne':page(storage_response(storage[0][1],'extstorage_first'),'extstorage_first',True),'StoragePageTwo':page(storage_response(storage[0][1],'extstorage_last'),'extstorage_last',False),'KeyPageOne':page(key_response('extkey_first'),'extkey_first',True),'KeyPageTwo':page(key_response('extkey_last'),'extkey_last',False),'AuditPage':page(audit,'audit_test',False),'AuditItem':audit,'KeyResponse':key_response(),'KeyDelete':key_response(object='organization.external_key.deleted')}
 for name,v in values.items():content.append(f'priv fn AdminProtection{name}()->str{{{br(v)}}}')
 output='\n'.join(content)+'\n'
 if a.check:assert a.out.read_text()==output,'Generated fixture differs'
 else:a.out.write_text(output)
 print('Exact 4 storage,3 key parameter variants, 4 two-page fixtures and pinned OCI audit; model nodes',len(m['nodes']),'operation nodes',len(o['nodes']))
if __name__=='__main__':main()
