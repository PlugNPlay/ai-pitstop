"""cache-break-ab end to end with a fake claude binary: one good run per scenario and the negative tests of MEASURE.md.
Each test calls the real runner, which calls the real report. The fake runs in the real jail; its mode makes it misbehave."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
import pytest

REPO = Path(__file__).resolve().parents[3]
RUNNER = REPO / 'kb/tools/cache_break_run.py'
REPORT = REPO / 'kb/tools/cache_break_report.py'
sys.path.insert(0, str(REPO / 'kb/tools'))
from cache_break_run import INVALID, ORDER, SCENARIOS, settings
from kb_rev import protocol_rev

pytestmark = pytest.mark.skipif(not (shutil.which('bwrap') and shutil.which('pasta')), reason='needs bwrap and pasta')
BREAKS = {'model', 'mcp-search-off', 'early-text', 'remove-tool-search-off'}
# The fake keeps its first round in HOME like the real one; a changed call is told apart by its arguments.
FAKE = '''#!/usr/bin/python3
import json, os, sys, time
mode = '@MODE@'; args = sys.argv; arg = lambda k: args[args.index(k) + 1]
first = '--session-id' in args
store = os.environ['HOME'] + '/session'
now = [arg('--model'), arg('--effort'), arg('--tools'), arg('--append-system-prompt'), '--mcp-config' in args]
if first: json.dump([arg('--session-id'), now], open(store, 'w'))
session, before = json.load(open(store))
if not first: assert arg('--resume') == session and '--fork-session' in args
changed = now != before
if mode == 'hang' and changed: time.sleep(60)
if mode == 'exit' and changed: sys.exit('login needed')
if mode == 'garbage' and changed: print('not json')
rebuilt = changed and @BREAKS@
fresh = 20000 if first or rebuilt or (mode == 'cold' and not changed) else 40
whole = 23000 + (1000 if mode == 'control' and changed else 0)
tools = arg('--tools').split(',')
if now[4]: tools.append('mcp__depot__stock')
if mode == 'tools' and changed: tools.pop()
for e in ({'type': 'system', 'subtype': 'init', 'claude_code_version': '2.1.1' if mode == 'version' and changed else '2.1.0',
           'tools': tools, 'mcp_servers': [{'name': 'depot', 'status': 'failed' if mode == 'mcp' else 'connected'}] if now[4] else []},
          {'type': 'assistant', 'message': {'model': 'other' if mode == 'answer' else now[0]}},
          {'type': 'result', 'is_error': False, 'num_turns': 2 if mode == 'turns' else 1, 'total_cost_usd': 0.01,
           'usage': {'input_tokens': 2, 'cache_creation_input_tokens': fresh - 2, 'cache_read_input_tokens': whole - fresh}}):
    print(json.dumps(e))
'''


@pytest.fixture
def run(tmp_path):
    fake, out, temp = tmp_path / 'claude', tmp_path / 'out.yaml', tmp_path / 'temp'
    temp.mkdir()

    def go(mode='', scenario='mcp-search-off', supports=None, n=3, timeout=30, extra=()):
        fake.write_text(FAKE.replace('@MODE@', mode).replace('@BREAKS@', repr(scenario in BREAKS)))
        fake.chmod(0o755)
        supports = supports or SCENARIOS.get(scenario, [INVALID])[0]
        env = {**os.environ, 'CLAUDE_BIN': str(fake), 'CACHEBREAK_TIMEOUT': str(timeout), 'TMPDIR': str(temp),
               'CLAUDE_CODE_OAUTH_TOKEN': 'test'}
        p = subprocess.run([sys.executable, '-I', str(RUNNER), '--supports', supports, '--scenario', scenario, '--date',
                            '2026-12-18', '--work', str(tmp_path / 'work'), '--out', str(out), '--n', str(n), *extra],
                           capture_output=True, text=True, env=env, timeout=120)
        assert not os.listdir(temp), 'temp folders left behind'
        return p, out
    return go


@pytest.mark.parametrize('scenario', SCENARIOS)
def test_good_run(run, scenario):
    p, out = run(scenario=scenario)
    assert p.returncode == 0, p.stderr
    text = out.read_text()
    assert f'pattern: {scenario}\n' in text and 'a_runs: [40, 40, 40]' in text
    assert f'b_runs: {[20000 if scenario in BREAKS else 40] * 3}' in text
    assert 'WARN' not in p.stderr and f'b_kept_cache_runs: {0 if scenario in BREAKS else 3} of 3\n' in text
    assert f'protocol_rev: {protocol_rev(str(REPO / "kb"), "cache-break-ab")}\n' in text


@pytest.mark.parametrize('scenario', SCENARIOS)
def test_arms_differ_only_in_the_variable(scenario):
    a, a2, b = (settings(scenario, arm, 'claude-haiku-5-5') for arm in ('a', 'a2', 'b'))
    assert a == a2
    differs = {k for k in a if a[k] != b[k]}
    if SCENARIOS[scenario][0] == ORDER:
        assert differs == {'system', 'tail'} and (a['system'], a['tail']) == (b['tail'], b['system'])
    else:
        assert len(differs) == 1


@pytest.mark.parametrize('mode, message', [
    ('exit', 'login needed'), ('garbage', 'unreadable output in call b-1'),
    ('version', 'Claude Code versions differ'), ('control', 'control differs between arms'),
    ('cold', 'read too little from the cache'), ('turns', 'more than one request'), ('answer', "answered by ['other']"),
    ('tools', "b-1: tool list ['Read', 'Glob', 'Grep'], expected"), ('mcp', "MCP servers [('depot', 'failed')]")])
def test_bad_run_writes_nothing(run, mode, message):
    p, out = run(mode)
    assert p.returncode == 1 and message in p.stderr and 'nothing written' in p.stderr
    assert mode != 'exit' or 'claude exited 1 in call b-1' in p.stderr  # pasta may add its own line in between
    assert not out.exists()


def test_mixed_result_warns(run, tmp_path):
    run()
    raw = tmp_path / 'work/runs.jsonl'
    runs = [json.loads(line) for line in raw.read_text().splitlines()]
    kept = next(r for r in runs if r['step'] == 'b')
    kept['usage'] = next(r for r in runs if r['step'] == 'a')['usage']
    raw.write_text(''.join(json.dumps(r) + '\n' for r in runs))
    p = subprocess.run([sys.executable, '-I', str(REPORT), '--runs', str(raw), '--scenario', 'mcp-search-off', '--date',
                        '2026-12-18', '--out', str(tmp_path / 'mixed.yaml')], capture_output=True, text=True)
    assert p.returncode == 0 and 'WARN B kept the cache in 1 of 3 runs' in p.stderr


def test_hanging_call_is_stopped(run, tmp_path):
    start = time.monotonic()
    p, out = run('hang', timeout=3)
    assert p.returncode == 1 and 'timeout after 3s in call b-1' in p.stderr and time.monotonic() - start < 30
    assert not out.exists()
    assert str(tmp_path) not in subprocess.run(['ps', '-eo', 'args'], capture_output=True, text=True).stdout


@pytest.mark.parametrize('options, message', [
    ({'n': 2}, 'n=2 < 3'), ({'supports': 'no-such-entry'}, 'belongs to entry'), ({'supports': ORDER}, 'belongs to entry'),
    ({'scenario': 'nothing'}, 'no such scenario'),
    ({'scenario': 'model', 'extra': ('--model', 'claude-sonnet-5-5')}, 'needs another --model')])
def test_wrong_arguments_stop_before_any_call(run, tmp_path, options, message):
    p, out = run(**options)
    assert p.returncode == 2 and message in p.stderr
    assert not out.exists() and not (tmp_path / 'work').exists()


def test_report_rejects_runs_of_another_scenario(run, tmp_path):
    run(scenario='effort')
    p = subprocess.run([sys.executable, '-I', str(REPORT), '--runs', str(tmp_path / 'work/runs.jsonl'), '--scenario',
                        'model', '--date', '2026-12-18', '--out', str(tmp_path / 'other.yaml')], capture_output=True, text=True)
    assert p.returncode == 1 and 'settings do not belong to scenario model' in p.stderr
    assert not (tmp_path / 'other.yaml').exists()
