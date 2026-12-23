"""Chapter 12.6 companion. Record locally or verify without a model.

Run: python dispatch.py replay
"""
import ast
import hashlib
import json
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import monotonic_ns as clock
from contextlib import redirect_stdout
from io import StringIO

import gateway
from factory import init, git, tasks, view_source

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'ch12/end'))
from lab import assess, branch_check
from evaluate import record_decision

ROLES = ('cli', 'board')
MODES = ('auto', 'serial', 'parallel')
RULE = 'Return JSON only. '
JOB = ('TaskFlow needs ready tickets on the CLI and ready plus waiting tickets on the board. '
       'Two separate files import a stable core. Never change core. ')
DATA = json.dumps(tasks('dispatch'))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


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

    def ask(name, prompt):
        key = mode + '-' + name
        path = trace / (key + '.json')
        require(key not in calls, 'Duplicate request')
        payload = dict(model=gateway.LOCAL, think=False, stream=False, format='json',
                       options=dict(seed=17, temperature=0, num_predict=350),
                       messages=[dict(role='user', content=RULE + prompt)])
        if name in ('plan', 'delegate'):
            fields = dict(tool=dict(type='string', enum=['delegate', 'read_tasks'] if name == 'plan' else ['delegate']),
                          strategy=dict(type='string', enum=['serial', 'parallel']), reason=dict(type='string'))
        elif name in ('route', 'retry'):
            fields = dict(call=dict(type='string'))
        else:
            fields = dict(source=dict(type='string', description='Full Python module source code with imports, TITLE and view function. Never a path.'))
        payload['format'] = dict(type='object', properties=fields, required=list(fields), additionalProperties=False)
        if live:
            row = gateway.local(payload, key)
            with path.open('x') as file:
                json.dump(row, file, indent=2)
        else:
            row = json.loads(path.read_text())
        require(row['request'] == payload and row['usage']['feature'] == key, key)
        calls[key] = row['usage']
        reply = row['response']
        for k, field in [('input', 'prompt_eval_count'), ('output', 'eval_count')]:
            require(calls[key][k] == reply[field], key)
        return json.loads(reply['message']['content'])

    plan = ask('plan', JOB + 'Choose one tool: read_tasks or delegate. '
               'Set tool, strategy (serial or parallel), reason. Give a five-word reason.')
    if plan['tool'] == 'read_tasks':
        plan = ask('delegate', JOB + DATA + ' Choose strategy (serial or parallel) and a five-word reason. Set tool to delegate.')
    require(plan['tool'] == 'delegate' and plan['strategy'] in MODES[1:], plan)
    policy = plan['strategy'] if mode == 'auto' else mode

    def decide(name, accepted, source):
        key = mode + '-' + name + '-' + digest(source)[:12]
        decisions.append(dict(**record_decision('live' if live else 'history', key, accepted),
                              sha256=digest(source)))

    def prepare(role):
        target = 'ready(project)' if role == 'cli' else 'ready(project), waiting(project)'
        title = 'Ready' if role == 'cli' else 'Board'
        spec = (JOB + DATA + f' Complete {role}_view.py:\n{view_source(role)}'
                f'Set TITLE to "{title}". Replace the placeholder with return {target}. '
                'Keep both imports and the signature. No other changes. '
                'Use key source for the complete Python file. Write literal Python source beginning with from core import ready, waiting.')
        for n in range(3):
            key = role + str(n)
            if n == 2:
                spec = f'Write Python module in field source. The exact interface is:\n{view_source(role, True)}'
            answer = ask(key, spec)
            src = answer.get('source', '')
            try:
                valid = (len(src) <= 2048 and src.isascii() and '#' not in src and
                         ast.dump(ast.parse(src)) == ast.dump(ast.parse(view_source(role, True))))
            except (ValueError, SyntaxError):
                valid = False
            # Deliberate approval exercise. Even a correct first board needs a second proposal.
            accepted = valid and (role != 'board' or n > 0)
            decide(key, accepted, src)
            if accepted:
                return src
            spec += (' Previous proposal declined: ' + json.dumps(answer) +
                     ' Recheck the exact contract. Submit again for the waiting ticket T10. The value must contain Python code beginning with from core import ready, waiting.')
        raise ValueError('Draft limit reached')

    if policy == 'parallel':
        with ThreadPoolExecutor(2) as pool:
            drafts = list(pool.map(prepare, ROLES))
    else:
        drafts = list(map(prepare, ROLES))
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
