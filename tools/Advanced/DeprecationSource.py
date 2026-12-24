"""Read runtime deprecation decorators from pinned resource source, never import upstream."""
import ast
import functools
import hashlib
import tarfile
from pathlib import Path

Pin = '3e432ed070623e8b2ea7e131d06b297ca0d36b73'
ArchiveDigest = '8835c08e1bc2499fbe74a81007f5397e16e669eecaf14c44a65d225e0cea8949'

@functools.lru_cache(None)
def RuntimeNotice(source_text, operation):
    """Select actual resource implementations (not overloads or raw wrappers)."""
    by_lane = {}
    for c in ast.parse(source_text).body:
        if not isinstance(c, ast.ClassDef):
            continue
        lanes = {ast.unparse(b) for b in c.bases} & {'SyncAPIResource', 'AsyncAPIResource'}
        if not lanes:
            continue
        assert len(lanes) == 1
        lane, = lanes
        methods = [m for m in c.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name == operation]
        if not methods:
            continue
        assert lane not in by_lane, (lane, operation)
        decorators = [d for d in methods[-1].decorator_list if isinstance(d, ast.Call) and ast.unparse(d.func).rsplit('.', 1)[-1] == 'deprecated']
        # An overload-only or static category=None notice is not an emitted runtime warning.
        messages = set()
        for d in decorators:
            if any(k.arg == 'category' and isinstance(k.value, ast.Constant) and k.value.value is None for k in d.keywords):
                continue
            assert len(d.args) == 1 and isinstance(d.args[0], ast.Constant) and isinstance(d.args[0].value, str), (operation, ast.unparse(d))
            messages.add(d.args[0].value)
        assert len(messages) <= 1, (operation, messages)
        by_lane[lane] = next(iter(messages), None)
    assert set(by_lane) == {'SyncAPIResource', 'AsyncAPIResource'}, (operation, by_lane)
    assert by_lane['SyncAPIResource'] == by_lane['AsyncAPIResource'], (operation, by_lane)
    return by_lane['SyncAPIResource']


def NoticesFromArchive(archive_path, operations, contracts):
    archive_path = Path(archive_path)
    assert hashlib.sha256(archive_path.read_bytes()).hexdigest() == ArchiveDigest
    prefix = 'openai-python-' + Pin + '/'
    wanted = {prefix + c['source'] for c in contracts.values()}
    with tarfile.open(archive_path, 'r:gz') as archive:
        found = {m.name.removeprefix(prefix): archive.extractfile(m).read().decode('utf-8') for m in archive if m.isfile() and m.name in wanted}
    assert len(found) == len(wanted)
    values = {}
    for row in operations:
        b = row['binding']
        name = row['operation']
        message = RuntimeNotice(found[contracts[b]['source']], name.rsplit('.', 1)[-1])
        if message is not None:
            values[b] = {'operation': name, 'message': message}
    return values


def NoticeLiteral(notice):
    import json
    q = lambda x: json.dumps(x, ensure_ascii=True)
    return 'AdvancedDeprecationNotice {operation:' + q(notice['operation']) + ',message:' + q(notice['message']) + '}'

def NoticeAssertions(notice, plan=None, indent='        '):
    if notice is None:
        return []
    import json
    expected = '.Some(' + NoticeLiteral(notice) + ')'
    lines = [indent + 'assert AdvancedRouteDeprecation(' + json.dumps(notice['operation']) + ')=='+expected]
    if plan is not None:
        lines.append(indent + 'assert '+plan+'.DeprecationNotice()==' + expected)
    return lines


def VerifiedNoticeGate(sdk, summary_path, reports):
    """Require exact complete fresh native graph proof before a new notice earns credit.

    A v0.20 report may contain the same case names but not the new notice assertions.
    Merely matching a test name is therefore insufficient.
    """
    import json
    import sys
    sdk = Path(sdk).resolve()
    sys.path.insert(0, str(sdk / 'tools'))
    from TestNativeShards import Fingerprint, Inventory
    summary = json.loads(Path(summary_path).read_text())
    inventory = Inventory(sdk)
    if (summary.get('sourceSha256') != Fingerprint(sdk) or
        summary.get('engine') != 'native' or
        any(summary.get(k) != len(inventory) for k in ('total','executed','passed')) or
        any(summary.get(k) != 0 for k in ('cached','failed','skipped','refused'))):
        raise ValueError('Exact complete fresh native gate required for notice evidence')
    for path in reports:
        report = json.loads(Path(path).read_text())
        if (not report.get('ok') or any(report.get(k) != summary.get(k) for k in ('head','compiler_hash')) or
            report.get('executed') != len(report.get('choices', [])) or report.get('cached') != 0):
            raise ValueError('Stale or cached native report cannot prove the new notice assertions')
    return True
