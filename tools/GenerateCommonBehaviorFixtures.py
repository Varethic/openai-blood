"""Read the exact pinned public upstream archive; emit offline Blood fixtures.
No Python SDK import/execution or network. Requests are AST literal calls, while
positive response bodies are independent synthetic schema-conforming fixtures.
"""
from __future__ import annotations

import argparse
import ast
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import tarfile
from urllib.parse import quote, urlencode

PIN = '3e432ed070623e8b2ea7e131d06b297ca0d36b73'
ARCHIVE_SHA = '8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'
FILES = [
    'tests/api_resources/chat/test_completions.py',
    'tests/api_resources/chat/completions/test_messages.py',
    'tests/api_resources/test_embeddings.py',
    'tests/api_resources/test_moderations.py',
    'tests/api_resources/test_models.py',
]

def compact(v):
    return json.dumps(v, ensure_ascii=True, separators=(',', ':'))

def blood_str(v):
    # Literal fixture data cannot escape into Blood string interpolation.
    for n in range(1, 20):
        q = '#' * n
        if '"' + q not in v:
            return f'r{q}"{v}"{q}'
    raise ValueError('unrepresentable raw fixture string')

def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return dotted(node.value) + '.' + node.attr
    return ''

def read_source(tar, path):
    raw = tar.extractfile(f'openai-python-{PIN}/{path}')
    assert raw is not None
    return raw.read()

def extract_rows(tar):
    rows = []
    for path in FILES:
        root = ast.parse(read_source(tar, path), filename=path)
        for cls in root.body:
            if not isinstance(cls, ast.ClassDef):
                continue
            for node in cls.body:
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or not node.name.startswith('test_'):
                    continue
                calls = []
                for call in ast.walk(node):
                    if not isinstance(call, ast.Call):
                        continue
                    fq = dotted(call.func)
                    if fq.startswith(('client.', 'async_client.')) and fq.rsplit('.', 1)[-1] in {'create','retrieve','list','update','delete'}:
                        calls.append(call)
                assert len(calls) == 1, (path, node.name, calls)
                call = calls[0]
                fq = dotted(call.func).split('.', 1)[1]
                mode = 'raw' if '.with_raw_response.' in fq else 'streaming' if '.with_streaming_response.' in fq else 'normal'
                route = fq.replace('.with_raw_response.', '.').replace('.with_streaming_response.', '.')
                args = [ast.literal_eval(value) for value in call.args]
                kwargs = {kw.arg:ast.literal_eval(kw.value) for kw in call.keywords}
                assert len(kwargs) == len(call.keywords) and None not in kwargs
                if route == 'chat.completions.create' and kwargs.get('stream') is True:
                    route += '.Streaming'
                rows.append(dict(upstream=f'{path}::{cls.name}::{node.name}', line=node.lineno, mode=mode,
                                 invocation='async' if isinstance(node,ast.AsyncFunctionDef) else 'sync',
                                 operation=route, args=args, kwargs=kwargs, negative=node.name.startswith('test_path_params_')))
    assert len(rows) == 96 and len({r['upstream'] for r in rows}) == 96, len(rows)
    return rows

def args_json(v):
    return blood_str(compact(v))

def query_pairs(value, name=''):
    if isinstance(value, dict):
        return [(k,v) for key,item in value.items() for k,v in query_pairs(item, f'{name}[{key}]' if name else key)]
    if value is None:
        return []
    assert type(value) in (str,int,bool)
    return [(name, str(value).lower() if type(value) is bool else str(value))]

def target_url(path, params):
    pairs = query_pairs(params)
    return 'https://example.test/v1' + path + ('?' + urlencode(pairs,quote_via=quote) if pairs else '')

