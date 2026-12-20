#!/usr/bin/env python3
"""Run protocol cache-break-ab end to end: per repetition one round 1 (about 40k tokens) in a fresh Claude Code session,
then three forks of it as round 2: A and A2 unchanged, B with one change. Calls cache_break_report.py. Stdlib only.
usage: CLAUDE_BIN=claude python3 -I cache_break_run.py --supports ID --scenario NAME --date YYYY-MM-DD --work NEWDIR
         --out FILE [--n 3] [--model claude-haiku-5-5]
Every call is locked in with jail() of registry_ab_run.py; only the session store is kept between the calls of one
repetition. Login and pre-checks as there (exit 2). Env CACHEBREAK_TIMEOUT = seconds per call (default 300).
Any error, timeout or signal: processes killed, temp folders deleted, no report (exit 1, SIGINT 130, SIGTERM 143)."""
import sys, os, re, json, time, uuid, shutil, signal, argparse, tempfile, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from registry_ab_run import HOME, Fail, SIGNALS, interrupted, jail, jail_env, kill_group, log, login, need_jail_tools

T1, T2 = 'Current time: 10:01:07', 'Current time: 10:02:38'
BASE = {'model': None, 'effort': 'low', 'tools': 'Read,Glob,Grep', 'mcp': False, 'search': 'true', 'snapshot': 'on',
        'system': T1, 'tail': T2}  # tail = last line of the round-2 message
INVALID, ORDER, STABLE = 'claude-code-cache-invalidators', 'cache-prefix-order', 'restrict-tools-keep-list-stable'
# entry, settings of all calls, settings only B has in round 2, label of B
SCENARIOS = {
    'model': (INVALID, {}, {'model': 'claude-sonnet-5-5'}, 'other model (Sonnet 5.5) in round 2'),
    'effort': (INVALID, {}, {'effort': 'high'}, 'effort high instead of low in round 2'),
    'builtin-tool': (INVALID, {}, {'tools': 'Read,Glob,Grep,Write'}, 'one more built-in tool in round 2'),
    'mcp-search-on': (INVALID, {}, {'mcp': True}, 'one more MCP server in round 2, tool search on'),
    'mcp-search-off': (INVALID, {'search': 'false'}, {'mcp': True}, 'one more MCP server in round 2, tool search off'),
    'early-text': (ORDER, {'snapshot': 'off'}, {'system': T2, 'tail': T1},
                   'changed line in the system prompt (early) instead of the last message (late), snapshot off'),
    'early-text-snapshot': (ORDER, {}, {'system': T2, 'tail': T1},
                            'changed line in the system prompt (early) instead of the last message (late), snapshot on'),
    'remove-tool-search-off': (STABLE, {'search': 'false', 'mcp': True}, {'mcp': False},
                               'tool taken out of the list in round 2, tool search off'),
    'remove-tool-search-on': (STABLE, {'mcp': True}, {'mcp': False}, 'tool taken out of the list in round 2, tool search on'),
}
MCP = '''import sys, json
for line in sys.stdin:
    m = json.loads(line)
    if 'id' not in m: continue
    r = {}
    if m['method'] == 'initialize':
        r = {'protocolVersion': m['params']['protocolVersion'], 'capabilities': {'tools': {}},
             'serverInfo': {'name': 'depot', 'version': '1'}}
    if m['method'] == 'tools/list':
        r = {'tools': [{'name': 'stock', 'description': 'Count of one part in the depot.',
                        'inputSchema': {'type': 'object', 'properties': {'part': {'type': 'integer'}}}}]}
    print(json.dumps({'jsonrpc': '2.0', 'id': m['id'], 'result': r}), flush=True)
'''


def document(tag):
    """Round-1 message. The tag at its start keeps repetitions from reading each other's cache. Long enough that the text
    of one added tool (about 300 tokens) stays below the 1 % tolerance of the control."""
    return f'Reference {tag}\n' + '\n'.join(
        f'Item {i}: part {i * 7919 % 10007} is stored on shelf {i * 31 % 97}, checked by team {i % 13}.'
        for i in range(1200)) + '\nReply with OK only, use no tools.'


def settings(scenario, arm, model):
    """Settings of one round-2 call; round 1 uses those of arm a."""
    _, shared, change, _ = SCENARIOS[scenario]
    return {**BASE, 'model': model, **shared, **(change if arm == 'b' else {})}


def arguments(s, copy):
    """(command line arguments, environment) for these settings."""
    args = ['--model', s['model'], '--effort', s['effort'], '--tools', s['tools'], '--system-prompt-snapshot', s['snapshot'],
            '--append-system-prompt', s['system'], '--output-format', 'stream-json', '--verbose', '--setting-sources',
            'project', '--strict-mcp-config', '--settings', '{"disableClaudeAiConnectors":true}']
    if s['mcp']:
        args += ['--mcp-config', json.dumps({'mcpServers': {'depot': {
            'command': '/usr/bin/python3', 'args': ['-I', f'{copy}/depot.py']}}})]
    return args, {'ENABLE_TOOL_SEARCH': s['search']}


