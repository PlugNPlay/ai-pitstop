"""long-session-ab end to end with a fake claude binary: one good run per scenario and the negative tests of MEASURE.md.
Each test calls the real runner, which calls the real report. The fake runs in the real jail; its mode makes it misbehave."""
import json, os, shutil, signal, subprocess, sys, time
from pathlib import Path
import pytest

REPO = Path(__file__).resolve().parents[3]
RUNNER, REPORT = REPO / 'kb/tools/long_session_run.py', REPO / 'kb/tools/long_session_report.py'
sys.path.insert(0, str(REPO / 'kb/tools'))
from long_session_run import SCENARIOS, plan, traits
from kb_rev import protocol_rev

pytestmark = pytest.mark.skipif(not (shutil.which('bwrap') and shutil.which('pasta')), reason='needs bwrap and pasta')
# The fake keeps context size, cost and access words of each session in HOME. Price: 1 micro-USD per 10 prompt tokens, five
# times that above 100,000; a compaction costs 5,000 and leaves 10,000 tokens. Like the real one it reports the session cost
# and counts a compaction as one more turn.
FAKE = '''#!/usr/bin/python3
import json, os, re, sys, time
mode = '@MODE@'; args = sys.argv; text = sys.stdin.read()
new = '--session-id' in args; session = args[args.index('--session-id' if new else '--resume') + 1]
store = os.environ['HOME'] + '/' + session; small = os.environ.get('CLAUDE_CODE_AUTO_COMPACT_WINDOW')
size, cost, words = (2000, 0, []) if new else json.load(open(store))
assert new != os.path.exists(store)
hit = {'sum': 'Compute' in text, 'b': bool(small) or (new and len(text) < 200)}
if mode == 'hang' and hit['sum']: time.sleep(60)
if mode == 'exit' and hit['sum']: sys.exit('login needed')
if mode == 'garbage' and hit['sum']: print('not json')
size += int(len(text) / 2.3); compact = []
if small and size > 77000 and mode != 'nocompact':
    compact = [{'type': 'system', 'subtype': 'compact_boundary', 'compact_metadata': {'pre_tokens': size}}]; size = 10000; cost += 5000; words = []
if mode == 'surprise' and not small and size > 77000: compact = [{'type': 'system', 'subtype': 'compact_boundary'}]
price = size // 10 * (5 if size > 100000 and '@MODEL@' == 'claude-haiku-5-5' else 1)
cost = price if mode == 'percall' else cost + price
words += re.findall(r'Access word of reference \\d+: (\\w+)', text)
m = re.search(r'Compute (\\d+) \\* (\\d+)', text)
answer = str(int(m[1]) * int(m[2])) if m else ' '.join(words) if 'List the access words' in text else 'OK.'
if mode == 'wrong' and m: answer = '7'
json.dump([size, cost, words], open(store, 'w'))
for e in ({'type': 'system', 'subtype': 'init', 'claude_code_version': '2.1.1' if mode == 'version' and m else '2.1.0', 'tools': ['Read'] if mode == 'tools' else []},
          *compact, {'type': 'result', 'is_error': mode == 'error', 'num_turns': 1 + len(compact) + (mode == 'turns'), 'result': answer, 'total_cost_usd': cost / 1e6,
           'modelUsage': {'other' if mode == 'model' else '@MODEL@': {}},
           'usage': {'input_tokens': 2, 'cache_creation_input_tokens': 8, 'cache_read_input_tokens': size - 10}}):
    print(json.dumps(e))
'''


