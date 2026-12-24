#!/usr/bin/env python3
"""Convert only actual successful native choices into pinned generated-case evidence.

The generated case graph and AST source keys are not tests by themselves. A missing,
failed, refused or unproven test leaves the previous behavioral status unchanged.
"""
import argparse,ast,hashlib,json
from collections import Counter
from pathlib import Path
from RenderPathBehaviorFixtures import Pin,VerifiedArchive,TestFunctions
from DeprecationSource import VerifiedNoticeGate

def Main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--cases',type=Path,required=True,action='append');p.add_argument('--native-report',type=Path,required=True,action='append');p.add_argument('--output',type=Path,required=True);p.add_argument('--sdk',type=Path);p.add_argument('--gate-summary',type=Path);a=p.parse_args()
    if bool(a.sdk)!=bool(a.gate_summary):raise ValueError('Provide both --sdk and --gate-summary for verified notice credit')
    noticeGate=VerifiedNoticeGate(a.sdk,a.gate_summary,a.native_report) if a.gate_summary else False
    source={}
    for file,tree in VerifiedArchive(a.source):
        for key,test in TestFunctions(tree,file):
            warning=any(isinstance(n,ast.Call) and ast.unparse(n.func)=='pytest.warns' for n in ast.walk(test))
            source[key]=(isinstance(test,ast.AsyncFunctionDef),warning)
    cases={}
    for path in a.cases:
        body=json.loads(path.read_text());assert body['pin']==Pin
        for case in body['cases'].values():
            name='openai.'+case['testName'];assert name not in cases;cases[name]=case
    passed=set();compiler=None
    for report in a.native_report:
        r=json.loads(report.read_text());choices=r.get('choices',[]);names={c['name'] for c in choices}
        assert r.get('ok') and r.get('passed')==len(choices)==len(names) and not any(r.get(k,0) for k in ('failed','skipped','refused'))
        assert r.get('head') and r.get('compiler_hash') and r.get('executed',0)+r.get('cached',0)==len(choices)
        if compiler is None:compiler=r['compiler_hash']
        assert compiler==r['compiler_hash'] and not (passed&names) and names<=set(cases)
        assert all(c.get('engine')=='native' and not c.get('refusal') for c in choices)
        passed.update(names)
    evidence=[]
    for name in sorted(passed):
        c=cases[name]
        for test in c['upstream']:
            key=test['key'];assert key in source;asyncTest,warning=source[key];mode=test['mode']
            isStream='alreadySse' in c
            normal=mode=='Method';direct=normal and (isStream or c.get('directCall') is not None)
            info=('Exact pinned literal path, typed request body presence/values and query projection, expected beta/Accept/idempotency as applicable; ')
            if isStream:info+='actual direct stream wrapper or configured owned stream handle, synthetic event frame and terminal closure; exact request metadata and body, explicit structured task invocation.'
            else:
                info+='actual prepared '+('normal typed send'+(' and ordinary resource function' if direct else '') if normal else 'raw status/typed parse' if mode=='Raw' else 'owned Open/typed parse/close')+', exact request header/URL/semantic body, independent strict/loose synthetic pinned response projection, structured native task invocation.'
            limits='Native SDK type/Show/owned response and structured task replace Python model class, wrapper/context and coroutine; synthetic response from pinned graph, not the provider or its Prism fixture bytes. Blood client language header is blood, not python; no aiohttp/live/native TLS claim.'
            if isStream:limits+=' Stream raw and Open variants share a linear body rather than a buffered response; explicit Accept text/event-stream; generated source only checks stream object/close, not provider event semantics.'
            elif normal and not direct:limits+=' Explicit prepared header adapter replaces free resource function when source idempotency_key is supplied.'
            if asyncTest:limits+=' Same actual operation verified in native structured task; no Python async runtime identity.'
            notice=c.get('deprecationNotice') if noticeGate else None
            if warning and notice:
                info+=' Exact source-pinned deprecation message and operation identity retrieved from both route lookup and prepared plan before dispatch in direct and task lanes.'
                limits+=' Explicit caller-controlled notice replaces Python warning context; no ambient warning class/count identity.'
            elif warning:limits+=' Python DeprecationWarning context/count not implemented; route behavior only.'
            evidence.append({'upstream':key,'status':'partial' if warning and not notice else 'verified-alternate','bloodTests':[c['testName']],'evidence':info,'limitations':limits,'sources':[c['source']]})
    assert len({r['upstream'] for r in evidence})==len(evidence)
    if a.output.exists():raise ValueError('Refusing to overwrite existing ledger')
    a.output.write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    print('Native groups',len(passed),'source tests',len(evidence),dict(Counter(r['status'] for r in evidence)))
if __name__=='__main__':Main()