def output(route, key):
    chat = dict(id='fixture-chat',object='chat.completion',created=1,model='fixture',choices=[dict(index=0,message=dict(role='assistant',content='ok'),finish_reason='stop')])
    model = dict(id=key or 'fixture-model',object='model',created=1,owned_by='fixture')
    if route == 'chat.completions.delete':
        return dict(id=key,object='chat.completion.deleted',deleted=True)
    if route == 'chat.completions.list':
        return dict(data=[chat],object='list',has_more=False)
    if route == 'chat.completions.messages.list':
        return dict(data=[dict(id='fixture-message',role='assistant',content='ok')],object='list',has_more=False)
    if route.startswith('chat.completions'):
        return chat
    if route == 'models.delete':
        return dict(id=key,object='model',deleted=True)
    if route == 'models.list':
        return dict(data=[model],object='list')
    if route == 'models.retrieve':
        return model
    if route == 'moderations.create':
        categories = ['harassment','harassment/threatening','hate','hate/threatening','illicit','illicit/violent','self-harm','self-harm/instructions','self-harm/intent','sexual','sexual/minors','violence','violence/graphic']
        return dict(id='fixture-mod',model='fixture',results=[dict(flagged=False,categories={c:False for c in categories},category_scores={c:0 for c in categories},category_applied_input_types={c:['text'] for c in categories})])
    raise ValueError(route)

def expression(r):
    route, args, kw = r['operation'],r['args'],dict(r['kwargs'])
    key = None
    method = 'Get'
    query = {}
    body = None
    path = '/'
    if route in {'chat.completions.retrieve','chat.completions.update','chat.completions.delete','chat.completions.messages.list','models.retrieve','models.delete'}:
        key = kw.pop('completion_id',kw.pop('model',None))
        if args: assert len(args)==1 and key is None; key=args[0]
        assert isinstance(key,str)
    if route == 'chat.completions.create':
        name,params='PrepareTypedChatCompletion','CommonTypedCompletionCreateParamsNonStreaming'
        method,path,body='Post','/chat/completions',kw
    elif route == 'chat.completions.create.Streaming':
        name,params='PrepareTypedChatStream','CommonTypedCompletionCreateParamsStreaming'
        method,path,body='Post','/chat/completions',kw
    elif route == 'chat.completions.retrieve':
        name,params='PrepareRetrieveTypedChatCompletion',None
        path='/chat/completions/'+quote(key,safe='')
    elif route == 'chat.completions.delete':
        name,params='PrepareDeleteTypedChatCompletion',None
        method,path='Delete','/chat/completions/'+quote(key,safe='')
    elif route == 'chat.completions.update':
        name,params='PrepareUpdateTypedChatCompletion','CommonTypedCompletionUpdateParams'
        method,path,body='Post','/chat/completions/'+quote(key,safe=''),kw
    elif route == 'chat.completions.list':
        name,params='PrepareListTypedChatCompletions','CommonTypedCompletionListParams'
        path,query='/chat/completions',{k:kw[k] for k in ('after','limit','metadata','model','order') if k in kw}
    elif route == 'chat.completions.messages.list':
        name,params='PrepareListTypedChatCompletionMessages','CommonTypedMessageListParams'
        path,query='/chat/completions/'+quote(key,safe='')+'/messages',{k:kw[k] for k in ('after','limit','order') if k in kw}
    elif route == 'embeddings.create':
        name,params='PrepareTypedEmbedding','CommonTypedEmbeddingCreateParams'
        method,path,body='Post','/embeddings',{**kw,'encoding_format':kw.get('encoding_format','base64')}
    elif route == 'moderations.create':
        name,params='PrepareTypedModeration','CommonTypedModerationCreateParams'
        method,path,body='Post','/moderations',kw
    elif route == 'models.list':
        name,params='PrepareListTypedModels',None
        path='/models'
    elif route == 'models.retrieve':
        name,params='PrepareRetrieveTypedModel',None
        path='/models/'+quote(key,safe='')
    elif route == 'models.delete':
        name,params='PrepareDeleteModel',None
        method,path='Delete','/models/'+quote(key,safe='')
    else: raise ValueError(route)
    pieces=[] if key is None else [blood_str(key)]
    if params:pieces.append(f'std.json.decode<{params}>({args_json(kw)})?')
    fallible=route in {'chat.completions.retrieve','chat.completions.update','chat.completions.delete','chat.completions.list','chat.completions.messages.list','models.retrieve','models.delete'}
    call=f'{name}({",".join(pieces)})'
    if r['negative']:
        assert key==''
        setup=None
        if params:
            setup=f'let negativeParams=std.json.decode<{params}>({args_json(kw)})?'
            call=f'{name}({blood_str(key)},negativeParams)'
        return dict(expression=call, negative=True, fixtureLabel=name, negativeSetup=setup)
    if fallible: call+='?'
    if route == 'chat.completions.create.Streaming':
        statement=f'CommonPinnedStreamCase({call},{blood_str(target_url(path,query))},{args_json(body)})?'
    elif route == 'embeddings.create':
        fixture=dict(data=[dict(embedding=[.125,-2.5,3.75] if kw.get('encoding_format')=='float' else 'AAAAPgAAIMAAAHBA',index=0,object='embedding')],model='fixture',object='list',usage=dict(prompt_tokens=1,total_tokens=1))
        statement=f'CommonPinnedEmbeddingCase({call},{blood_str(target_url(path,query))},{args_json(body)},{args_json(fixture)})?'
    else:
        request_body='.None' if body is None else f'.Some({args_json(body)})'
        statement=f'CommonPinnedJsonCase({call},.{method},{blood_str(target_url(path,query))},{request_body},{args_json(output(route,key))})?'
    return dict(expression=statement,negative=False,fixtureLabel=name)

