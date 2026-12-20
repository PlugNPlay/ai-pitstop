#!/usr/bin/env python3
"""Run protocol prompt-pattern-ab end to end: per repetition three headless Claude Code runs side by side, each in a
fresh temp copy of the task pack: A, A2 (same as A, shows the noise) and B (A plus one pattern, another effort, a hook,
the same texts in other files, an MCP server or tool search off).
Scores each copy with the pack's check.py, then calls prompt_ab_report.py. Stdlib only.
usage: CLAUDE_BIN=claude python3 -I prompt_ab_run.py --supports ID --protocol prompt-pattern-ab --date YYYY-MM-DD
         --work NEWDIR --out FILE --model MODEL [--pattern NAME] [--n 3] [--max-cost USD] [--setup TEXT] [--note TEXT]
--pattern = folder in kb/protocols/fixtures/prompt-pattern-ab/patterns/ (default: the entry id).
Env PROMPTAB_TIMEOUT = seconds per run (default 1200). Each run is locked in (Linux, bwrap + pasta, see jail()): it can
write only to its temp copy, sees no home folder and no local services; the internet stays open, Claude needs it.
After the first repetition the report's checks run on it: a variable that did not reach the agent stops here (exit 1).
--max-cost: after each repetition the list-price cost of all N is projected; above the limit the runner stops (exit 1).
Login: CLAUDE_CODE_OAUTH_TOKEN or ANTHROPIC_API_KEY, else the short-lived access token of the Claude Code login.
Pre-checks run before the first model call (exit 2). Any error, timeout or signal stops everything: process groups are
killed, temp copies deleted, no report (exit 1, SIGINT 130, SIGTERM 143). Raw data stays in --work."""
import sys, os, re, json, time, shutil, signal, argparse, tempfile, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from registry_ab_run import (Fail, SIGNALS, finish, interrupted, jail, jail_env, kill_group, log, login, need_jail_tools,
                             read_text, save, sha, tree_sha256)

ARMS = ('a', 'a2', 'b')
TOOLS = 'Bash,Read,Write,Edit,Glob,Grep'
FLAGS = ['--output-format', 'stream-json', '--verbose', '--no-session-persistence', '--setting-sources', 'project',
         '--strict-mcp-config', '--permission-mode', 'acceptEdits', '--include-hook-events']
VARIABLES = ('text', 'effort', 'settings', 'files', 'mcp', 'search')  # A and B differ in exactly one of them
METRICS = ('guarded_steps', 'points', 'output_tokens', 'cost_micro_usd')
LIMIT = 'CLAUDE_CODE_MAX_OUTPUT_TOKENS'  # a settings pattern may set this instead of a hook
CUT_OFF = 'output token maximum'  # in the result Claude Code ends with when an answer stays over the limit
SERVER = '/opt/server.py'  # where a run sees the MCP server of its arm: outside the copy, read-only


def ended_at_limit(spec, path):
    """Did the run end because of the output limit, and is that limit the variable? Then it is a result, not a broken run."""
    if not any(LIMIT in spec[arm]['settings'].get('env', {}) for arm in 'ab'):
        return False
    try:
        result = json.loads(read_text(path).strip().splitlines()[-1])
        return result.get('type') == 'result' and result.get('is_error') is True and CUT_OFF in str(result.get('result'))
    except (ValueError, IndexError, AttributeError):
        return False


def short_hash(value):
    return sha(json.dumps(value, sort_keys=True).encode())[:12]


def flags(spec, arm):
    """Options of one arm. Settings (hooks) and subagents go in here and not into the copy: the agent cannot change them."""
    variant, agents = spec[arm[0]], spec['agents']
    tools = TOOLS + (',Agent' if agents else '') + (',Skill' if spec['skills'] else '') + (
        ',ToolSearch' if spec['servers'] else '')
    allowed, server_args = tools, []
    if variant['mcp']:
        name = variant['mcp']['name']
        allowed += f',mcp__{name}'
        config = {'mcpServers': {name: {'command': '/usr/bin/python3', 'args': ['-I', SERVER]}}}
        server_args = ['--mcp-config', json.dumps(config)]
    return ['--effort', variant['effort'], *FLAGS, '--tools', tools, '--allowedTools', allowed,
            '--settings', json.dumps({**variant['settings'], 'disableClaudeAiConnectors': True}),  # no pattern can undo it
            *(['--agents', json.dumps(agents)] if agents else []), *server_args]


