"""Chapter 12.6 companion. Record locally or verify without a model.
Book: Chapter 12, section 12.6
Run: python dispatch.py replay
"""
import json
import os
import sys
import tempfile
from pathlib import Path
from time import monotonic_ns as clock
from contextlib import redirect_stdout
from io import StringIO

from factory import init, git, view_source
from dispatch_requests import DATA, JOB, MODES, ROLES, propose, require

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'ch12/end'))
from lab import assess, branch_check
from evaluate import record_decision

def experiment(mode, folder, live):
    trace = folder / mode
    trace.mkdir(exist_ok=True)
    start = clock()
    decisions, calls, commits = [], {}, {}
    # Freeze only the synthetic base commit, not the request or measurement clock.
    dates = ('GIT_AUTHOR_DATE', 'GIT_COMMITTER_DATE')
    old = {k: os.environ.get(k) for k in dates}
    try:
        for k in dates:
            os.environ[k] = '2026-12-01T00:00:00Z'
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            main = init(tmp, 'pair', 'dispatch')
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    base = git(main, 'rev-parse', 'HEAD')

    policy, drafts, ask, decide = propose(mode, trace, live, calls, decisions, record_decision)
    for role, source in zip(ROLES, drafts):
        tree = main.parent / role
        filename = role + '_view.py'
        require((tree / filename).read_text() == view_source(role), 'Unexpected starter')
        (tree / filename).write_text(source)
        decide(role + '-test', True, source)
        require(branch_check(tree) == 'PASS content ' + role, role)
        git(tree, 'commit', '-am', 'Implement ' + role)
        commits[role] = git(tree, 'rev-parse', 'HEAD')
        git(main, 'merge', '--no-edit', role)
        git(main, 'merge-base', '--is-ancestor', role, 'HEAD')
    output = StringIO()
    with redirect_stdout(output):
        failures = assess(main)
    require(failures, 'Expected routing regression')
    app = main / 'main.py'
    bad = 'board_view.view("Web")'
    good = 'board_view.view(project)'
    require(app.read_text().count(bad) == 1, 'Wrong routing baseline')
    reply = ask('route', JOB + DATA + ' Both views pass separately. Integrated tests report ' +
                output.getvalue() + ' Inside show(command, project) the current call is ' + bad +
                '. Return only the corrected Python call expression in JSON field call. Pass the requested project.')
    replacement = reply['call'].strip()
    if replacement != good:
        decide('route', False, replacement)
        reply = ask('retry', 'Rejected: ' + replacement + '. API shows Web rows. Use the local variable project, '
                    'never a literal. In field call return the expression board_view.view(project) with no quotes around project.')
        replacement = reply['call'].strip()
    require(replacement == good, replacement)
    decide('route-write', True, replacement)
    app.write_text(app.read_text().replace(bad, replacement))
    decide('route-test', True, app.read_text())
    after = StringIO()
    with redirect_stdout(after):
        require(not assess(main), 'Final acceptance failed')
    git(main, 'commit', '-am', 'Repair board routing')
    require(not git(main, 'status', '--porcelain'), 'Dirty tree')
    elapsed = clock() - start
    result = dict(mode=mode, policy=policy, base=base, decisions=sorted(decisions, key=lambda x:x['request_id']),
                  before=output.getvalue(), after=after.getvalue(), tree=git(main, 'rev-parse', 'HEAD^{tree}'),
                  tokens=[sum(r[k] for r in calls.values()) for k in ('input','output')],
                  ids=sorted(calls), api_usd=sum(r['api_usd'] for r in calls.values()))
    path = trace / 'result.json'
    if live:
        result.update(elapsed_ns=elapsed, commits=commits, final=git(main,'rev-parse','HEAD'),
                      start_ns=start, end_ns=start+elapsed)
        path.write_text(json.dumps(result, indent=2))
    else:
        saved = json.loads(path.read_text())
        require(all(d['source'] == 'live' for d in saved['decisions']), 'Wrong origin')
        history = dict(saved, decisions=[dict(d, source='history') for d in saved['decisions']])
        require(all(history[k] == v for k,v in result.items()), 'Changed replay')
        result = saved
        require(result['end_ns'] - result['start_ns'] == result['elapsed_ns'], 'Bad duration')
    require(len(set(result['ids'])) == len(calls), 'Duplicate usage')
    for key, usage in calls.items():
        require(result['start_ns'] <= usage['start_ns'] <= usage['end_ns'] <= result['end_ns'], key)
    print(mode, policy, len(calls), result['tokens'], round(result['elapsed_ns']/1e9,3), 's', 'PASS', flush=True)
    return result


if __name__ == '__main__':
    live = sys.argv[1:] == ['record']
    require(live or sys.argv[1:] == ['replay'], 'Use record or replay')
    folder = Path(tempfile.mkdtemp(prefix='dispatch-')) if live else ROOT / 'dispatch-runs'
    print(folder, flush=True)
    results = [experiment(mode, folder, live) for mode in MODES]
    require(len({row['base'] for row in results}) == 1, 'Different commits')