def generate(rows):
    groups=defaultdict(dict)
    for r in rows:
        case=expression(r)
        label=case['fixtureLabel']
        r['bloodTest']='PinnedCommonGenerated'+label.removeprefix('Prepare')
        sample=(r['negative'], case['expression'])
        groups[label][sample]=case
    lines=['namespace openai','','// Offline fixture calls generated from the exact pinned upstream AST.','']
    for label,cases in sorted(groups.items()):
        name='PinnedCommonGenerated'+label.removeprefix('Prepare')
        lines += [f'test "{name}" {{', '    provide {std.tasks.Tasks=std.tasks.PoolTasks,std.sys.Clock.Live} {']
        for (negative,expr),_ in sorted(cases.items()):
            if negative:
                if cases[(negative,expr)].get('negativeSetup'):
                    lines.append('        '+cases[(negative,expr)]['negativeSetup'])
                lines += [f'        assert (try {expr}) is .Err(SdkError.InvalidRequest)',
                          f'        assert std.tasks.for_n_bounded<bool>(1,1,|_i:u64| {{(try {expr}) is .Err(SdkError.InvalidRequest)}})==[true]']
            else:
                lines.append('        '+expr)
        lines += ['    }','}', '']
    return '\n'.join(lines), {'reference':PIN,'archiveSha256':ARCHIVE_SHA,'definitions':len(rows),'fixtureTests':len(groups),'uniqueInputCases':sum(map(len,groups.values())),'rows':rows}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--upstream-archive',type=Path,required=True)
    p.add_argument('--repo',type=Path,default=Path('.'))
    p.add_argument('--check',action='store_true')
    ns=p.parse_args()
    assert hashlib.sha256(ns.upstream_archive.read_bytes()).hexdigest()==ARCHIVE_SHA
    with tarfile.open(ns.upstream_archive,'r:gz') as tar:
        rows=extract_rows(tar)
        source,audit=generate(rows)
    files={'tests/CommonGeneratedPinnedTests.blood':source,'docs/CommonGeneratedFixtureInventory.json':json.dumps(audit,ensure_ascii=True,indent=2,sort_keys=True)+'\n'}
    for name,value in files.items():
        out=ns.repo/name
        if ns.check:
            assert out.read_bytes()==value.encode(),name
        else:
            out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(value.encode())
    print({k:audit[k] for k in ['definitions','fixtureTests','uniqueInputCases']})

if __name__=='__main__':
    main()
