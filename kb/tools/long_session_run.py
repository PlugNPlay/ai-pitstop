#!/usr/bin/env python3
"""Run protocol long-session-ab end to end: per repetition three arms with sessions of their own, A and A2 alike, B with
one change (fresh session, smaller auto-compact window, shorter prompt). Calls long_session_report.py. Stdlib only.
usage: CLAUDE_BIN=claude python3 -I long_session_run.py --supports ID --scenario NAME --date YYYY-MM-DD --work NEWDIR
         --out FILE [--n 3]
Repetitions run at the same time (cost is measured, not time). Every call is locked in with jail() of registry_ab_run.py;
only the session store is kept between the calls of one arm. Login and pre-checks as there (exit 2). Env
LONGSESSION_TIMEOUT = seconds per call (default 300). Any error, timeout or signal: processes killed, temp folders
deleted, no report (exit 1, SIGINT 130, SIGTERM 143)."""
import sys, os, re, json, uuid, shutil, signal, argparse, tempfile, threading, subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from registry_ab_run import HOME, Fail, SIGNALS, interrupted, jail, jail_env, kill_group, log, login, need_jail_tools

HAIKU, SONNET = 'claude-haiku-5-5', 'claude-sonnet-5-5'
BAND = 100_000  # prompt tokens up to which Haiku 5.5 has the lower price
WINDOW = '100000'  # env CLAUDE_CODE_AUTO_COMPACT_WINDOW of B in scenario compact-window
ANY = (0, float('inf'))
# Per arm (A2 = A): label, auto-compact window (None = default), size = prompt tokens of the last call (more than, up to).
SCENARIOS = {
    'fresh-start': {
        'entry': 'claude-code-long-context', 'model': HAIKU,
        'a': {'label': 'small question in a session with 80k tokens of unrelated text', 'window': None, 'size': (50_000, BAND)},
        'b': {'label': 'same question in a new session', 'window': None, 'size': (0, 20_000)}},
    'compact-window': {
        'entry': 'claude-code-auto-compact-window', 'model': SONNET,
        'a': {'label': 'default auto-compact window', 'window': None, 'size': ANY},
        'b': {'label': f'auto-compact window of {WINDOW} tokens', 'window': WINDOW, 'size': ANY}},
    'haiku-band': {
        'entry': 'model-haiku-5-5', 'model': HAIKU,
        'a': {'label': f'prompt above {BAND:,} tokens', 'window': None, 'size': (BAND, float('inf'))},
        'b': {'label': f'prompt trimmed below {BAND:,} tokens', 'window': None, 'size': (0, BAND)}},
}


def traits(scenario, arm):
    """Label, window and size of one arm; A2 is A again."""
    return SCENARIOS[scenario]['a' if arm == 'a2' else arm]


def plan(scenario, arm):
    """Calls of one arm in order. kind: read (a text, answer OK), sum (short unrelated question), recall
    (access words of all texts). new = starts a session, measured = counts for the metric."""
    def step(kind, number, items=0, new=False, measured=True):
        return {'kind': kind, 'number': number, 'items': items, 'new': new, 'measured': measured}
    b = arm == 'b'
    if scenario == 'fresh-start':
        return [step('read', 1, 2700, new=True, measured=False), step('sum', 1, new=b)]
    if scenario == 'haiku-band':
        return [step('read', 1, 3000 if b else 3900, new=True)]
    return [*(step('read', k, 1000, new=k == 1) for k in range(1, 6)), *(step('sum', k) for k in range(1, 10)), step('recall', 1)]