def locked_in(spec, arm, pack, binary, copy):
    """(jail prefix, extra environment) of one arm: its MCP server is mounted read-only, tool search is set by a variable."""
    variant, prefix = spec[arm[0]], jail(binary, copy)
    if variant['mcp']:
        prefix[-1:-1] = ['--ro-bind', f'{os.path.dirname(pack)}/servers/{variant["mcp"]["name"]}.py', SERVER]
    return prefix, {'ENABLE_TOOL_SEARCH': variant['search']} if variant['search'] else {}


def applied(spec, arm):
    """What one arm gets besides the pack. The runner records it for each run, the report compares it with the pattern."""
    variant = spec[arm[0]]
    found = {'text_sha256': sha(variant['text'].encode()), 'effort': variant['effort'], 'settings': variant['settings'],
             'agents': spec['agents']}
    if spec['variable'] == 'files':
        found['files_sha256'] = short_hash(variant['files'])
    if spec['servers']:
        found.update(mcp=variant['mcp'], search=variant['search'])
    return found


def join_parts(fixtures, files, name):
    """{file in the copy: its parts in fixtures/parts/ joined}; Fail on a missing part or a path outside the copy."""
    joined = {}
    for path, parts in files.items():
        if os.path.isabs(path) or '..' in path.split('/'):
            raise Fail(f"pattern '{name}': {path} is not a path inside the copy", 2)
        for part in parts:
            if not re.fullmatch(r'[a-z0-9.-]+', part) or not os.path.isfile(f'{fixtures}/parts/{part}'):
                raise Fail(f"pattern '{name}': no such part: '{part}' (file in parts/)", 2)
        joined[path] = ''.join(read_text(f'{fixtures}/parts/{part}') for part in parts)
    return joined


def find_server(fixtures, server, name):
    """Name and hash of an MCP server in fixtures/servers/, {} if the arm has none."""
    if not server:
        return {}
    if not re.fullmatch(r'[a-z0-9]+', server) or not os.path.isfile(f'{fixtures}/servers/{server}.py'):
        raise Fail(f"pattern '{name}': no such MCP server: '{server}' (<name>.py in servers/)", 2)
    return {'name': server, 'sha256': sha(read_text(f'{fixtures}/servers/{server}.py').encode())}


def load_pattern(protocol, name, supports):
    """(pattern.json with the text of each arm filled in, pack folder); Fail if it is incomplete or A and B do not
    differ in exactly one variable. Also used by the report."""
    fixtures = f'{KB}/protocols/fixtures/{protocol}'
    folder = f'{fixtures}/patterns/{name}'
    if not re.fullmatch(r'[a-z0-9-]+', name) or not os.path.isfile(f'{folder}/pattern.json'):
        raise Fail(f"no such pattern: '{name}' (folder in fixtures/{protocol}/patterns/)", 2)
    spec = json.loads(read_text(f'{folder}/pattern.json'))
    missing = [key for key in ('supports', 'pack', 'metric', 'driver_unit', 'a', 'b') if key not in spec] + [
        f'{arm}.{key}' for arm in 'ab' for key in ('text', 'effort', 'driver', 'label') if key not in spec.get(arm, {})]
    if missing:
        raise Fail(f"pattern '{name}' incomplete: {', '.join(missing)} missing in pattern.json", 2)
    if spec['metric'] not in METRICS:
        raise Fail(f'unknown metric {spec["metric"]} in pattern.json (known: {", ".join(METRICS)})', 2)
    if spec['supports'] != supports:
        raise Fail(f"pattern '{name}' belongs to entry '{spec['supports']}', not '{supports}'", 2)
    for arm in 'ab':
        spec[arm]['text'] = read_text(f'{folder}/{spec[arm]["text"]}')
        spec[arm].setdefault('settings', {})
        spec[arm]['files'] = join_parts(fixtures, spec[arm].get('files', {}), name)
        spec[arm]['mcp'] = find_server(fixtures, spec[arm].get('mcp'), name)
        spec[arm].setdefault('search', '')
        if spec[arm]['search'] not in ('', 'true', 'false'):
            raise Fail(f"pattern '{name}': search must be \"true\" or \"false\"", 2)
    spec.setdefault('agents', {})
    differs = [k for k in VARIABLES if spec['a'][k] != spec['b'][k]]
    if len(differs) != 1:
        raise Fail(f'A and B must differ in exactly one of {", ".join(VARIABLES)}, not in {differs or "none"}', 2)
    spec['variable'] = differs[0]
    spec['servers'] = any(spec[arm]['mcp'] for arm in 'ab')
    if not spec['servers'] and (spec['a']['search'] or spec['b']['search']):
        raise Fail(f"pattern '{name}': search is set, but no arm has an MCP server", 2)
    spec['skills'] = any(path.startswith('.claude/skills/') for arm in 'ab' for path in spec[arm]['files'])
    pack = f'{fixtures}/{spec["pack"]}'
    for part in ('start/CLAUDE.md', 'task.md', 'check.py'):
        if not os.path.isfile(f'{pack}/{part}'):
            raise Fail(f'task pack incomplete: {spec["pack"]}/{part} missing', 2)
    pinned = re.search(rf'^ *- `{re.escape(spec["pack"])}`.*pack_sha256: ([0-9a-f]{{12}})',
                       read_text(f'{KB}/protocols/{protocol}.md'), re.M)
    found = tree_sha256(pack)[:12]
    if not pinned or pinned[1] != found:
        raise Fail(f'pack changed: tree hash {found} differs from the pack_sha256 '
                   f'{pinned[1] if pinned else "(none)"} in the protocol', 2)
    return spec, pack


