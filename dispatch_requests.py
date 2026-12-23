"""Plan and review two view proposals with metered requests.
Book: Chapter 12, section 12.6
Run: python dispatch.py replay
"""
import ast
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
import gateway
from factory import tasks, view_source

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


def propose(mode, trace, live, calls, decisions, record_decision):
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
    return policy, drafts, ask, decide
