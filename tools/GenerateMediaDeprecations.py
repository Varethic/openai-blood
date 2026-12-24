# Generate explicit, non-logging media deprecation data from exact pinned resource decorators.
from pathlib import Path
import argparse,ast,hashlib,json
PIN='3e432ed070623e8b2ea7e131d06b297ca0d36b73'
RESOURCES={
 'files.py':('files','4e4de9907870c1b6f3c5430342fb49e41d48b9e62eaa062a588fe08e4f6ff5ad'),
 'images.py':('images','6f10af3bc9c1c3d3ab9445bdefaa43552365d7ddf8732d08cadfee0f0de08fd3'),
 'videos.py':('videos','1703210555717144469ae1e5578625f4385ec8b2fa1140a7c7c1a7f521027d4c'),
 'audio/translations.py':('audio.translations','08f92fc9516f7a4106e3e76af3239a47628978a19498729757feca85ee4dea8c'),
}
def ReadNotices(upstream):
    notices={};modes={}
    for filename,(prefix,digest) in RESOURCES.items():
        raw=(upstream/'src/openai/resources'/filename).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('Pinned resource differs: '+filename)
        for cls in ast.parse(raw).body:
            if not isinstance(cls,ast.ClassDef):continue
            for fn in cls.body:
                if not isinstance(fn,(ast.FunctionDef,ast.AsyncFunctionDef)):continue
                for d in fn.decorator_list:
                    if not isinstance(d,ast.Call) or not ast.unparse(d.func).endswith('.deprecated'):continue
                    name='client.'+prefix+'.'+fn.name;value=ast.literal_eval(d.args[0])
                    if not isinstance(value,str) or (name in notices and notices[name]!=value):raise ValueError('Ambiguous deprecation '+name)
                    notices[name]=value;modes.setdefault(name,set()).add('async' if cls.name.startswith('Async') else 'sync')
    if len(notices)!=15 or any(v!={'sync','async'} for v in modes.values()):raise ValueError('Incomplete pinned decorator inventory')
    return dict(sorted(notices.items()))
def Variant(name):
    prefix,*_,op=name.split('.')
    assert prefix=='client'
    group=name.split('.')[1:-1]
    aliases={('files',):'File',('images',):'Image',('videos',):'Video',('audio','translations'):'AudioTranslation'}
    lead=aliases[tuple(group)]
    return lead+''.join(x.capitalize() for x in op.split('_'))
def Render(notices):
    lines=['namespace openai','','// Exact pinned upstream resource decorators, deliberately no automatic logging.','@derive(Copy,std.Eq)','pub enum MediaDeprecatedOperation {']
    lines += ['    '+Variant(name)+',' for name in notices]
    lines += ['}','','@derive(std.Json,std.Eq)','pub struct MediaDeprecationNotice {','    pub operation:str','    pub message:str','}','','pub fn MediaRouteDeprecation(name:str)->Option<MediaDeprecationNotice> {','    let notice:Option<str>=match name {']
    lines += ['        '+json.dumps(name)+'=>.Some('+json.dumps(message)+'),' for name,message in notices.items()]
    lines += ['        _=>.None,','    }','    if notice is .Some(message){return .Some(MediaDeprecationNotice {operation:name.clone(),message:message.clone()})}','    .None','}','','pub fn MediaDeprecatedOperation.Notice(operation:MediaDeprecatedOperation)->MediaDeprecationNotice {','    match operation {']
    lines += ['        .'+Variant(name)+'=>MediaDeprecationNotice {operation:'+json.dumps(name)+',message:'+json.dumps(message)+'},' for name,message in notices.items()]
    lines += ['    }','}','','pub fn MediaPlan.DeprecationNotice(plan:MediaPlan)->Option<MediaDeprecationNotice> {','    if plan.deprecatedOperation is .Some(operation){return .Some(operation.Notice())}','    .None','}','','pub fn PinnedMediaCall.DeprecationNotice(call:PinnedMediaCall)->Option<MediaDeprecationNotice> {call.plan.DeprecationNotice()}','']
    return '\n'.join(lines)
def Main():
    p=argparse.ArgumentParser();p.add_argument('--upstream',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args()
    data=Render(ReadNotices(a.upstream))
    if a.check:
        if a.output.read_text()!=data:raise SystemExit('Regeneration mismatch')
    else:a.output.write_text(data)
    print('15 exact sync/async pinned media deprecation messages')
if __name__=='__main__':Main()