def precheck(o):
    """Everything that can be checked before the first model call; returns (spec, pack, binary, work, timeout)."""
    if not (re.fullmatch(r'[a-z0-9-]+', o.supports)
            and any(os.path.isfile(f'{KB}/entries/{d}/{o.supports}.md') for d in os.listdir(f'{KB}/entries'))):
        raise Fail(f"no such entry: '{o.supports}' (file name in kb/entries/<provider>/)", 2)
    if not os.path.isfile(f'{KB}/protocols/{o.protocol}.md'):
        raise Fail(f"no such protocol: '{o.protocol}' (file name in kb/protocols/)", 2)
    spec, pack = load_pattern(o.protocol, o.pattern or o.supports, o.supports)
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', o.date):
        raise Fail('--date must be YYYY-MM-DD', 2)
    if o.n < 3:
        raise Fail(f'n={o.n} < 3 (need n >= 3 runs per arm)', 2)
    work = os.path.abspath(o.work)
    if os.path.exists(work) and (not os.path.isdir(work) or os.listdir(work)):
        raise Fail(f'work dir not empty: {work}', 2)
    binary = os.environ.get('CLAUDE_BIN') or shutil.which('claude')
    if not binary or not os.path.isfile(binary) or not os.access(binary, os.X_OK):
        raise Fail('CLAUDE_BIN not set or not executable (and no `claude` in PATH)', 2)
    need_jail_tools()
    folder = os.path.realpath(tempfile.gettempdir())
    while True:
        for name in ('CLAUDE.md', 'CLAUDE.local.md'):
            if os.path.exists(os.path.join(folder, name)):
                raise Fail(f'instruction file above temp dir: {os.path.join(folder, name)} (set TMPDIR elsewhere)', 2)
        if folder == os.path.dirname(folder):
            break
        folder = os.path.dirname(folder)
    try:
        timeout = int(os.environ.get('PROMPTAB_TIMEOUT') or 1200)
    except ValueError:
        raise Fail('PROMPTAB_TIMEOUT must be a whole number of seconds', 2)
    login(o.n * timeout)
    return spec, pack, os.path.abspath(binary), work, timeout


