#!/usr/bin/env python3
"""Extract only exact synthetic pinned Agent session state literals; never run upstream."""
import argparse,ast,copy,hashlib,json,tarfile
from pathlib import Path
PIN='3e432ed070623e8b2ea7e131d06b297ca0d36b73'
SHA='8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'
def Hash(data):return hashlib.sha256(data).hexdigest()
def Function(tree,name):
    rows=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name];assert len(rows)==1;return rows[0]
def Assignment(nodes,name):
    vals=[n.value for n in nodes if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id==name]
    vals += [n.value for n in nodes if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name]
    assert len(vals)==1,(name,vals);return vals[0]
def RawLiteral(obj):
    text=json.dumps(obj,ensure_ascii=False,separators=(',',':'));assert '"#' not in text
    return 'r#"'+text+'"#'
class IdleLiteral(ast.NodeTransformer):
    def visit_Name(self,node):
        assert node.id=='status';return ast.copy_location(ast.Constant('idle'),node)
class StateLiteral(ast.NodeTransformer):
    def __init__(self,values):self.values=values
    def visit_Name(self,node):
        assert node.id in self.values,node.id
        return ast.copy_location(ast.parse(repr(self.values[node.id]),mode='eval').body,node)
    def visit_IfExp(self,node):
        assert isinstance(node.test,ast.Compare) and isinstance(node.test.left,ast.Name) and len(node.test.ops)==len(node.test.comparators)==1 and isinstance(node.test.ops[0],ast.Eq)
        value=self.values[node.test.left.id]==ast.literal_eval(node.test.comparators[0])
        return self.visit(node.body if value else node.orelse)
def Subset(graph,roots):
    nodes=graph['nodes'];seen=set()
    def visit(i):
        if i in seen:return
        seen.add(i)
        for j in nodes[i].get('items',[]):visit(j)
        for f in nodes[i].get('fields',[]):visit(f['schema'])
    for root in roots:visit(graph['roots'][root])
    ids={i:n for n,i in enumerate(sorted(seen))};out=[]
    for i in sorted(seen):
        node=copy.deepcopy(nodes[i])
        if 'items' in node:node['items']=[ids[j] for j in node['items']]
        if 'fields' in node:node['fields']=[{**f,'schema':ids[f['schema']]} for f in node['fields']]
        out.append(node)
    return {'format':1,'pin':PIN,'roots':{n:ids[graph['roots'][n]] for n in roots},'nodes':out}
def Main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',required=True,type=Path);p.add_argument('--repo',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--check',action='store_true');a=p.parse_args()
    assert Hash(a.archive.read_bytes())==SHA
    names=['tests/test_agent_session_update.py','tests/test_agent_session_expiration.py','tests/test_agent_session_response_fields.py','tests/lib/streaming/agents/test_streams.py']
    with tarfile.open(a.archive,'r:gz') as tar:
        blobs={}
        for name in names:
            m=tar.getmember('openai-python-'+PIN+'/'+name);assert m.isfile() and m.size<1024*1024;blobs[name]=tar.extractfile(m).read()
    trees=[ast.parse(blobs[n]) for n in names]
    update,expiration,response,stream=trees
    cases=ast.literal_eval(Assignment(update.body,'CASES'));assert len(cases)==15
    source=ast.literal_eval(Assignment(Function(update,'test_copying_session_fields_does_not_clear_access_programs').body,'source'))
    fn=Function(expiration,'test_create_session_expiration')
    initial=ast.literal_eval(Assignment(fn.body,'body'))
    mode=ast.literal_eval(fn.decorator_list[0].args[1]);assert mode==['omitted','null','value']
    expiration_value=next(n.body for n in ast.walk(fn) if isinstance(n,ast.IfExp) and isinstance(n.body,ast.Dict));expiration_value=ast.literal_eval(expiration_value)
    session=ast.literal_eval(IdleLiteral().visit(copy.deepcopy(next(n.value for n in Function(stream,'session').body if isinstance(n,ast.Return)))))
    exp=[]
    for m in mode:
        body=copy.deepcopy(initial);snapshot=copy.deepcopy(session)
        if m!='omitted':body['expires_after']=expiration_value if m=='value' else None;snapshot['expires_after']=body['expires_after']
        exp.append((m,body,snapshot))
    cf=Function(response,'test_session_access_programs_preserve_raw_response')
    selections=ast.literal_eval(cf.decorator_list[0].args[1]);assert len(selections)==5
    rf=Function(response,'test_agent_session_response_fields');modes=ast.literal_eval(rf.decorator_list[0].args[1]);assert modes==['value','null','omitted']
    projections=[]
    for m in modes:
        req=ast.literal_eval(StateLiteral({'mode':m}).visit(copy.deepcopy(Assignment(rf.body,'request'))))
        ss=ast.literal_eval(StateLiteral({'request':req}).visit(copy.deepcopy(Assignment(rf.body,'session'))))
        turn=ast.literal_eval(Assignment(rf.body,'turn'))
        if m!='omitted':
            ss['prompt_cache_options']={'ttl':'12h'} if m=='value' else None
            turn['prompt_cache_options']={'ttl':'30m'} if m=='value' else None
        projections.append((m,ss,turn))
    graph=json.loads((a.repo/'docs/AdvancedOperationWires.json').read_text())
    # Wire registry roots: only session creation and update needed.
    g=Subset(graph,['BetaAgentsSessionsCreate.request','BetaAgentsSessionsUpdate.request'])
    out=['namespace openai','',*['// Pinned SHA256 '+name+' '+Hash(blobs[name]) for name in names], 'priv fn PinnedAgentSessionStateRegistry()->AdvancedWireRegistry fails {AdvancedWireError}{AdvancedWireRegistry.New('+RawLiteral(g)+')?}', 'priv fn PinnedAgentSessionStateUpdateCases()->Vec<str>{[']
    out += ['    '+RawLiteral(x)+',' for x in cases];out+= [']}','priv fn PinnedAgentSessionStateCopySource()->str{'+RawLiteral(source)+'}','priv fn PinnedAgentSessionStateExpiryCases()->Vec<(str,str,str)>{[']
    out += ['    ('+json.dumps(m)+','+RawLiteral(b)+','+RawLiteral(s)+'),' for m,b,s in exp];out+= [']}','priv fn PinnedAgentSessionStateAccessCases()->Vec<(str,Option<str>)>{[']
    out += ['    ('+RawLiteral({'id':'session_test',**fields})+','+('.None' if v is None else '.Some('+json.dumps(v)+')')+'),' for fields,v in selections];out += [']}','']
    out += ['priv fn PinnedAgentSessionStateResponseCases()->Vec<(str,str,str)>{[']
    out += ['    ('+json.dumps(m)+','+RawLiteral(ss)+','+RawLiteral(t)+'),' for m,ss,t in projections];out += [']}','']
    data='\n'.join(out).encode()
    if a.check:assert a.out.read_bytes()==data,a.out
    else:a.out.write_bytes(data)
    print(len(cases),'session update bodies;',len(exp),'expiration states;',len(selections),'raw access-program states; exact pinned literal extraction')
if __name__=='__main__':Main()