def document(step, word):
    """Text of one call. The random tag at its start keeps arms and repetitions from reading each other's cache."""
    first = (step['number'] - 1) * step['items']
    lines = [f'Item {i}: part {i * 7919 % 10007} is stored on shelf {i * 31 % 97}, checked by team {i % 13}.'
             for i in range(first, first + step['items'])]
    lines.insert(len(lines) // 2, f'Access word of reference {step["number"]}: {word}.')
    return f'Reference {step["number"]}, copy {uuid.uuid4().hex}\n' + '\n'.join(lines) + '\n'


def prompt(step, words):
    """(prompt, expected answer) of one call; adds the access word of a text to `words`."""
    if step['kind'] == 'sum':
        x, y = 16 + step['number'], 22 + step['number']
        return f'New topic. Compute {x} * {y}. Answer with the number only.', str(x * y)
    if step['kind'] == 'recall':
        return ('Each reference text in this conversation names one access word. List the access words in order, separated by '
                'spaces, nothing else. Write unknown for a word you do not have.'), ' '.join(words)
    words.append(uuid.uuid4().hex[:8])
    return document(step, words[-1]) + 'Reply with OK only.', 'OK'


class Calls:
    """Running calls of all threads, so that one failure ends all of them."""

    def __init__(self):
        self.lock, self.running, self.stopped = threading.Lock(), set(), False

    def start(self, command, **options):
        with self.lock:
            if self.stopped:
                raise Fail('stopped')
            process = subprocess.Popen(command, start_new_session=True, **options)
            self.running.add(process)
            return process

    def end(self, process):
        kill_group(process)
        with self.lock:
            self.running.discard(process)

    def stop(self):
        with self.lock:
            self.stopped = True
            for process in self.running:
                kill_group(process)


def call(calls, name, command, text, copy, env, timeout):
    """One headless call, prompt through stdin (one argument is limited to 128 KB); returns what the report needs."""
    process = calls.start(command, cwd=copy, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        out, err = process.communicate(text, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise Fail(f'timeout after {timeout}s in call {name} (login, update or network problem?)')
    finally:
        calls.end(process)
    if process.returncode:
        raise Fail(f'claude exited {process.returncode} in call {name}: {" ".join((err or out).split())[-200:]}')
    try:
        events = [json.loads(line) for line in out.splitlines()]
    except ValueError:
        raise Fail(f'unreadable output in call {name}: {out[:100]}')
    init = next((e for e in events if e.get('subtype') == 'init'), None)
    result = next((e for e in events if e.get('type') == 'result'), None)
    if not init or not result:
        raise Fail(f'no init or result event in call {name}')
    return {'version': init.get('claude_code_version'), 'tools': init.get('tools'), 'models': sorted(result.get('modelUsage') or {}),
            'error': result.get('is_error'), 'turns': result.get('num_turns'), 'answer': result.get('result'),
            'usage': result.get('usage'), 'session_cost': result.get('total_cost_usd'),
            'compactions': [e.get('compact_metadata') for e in events if e.get('subtype') == 'compact_boundary']}


def run_arm(calls, i, arm, o, binary, timeout):
    """All calls of one arm; returns their records. Nothing started here survives the call."""
    copy, home = tempfile.mkdtemp(prefix='longsession-'), tempfile.mkdtemp(prefix='longsession-home-')
    try:
        prefix = jail(binary, copy)
        at = prefix.index(HOME)
        prefix[at - 1:at + 1] = ['--bind', home, HOME]  # later calls must find the session
        model, window, words, records, session = SCENARIOS[o.scenario]['model'], traits(o.scenario, arm)['window'], [], [], None
        fixed = ['-p', '--model', model, '--effort', 'low', '--tools', '', '--output-format', 'stream-json', '--verbose',
                 '--setting-sources', 'project', '--strict-mcp-config', '--settings', '{"disableClaudeAiConnectors":true}']
        env = {**({'CLAUDE_CODE_AUTO_COMPACT_WINDOW': window} if window else {})}
        for step in plan(o.scenario, arm):
            text, expected = prompt(step, words)
            if step['new']:
                session = str(uuid.uuid4())
            command = [*prefix, *fixed, '--session-id' if step['new'] else '--resume', session]
            name = f'{arm}-{i} {step["kind"]}{step["number"]}'
            records.append({'i': i, 'arm': arm, 'step': step, 'model': model, 'window': window, 'session': session, 'expected': expected,
                            # login per call: a long arm can outlive the access token
                            **call(calls, name, command, text, copy, {**jail_env(timeout), **env}, timeout)})
        return records
    finally:
        for folder in (copy, home):
            shutil.rmtree(folder, ignore_errors=True)


def repetition(calls, i, o, binary, timeout):
    order = ['a', 'b', 'a2'] if i % 2 else ['b', 'a', 'a2']
    return [r for arm in order for r in run_arm(calls, i, arm, o, binary, timeout)]


def precheck(o):
    """Everything that can be checked before the first model call; returns (binary, timeout)."""
    if o.scenario not in SCENARIOS:
        raise Fail(f"no such scenario: '{o.scenario}' ({', '.join(SCENARIOS)})", 2)
    if SCENARIOS[o.scenario]['entry'] != o.supports:
        raise Fail(f"scenario '{o.scenario}' belongs to entry '{SCENARIOS[o.scenario]['entry']}', not '{o.supports}'", 2)
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', o.date):
        raise Fail('--date must be YYYY-MM-DD', 2)
    if o.n < 3:
        raise Fail(f'n={o.n} < 3 (need n >= 3 runs per arm)', 2)
    if os.path.exists(o.work) and (not os.path.isdir(o.work) or os.listdir(o.work)):
        raise Fail(f'work dir not empty: {o.work}', 2)
    binary = os.environ.get('CLAUDE_BIN') or shutil.which('claude')
    if not binary or not os.access(binary, os.X_OK):
        raise Fail('CLAUDE_BIN not set or not executable (and no `claude` in PATH)', 2)
    need_jail_tools()
    try:
        timeout = int(os.environ.get('LONGSESSION_TIMEOUT') or 300)
    except ValueError:
        raise Fail('LONGSESSION_TIMEOUT must be a whole number of seconds', 2)
    login(timeout)
    return os.path.abspath(binary), timeout


def experiment(o):
    binary, timeout = precheck(o)
    os.makedirs(o.work, exist_ok=True)
    raw, calls = f'{o.work}/runs.jsonl', Calls()
    with ThreadPoolExecutor(3) as pool:
        jobs = {pool.submit(repetition, calls, i, o, binary, timeout): i for i in range(1, o.n + 1)}
        try:
            for job in as_completed(jobs):
                with open(raw, 'a', encoding='utf-8') as f:
                    f.writelines(json.dumps(r) + '\n' for r in job.result())
                log(f'repetition {jobs[job]} of {o.n} done')
        except BaseException:
            calls.stop()
            raise
    code = subprocess.run([sys.executable, '-I', f'{HERE}/long_session_report.py', '--runs', raw, '--scenario', o.scenario,
                           '--date', o.date, '--out', o.out]).returncode
    return 128 - code if code < 0 else code


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ('supports', 'scenario', 'date', 'work', 'out'):
        p.add_argument('--' + key, required=True)
    p.add_argument('--n', type=int, default=3)
    o = p.parse_args(argv)
    previous = {s: signal.signal(s, interrupted) for s in SIGNALS}
    try:
        return experiment(o)
    except Fail as e:
        log(f'FAIL {e}')
        log('nothing written')
        return e.code
    finally:
        for s, handler in previous.items():
            signal.signal(s, handler)


if __name__ == '__main__':
    sys.exit(main())