def prepare(copy, variant, pack, prompt):
    """Fill the temp copy and return its control hash."""
    shutil.copytree(f'{pack}/start', copy, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    control = tree_sha256(copy)  # before the pattern goes in: must be equal in all runs
    for path, text in [('CLAUDE.md', variant['text']), *variant['files'].items()]:  # added to the end of an existing file
        os.makedirs(os.path.dirname(f'{copy}/{path}'), exist_ok=True)
        with open(f'{copy}/{path}', 'a', encoding='utf-8') as f:
            f.write(text)
    return sha((control + sha(prompt.encode())).encode())


def check(pack, copy, name):
    """Score of the finished copy: the JSON line of the pack's check.py."""
    p = subprocess.run([sys.executable, '-I', f'{pack}/check.py', copy, f'{pack}/start'], capture_output=True, text=True)
    try:
        score = json.loads(p.stdout)
    except ValueError:
        raise Fail(f'check.py gave no result in run {name}: {p.stderr.strip()[-200:]}')
    return {**score, 'ok': p.returncode == 0}


def repetition(i, spec, pack, binary, model, work, timeout):
    """One run per arm side by side; returns their records. Nothing started here survives the call."""
    prompt = read_text(f'{pack}/task.md').strip()
    live, copies, records, savers = [], [], [], {}
    env = jail_env(timeout)
    try:
        for arm in ARMS:
            name = f'{arm}-{i}'
            copy = tempfile.mkdtemp(prefix='promptab-')
            copies.append(copy)
            record = {'run': name, 'arm': arm, 'i': i, 'raw': f'{name}.jsonl', **applied(spec, arm),
                      'control_sha256': prepare(copy, spec[arm[0]], pack, prompt)}
            prefix, extra = locked_in(spec, arm, pack, binary, copy)
            command = [*prefix, '-p', prompt, '--model', model, *flags(spec, arm)]
            try:
                process = subprocess.Popen(command, cwd=copy, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                           stderr=subprocess.PIPE, env={**env, **extra}, start_new_session=True)
            except OSError as e:
                raise Fail(f'cannot start CLAUDE_BIN in run {name}: {e.strerror}')
            live.append((process, record, copy))
            savers[name] = [save(process.stdout, f'{work}/{name}.jsonl'), save(process.stderr, f'{work}/{name}.err')]
        end = time.monotonic() + timeout
        for process, record, copy in live:
            try:
                code = process.wait(timeout=max(end - time.monotonic(), 0.1))
            except subprocess.TimeoutExpired:
                raise Fail(f'timeout after {timeout}s in run {record["run"]} (login, update or network problem?)')
            kill_group(process)  # nothing may keep the pipes open
            try:
                finish(savers[record['run']], code, f'{work}/{record["raw"]}', record['run'])
            except Fail:
                if not ended_at_limit(spec, f'{work}/{record["raw"]}'):
                    raise
            records.append({**record, 'check': check(pack, copy, record['run'])})
        return records
    finally:
        for process, _, _ in live:
            kill_group(process)
        for saver in sum(savers.values(), []):
            saver.join(10)
        for copy in copies:
            shutil.rmtree(copy, ignore_errors=True)


def cost(work, record):
    """List-price cost of one run, from the result event of its raw data."""
    for line in reversed(read_text(f'{work}/{record["raw"]}').splitlines()):
        if '"total_cost_usd"' in line:
            return json.loads(line)['total_cost_usd']
    raise Fail(f'no cost in run {record["run"]}, --max-cost cannot be checked')


def check_first(records, spec, pack, work):
    """The report's checks on the first repetition, so that a broken setup does not cost all N."""
    from prompt_ab_report import check_runs  # it imports this module
    fail = check_runs([dict(r) for r in records], spec, pack, work)
    if fail:
        raise Fail('stopped after the first repetition: ' + '; '.join(fail))


def experiment(o):
    spec, pack, binary, work, timeout = precheck(o)
    os.makedirs(work, exist_ok=True)
    runs = f'{work}/runs.jsonl'
    spent = 0
    for i in range(1, o.n + 1):
        records = repetition(i, spec, pack, binary, o.model, work, timeout)
        with open(runs, 'a', encoding='utf-8') as f:
            f.writelines(json.dumps(r) + '\n' for r in records)
        log(f'repetition {i} of {o.n} done: ' + ', '.join(
            f'{r["arm"]} {r["check"]["points"]}/{r["check"]["points_max"]}' for r in records))
        if i == 1:
            check_first(records, spec, pack, work)
        if o.max_cost is not None:
            spent += sum(cost(work, r) for r in records)
            if spent / i * o.n > o.max_cost:
                raise Fail(f'cost limit: {spent:.2f} USD after {i} of {o.n} repetitions, '
                           f'{spent / i * o.n:.2f} projected, limit {o.max_cost:.2f}')
    command = [sys.executable, '-I', f'{HERE}/prompt_ab_report.py', '--runs', runs, '--supports', o.supports,
               '--pattern', o.pattern or o.supports, '--protocol', o.protocol, '--date', o.date, '--out', o.out]
    for key, value in (('--setup', o.setup), ('--note', o.note)):
        if value:
            command += [key, value]
    code = subprocess.run(command).returncode
    return 128 - code if code < 0 else code


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ('supports', 'protocol', 'date', 'work', 'out', 'model'):
        p.add_argument('--' + key, required=True)
    for key in ('pattern', 'setup', 'note'):
        p.add_argument('--' + key, default='')
    p.add_argument('--n', type=int, default=3)
    p.add_argument('--max-cost', type=float)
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