def call(name, command, copy, env, timeout):
    """One headless call; returns the events the report needs."""
    process = subprocess.Popen(command, cwd=copy, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, err = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        raise Fail(f'timeout after {timeout}s in call {name} (login, update or network problem?)')
    finally:
        kill_group(process)
    if process.returncode:
        raise Fail(f'claude exited {process.returncode} in call {name}: {" ".join((err or out).split())[-200:]}')
    events = []
    for line in out.splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            raise Fail(f'unreadable output in call {name}: {line[:100]}')
    init = next((e for e in events if e.get('subtype') == 'init'), None)
    result = next((e for e in events if e.get('type') == 'result'), None)
    if not init or not result:
        raise Fail(f'no init or result event in call {name}')
    return {'version': init.get('claude_code_version'), 'tools': init.get('tools'), 'mcp': init.get('mcp_servers'),
            'models': sorted({e['message']['model'] for e in events if e.get('type') == 'assistant'}),
            'turns': result.get('num_turns'), 'error': result.get('is_error'), 'usage': result.get('usage'),
            'cost': result.get('total_cost_usd')}


def repetition(i, o, binary, timeout):
    """Round 1 and its three forks; returns their records. Nothing started here survives the call."""
    copy, home = tempfile.mkdtemp(prefix='cachebreak-'), tempfile.mkdtemp(prefix='cachebreak-home-')
    try:
        with open(f'{copy}/depot.py', 'w', encoding='utf-8') as f:
            f.write(MCP)
        prefix = jail(binary, copy)
        at = prefix.index(HOME)
        prefix[at - 1:at + 1] = ['--bind', home, HOME]  # round 2 must find the session of round 1
        session, records = str(uuid.uuid4()), []
        order = ['a', 'b', 'a2'] if i % 2 else ['b', 'a', 'a2']  # a fork can read what an earlier one wrote
        for step in ['round1', *order]:
            s = settings(o.scenario, step, o.model)
            args, extra = arguments(s, copy)
            if step == 'round1':
                args += ['--session-id', session]
                prompt = document(uuid.uuid4().hex)
            else:
                args += ['--resume', session, '--fork-session']
                prompt = f'On which shelf is item 5? Answer with the number only, use no tools.\n{s["tail"]}'
            env = {**jail_env(timeout), **extra}
            records.append({'i': i, 'step': step, 'settings': s,
                            **call(f'{step}-{i}', [*prefix, '-p', prompt, *args], copy, env, timeout)})
        return records
    finally:
        for folder in (copy, home):
            shutil.rmtree(folder, ignore_errors=True)


def precheck(o):
    """Everything that can be checked before the first model call; returns (binary, timeout)."""
    if o.scenario not in SCENARIOS:
        raise Fail(f"no such scenario: '{o.scenario}' ({', '.join(SCENARIOS)})", 2)
    if SCENARIOS[o.scenario][0] != o.supports:
        raise Fail(f"scenario '{o.scenario}' belongs to entry '{SCENARIOS[o.scenario][0]}', not '{o.supports}'", 2)
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', o.date):
        raise Fail('--date must be YYYY-MM-DD', 2)
    if o.n < 3:
        raise Fail(f'n={o.n} < 3 (need n >= 3 runs per arm)', 2)
    if o.scenario == 'model' and o.model == SCENARIOS['model'][2]['model']:
        raise Fail('scenario model needs another --model than the one B switches to', 2)
    if os.path.exists(o.work) and (not os.path.isdir(o.work) or os.listdir(o.work)):
        raise Fail(f'work dir not empty: {o.work}', 2)
    binary = os.environ.get('CLAUDE_BIN') or shutil.which('claude')
    if not binary or not os.access(binary, os.X_OK):
        raise Fail('CLAUDE_BIN not set or not executable (and no `claude` in PATH)', 2)
    need_jail_tools()
    try:
        timeout = int(os.environ.get('CACHEBREAK_TIMEOUT') or 300)
    except ValueError:
        raise Fail('CACHEBREAK_TIMEOUT must be a whole number of seconds', 2)
    login(timeout)
    return os.path.abspath(binary), timeout


def experiment(o):
    binary, timeout = precheck(o)
    os.makedirs(o.work, exist_ok=True)
    raw = f'{o.work}/runs.jsonl'
    for i in range(1, o.n + 1):
        records = repetition(i, o, binary, timeout)
        with open(raw, 'a', encoding='utf-8') as f:
            f.writelines(json.dumps(r) + '\n' for r in records)
        log(f'repetition {i} of {o.n} done')
    code = subprocess.run([sys.executable, '-I', f'{HERE}/cache_break_report.py', '--runs', raw, '--scenario', o.scenario,
                           '--date', o.date, '--out', o.out]).returncode
    return 128 - code if code < 0 else code


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ('supports', 'scenario', 'date', 'work', 'out'):
        p.add_argument('--' + key, required=True)
    p.add_argument('--n', type=int, default=3)
    p.add_argument('--model', default='claude-haiku-5-5')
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