@pytest.fixture
def start(tmp_path):
    fake, out, temp = tmp_path / 'claude', tmp_path / 'out.yaml', tmp_path / 'temp'
    temp.mkdir()

    def go(mode='', scenario='fresh-start', supports=None, n=3, timeout=30, date='2026-12-18'):
        info = SCENARIOS.get(scenario, SCENARIOS['fresh-start'])
        fake.write_text(FAKE.replace('@MODE@', mode).replace('@MODEL@', info['model']))
        fake.chmod(0o755)
        env = {**os.environ, 'CLAUDE_BIN': str(fake), 'LONGSESSION_TIMEOUT': str(timeout), 'TMPDIR': str(temp), 'CLAUDE_CODE_OAUTH_TOKEN': 'test'}
        return subprocess.Popen([sys.executable, '-I', str(RUNNER), '--supports', supports or info['entry'], '--scenario', scenario, '--date', date,
                                 '--work', str(tmp_path / 'work'), '--out', str(out), '--n', str(n)],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
    go.out, go.temp = out, temp
    return go


@pytest.fixture
def run(start):
    def go(*args, **options):
        p = start(*args, **options)
        _, p.err = p.communicate(timeout=120)
        assert not os.listdir(start.temp), 'temp folders left behind'
        return p, start.out
    return go


def numbers(text, key):
    return json.loads(next(line for line in text.splitlines() if line.startswith(key + ': ')).split(': ', 1)[1])


@pytest.mark.parametrize('scenario', SCENARIOS)
def test_good_run(run, scenario):
    p, out = run(scenario=scenario)
    assert p.returncode == 0, p.err
    text = out.read_text()
    assert f'pattern: {scenario}\n' in text and f'protocol_rev: {protocol_rev(str(REPO / "kb"), "long-session-ab")}\n' in text
    a, b = numbers(text, 'a_runs'), numbers(text, 'b_runs')
    assert a == numbers(text, 'a2_runs') and len(a) == 3 and max(b) < min(a) and 'WARN' not in p.err
    assert numbers(text, 'a_control') == numbers(text, 'b_control') == [{'fresh-start': 2, 'compact-window': 14, 'haiku-band': 1}[scenario]] * 3
    assert ('break_even_short_questions' in text) == (scenario == 'compact-window')


def test_cost_is_the_measured_calls_only(run, tmp_path):
    _, out = run()
    runs = [json.loads(line) for line in (tmp_path / 'work/runs.jsonl').read_text().splitlines()]
    read, ask = (next(r for r in runs if (r['arm'], r['i'], r['step']['kind']) == ('a', 1, k)) for k in ('read', 'sum'))
    assert numbers(out.read_text(), 'a_runs')[0] == round(1e6 * (ask['session_cost'] - read['session_cost']))


def test_compact_window_lines(run):
    text = run(scenario='compact-window')[1].read_text()
    assert numbers(text, 'a_words_kept') == [5] * 3 and max(numbers(text, 'b_words_kept')) < 5 and 'words_total: 5\n' in text
    assert min(numbers(text, 'b_compactions')) >= 1
    line = next(x for x in text.splitlines() if x.startswith('break_even'))
    assert float(line.split(': ')[1]) >= 0


@pytest.mark.parametrize('scenario', SCENARIOS)
def test_arms_differ_only_in_the_variable(scenario):
    a, b = plan(scenario, 'a'), plan(scenario, 'b')
    assert a == plan(scenario, 'a2') and traits(scenario, 'a') is traits(scenario, 'a2') and traits(scenario, 'a')['window'] is None and len(a) == len(b)
    differs = [(x['kind'], k) for x, y in zip(a, b) for k in x if x[k] != y[k]] + [('env', 'window')] * bool(traits(scenario, 'b')['window'])
    assert differs == {'fresh-start': [('sum', 'new')], 'compact-window': [('env', 'window')], 'haiku-band': [('read', 'items')]}[scenario]


@pytest.mark.parametrize('mode, scenario, message', [
    ('exit', 'fresh-start', 'login needed'), ('garbage', 'fresh-start', 'unreadable output in call'),
    ('version', 'fresh-start', 'Claude Code versions differ'), ('wrong', 'fresh-start', "wrong answer '7', expected '391'"),
    ('tools', 'fresh-start', "tools on (['Read'])"), ('error', 'fresh-start', 'error, more turns than expected'), ('turns', 'fresh-start', 'more turns than expected (2)'),
    ('model', 'fresh-start', "answered by ['other']"), ('percall', 'compact-window', 'session cost does not grow'),
    ('nocompact', 'compact-window', '0 compactions, expected at least one'), ('surprise', 'compact-window', 'compactions, expected none')])
def test_bad_run_writes_nothing(run, mode, scenario, message):
    p, out = run(mode, scenario)
    assert p.returncode == 1 and message in p.err and 'nothing written' in p.err and not out.exists()


@pytest.mark.parametrize('change, message', [
    (lambda r: r['usage'].update(cache_read_input_tokens=90_000), 'last prompt has 90010 tokens, expected more than 100000'), (lambda r: r.update(window='100000'), 'auto-compact window 100000, expected None'),
    (lambda r: r['step'].update(items=1), 'calls do not belong to scenario'), (lambda r: r.pop('usage'), 'raw data unreadable or incomplete')])
def test_report_rejects_changed_raw_data(run, tmp_path, change, message):
    run(scenario='haiku-band')
    raw = tmp_path / 'work/runs.jsonl'
    runs = [json.loads(line) for line in raw.read_text().splitlines()]
    change(next(r for r in runs if r['arm'] == 'a'))
    raw.write_text(''.join(json.dumps(r) + '\n' for r in runs))
    p = subprocess.run([sys.executable, '-I', str(REPORT), '--runs', str(raw), '--scenario', 'haiku-band', '--date', '2026-12-18',
                        '--out', str(tmp_path / 'other.yaml')], capture_output=True, text=True)
    assert p.returncode == 1 and message in p.stderr and not (tmp_path / 'other.yaml').exists()


def gone(tmp_path):
    return str(tmp_path) not in subprocess.run(['ps', '-eo', 'args'], capture_output=True, text=True).stdout


def test_hanging_call_stops_all_repetitions(run, tmp_path):
    begin = time.monotonic()
    p, out = run('hang', timeout=3)
    assert p.returncode == 1 and 'timeout after 3s in call' in p.err and time.monotonic() - begin < 30
    assert not out.exists() and gone(tmp_path)


def test_signal_stops_all_repetitions(start, tmp_path):
    p = start('hang', timeout=60)
    deadline = time.monotonic() + 30
    while len(os.listdir(start.temp)) < 6 and time.monotonic() < deadline:
        time.sleep(0.05)
    p.send_signal(signal.SIGTERM)
    _, err = p.communicate(timeout=30)
    assert p.returncode == 143 and 'nothing written' in err and not start.out.exists() and not os.listdir(start.temp) and gone(tmp_path)


@pytest.mark.parametrize('options, message', [
    ({'n': 2}, 'n=2 < 3'), ({'supports': 'model-haiku-5-5'}, 'belongs to entry'), ({'scenario': 'nothing'}, 'no such scenario'), ({'date': 'today'}, 'YYYY-MM-DD')])
def test_wrong_arguments_stop_before_any_call(run, tmp_path, options, message):
    p, out = run(**options)
    assert p.returncode == 2 and message in p.err and not out.exists() and not (tmp_path / 'work').exists()
