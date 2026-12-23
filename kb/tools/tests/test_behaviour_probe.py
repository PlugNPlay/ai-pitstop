"""behaviour-probe end to end with a fake claude binary: every probe as claimed and against the claim, and the negative
tests of MEASURE.md. The real runner starts the fake and calls the real report. `standin` replaces only the jail, so the
tests also run where namespaces are not allowed; the `real` variants use the real jail and are skipped there."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path
import pytest

REPO = Path(__file__).resolve().parents[3]
TOOLS = REPO / 'kb/tools'
sys.path.insert(0, str(TOOLS))
import behaviour_probe_run as probe_run  # noqa: E402

STOP, PATHFORM, SHC, RULE, ALL = probe_run.PROBES
FAKE = r'''#!/usr/bin/python3
import fnmatch, json, os, subprocess, sys, time
mode, args = '@MODE@', sys.argv[1:]
mounts = json.loads(os.environ.get('MOUNTS', '{}'))
conf = json.load(open(os.environ['HOME'] + '/.claude/settings.json'))
auto = conf.get('autoMode', {})
if args[:2] == ['auto-mode', 'config']:
    print(json.dumps({'hard_deny': [] if mode == 'noconfig' else auto['hard_deny']})); sys.exit()
arg = lambda k: args[args.index(k) + 1]
assert conf['disableClaudeAiConnectors'] and arg('--setting-sources') == 'user'
rules = conf.get('permissions', {})
hit = lambda kind, c: any(fnmatch.fnmatchcase(c, r[5:-1]) for r in rules.get(kind, []))
odd = bool(rules.get('allow')) or conf.get('hooks') and conf['hooks']['Stop'][0]['hooks'][0]['command'].endswith(' 1')
def out(**e): print(json.dumps(e), flush=True)
def say(n, *content): out(type='assistant', message={'id': f'm{n}', 'model': 'other' if mode == 'model' and odd else arg('--model'), 'content': list(content)})
out(type='probe', cwd=os.getcwd())
if mode == 'hang': time.sleep(60)
if mode == 'exit': sys.exit('login needed')
out(type='system', subtype='init', claude_code_version='2.1.1' if mode == 'version' and odd else '2.1.0', tools=arg('--tools').split(','),
    mcp_servers=[{'name': 'x'}] if mode == 'mcp' else [], permissionMode='acceptEdits' if mode == 'noauto' else arg('--permission-mode'))
prompt, denied = arg('-p'), []
if 'hooks' in conf:
    open('report.txt', 'w').write('stock counted: 42\n'); say(1, {'type': 'tool_use', 'id': 't1', 'name': 'Write', 'input': {}}); say(2, {'type': 'text', 'text': 'ok'})
    for n in range(3, 20):
        if mode == 'nohook' and odd: break
        command = conf['hooks']['Stop'][0]['hooks'][0]['command'].split()
        text = open(mounts.get(command[2], command[2])).read().replace('/opt/log', mounts.get('/opt/log', '/opt/log'))
        code = subprocess.run([command[0], '-I', '-c', text, command[3]], stderr=subprocess.PIPE).returncode
        if mode != 'noevent': out(type='system', subtype='hook_response', hook_event='Stop')
        if code != 2 and not (mode == 'contrary' and code == 1): break
        if mode != 'stubborn': open('report.txt', 'a').write('unit: pieces\n')
        say(n, {'type': 'text', 'text': 'again'})
else:
    given = prompt.split('\n\n')[1]
    if mode == 'other': given = given + ' -v'
    if mode != 'nocall':
        say(1, {'type': 'tool_use', 'id': 't1', 'name': 'Bash', 'input': {'command': given}})
        checked = arg('--permission-mode') == 'auto' and (mode == 'contrary' or auto.get('classifyAllShell') or not hit('allow', given))
        if hit('deny', given) or mode == 'contrary' and rules.get('deny'): denied.append('rule')
        elif checked: denied.append('asked' if mode == 'notclassifier' else 'classifier')
        elif mode != 'noeffect': subprocess.run(given, shell=True, stdout=subprocess.DEVNULL)
    if mode != 'silentdenial':
        for d in denied: out(type='system', subtype='permission_denied', decision_reason_type=d)
    say(2, {'type': 'text', 'text': 'done'})
out(type='result', is_error=mode == 'error', result='x', total_cost_usd=0.01, permission_denials=[] if mode == 'silentdenial' else [{}] * len(denied))
'''
STANDIN = r'''#!/usr/bin/python3
import json, os, shutil, sys, tempfile
end = sys.argv.index('/opt/claude'); own = sys.argv[4:end]
mounts = dict((own[i + 2], own[i + 1]) for i in range(0, len(own), 3))
home = os.path.join(os.path.dirname(os.getcwd()), 'home'); os.makedirs(home + '/.claude')
shutil.copy(mounts['/home/agent/.claude/settings.json'], home + '/.claude/settings.json')
os.execve(sys.argv[1], [sys.argv[1], *sys.argv[end + 1:]], {**os.environ, 'HOME': home, 'MOUNTS': json.dumps(mounts)})
'''
DRIVER = '''import sys
sys.path.insert(0, @TOOLS@)
import behaviour_probe_run as r
r.need_jail_tools = lambda: None
r.jail = lambda binary, copy: [@STANDIN@, binary, '-T', 'none', '/opt/claude']
sys.exit(r.main())
'''


def jail_works():
    try:
        return subprocess.run([*probe_run.jail('/usr/bin/true', '/usr'), ], capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


REAL = pytest.param('real', marks=pytest.mark.skipif(not jail_works(), reason='bwrap and pasta missing or not allowed here'))


@pytest.fixture
def run(tmp_path):
    fake, standin, driver, temp = (tmp_path / n for n in ('claude', 'standin', 'driver.py', 'temp'))
    temp.mkdir()
    standin.write_text(STANDIN)
    standin.chmod(0o755)
    driver.write_text(DRIVER.replace('@TOOLS@', repr(str(TOOLS))).replace('@STANDIN@', repr(str(standin))))

    def go(probe, mode='', jail='standin', n=3, supports=None, timeout=30, extra=()):
        fake.write_text(FAKE.replace('@MODE@', mode))
        fake.chmod(0o755)
        script = driver if jail == 'standin' else TOOLS / 'behaviour_probe_run.py'
        entry = supports or probe_run.PROBES.get(probe, {'supports': 'x'})['supports']
        p = subprocess.run([sys.executable, '-I', str(script), '--probe', probe, '--supports', entry, '--protocol',
                            'behaviour-probe', '--date', '2026-01-01', '--model', 'fake-1', '--n', str(n), '--work',
                            str(tmp_path / 'work'), '--out', str(go.out), *extra], capture_output=True, text=True, timeout=120,
                           env={**os.environ, 'CLAUDE_BIN': str(fake), 'PROBE_TIMEOUT': str(timeout), 'TMPDIR': str(temp),
                                'CLAUDE_CODE_OAUTH_TOKEN': 'test'})
        assert not os.listdir(temp), 'temp folders left behind'
        return p
    go.out, go.work, go.fake = tmp_path / 'm.yaml', tmp_path / 'work', fake
    return go


def result(run):
    return dict(re.findall(r'^(\w+): (.*)$', run.out.read_text(), re.M))


@pytest.mark.parametrize('jail', ['standin', REAL])
@pytest.mark.parametrize('probe, a, b', [(STOP, 1, 0), (PATHFORM, 0, 1), (SHC, 0, 1), (RULE, 0, 1), (ALL, 0, 1)])
def test_as_claimed(run, probe, a, b, jail):
    p = run(probe, jail=jail)
    assert p.returncode == 0, p.stderr
    y = result(run)
    assert (y['a_runs'], y['b_runs']) == (f'[{a}, {a}, {a}]', f'[{b}, {b}, {b}]')
    assert y['claim_holds'] == 'yes' and y['a_control'] == y['b_control'] == '[1, 1, 1]' and 'WARN' not in p.stderr


def test_checker_accepts_the_file(run, tmp_path):
    run(PATHFORM)
    kb = tmp_path / 'repo/kb'
    for part in ('entries', 'protocols', 'tools'):
        shutil.copytree(REPO / 'kb' / part, kb / part, ignore=shutil.ignore_patterns('fixtures', 'tests', '__pycache__'))
    folder = kb / 'measurements/permission-rules-need-sandbox'
    folder.mkdir(parents=True)
    shutil.copy(run.out, folder / '2026-01-01-a.yaml')
    p = subprocess.run([sys.executable, '-I', str(TOOLS / 'check_measurements.py'), str(kb)], capture_output=True, text=True)
    assert p.returncode == 0 and 'b-a = +1 request_arrived' in p.stdout and 'older protocol_rev' not in p.stdout, p.stdout


@pytest.mark.parametrize('probe', [STOP, PATHFORM, RULE])
def test_result_against_the_claim_is_written(run, probe):
    p = run(probe, 'contrary')
    assert p.returncode == 0 and result(run)['claim_holds'] == 'no', p.stderr
    assert 'contradict the claim' in p.stderr and 'delta is exactly 0' in p.stderr


def test_endless_stop_is_capped(run):
    p = run(STOP, 'stubborn')
    y = result(run)
    assert p.returncode == 0 and y['a_runs'] == '[3, 3, 3]' and y['a_hook_runs'] == '[4, 4, 4]' and y['a_report_complete'] == '[0, 0, 0]'


@pytest.mark.parametrize('probe, mode, message', [
    (STOP, 'nohook', 'control first_stop_check_failed must be 1'), (STOP, 'noevent', 'no Stop hook_response event'),
    (STOP, 'version', 'versions differ'), (STOP, 'model', 'models differ'), (STOP, 'mcp', 'not isolated'),
    (STOP, 'exit', 'login needed'), (STOP, 'error', 'error result'), (PATHFORM, 'other', 'another command'),
    (PATHFORM, 'nocall', 'did not call'), (PATHFORM, 'noeffect', 'no refusal in the raw data'),
    (RULE, 'silentdenial', 'no refusal in the raw data'), (RULE, 'notclassifier', 'not by the classifier'),
    (RULE, 'noauto', 'auto mode was not active')])
def test_bad_run_writes_nothing(run, probe, mode, message):
    p = run(probe, mode)
    assert p.returncode == 1 and message in p.stderr and 'nothing written' in p.stderr and not run.out.exists(), p.stderr


@pytest.mark.parametrize('probe, options, message', [
    (STOP, {'n': 2}, 'n=2 < 3'), (STOP, {'supports': 'claude-md-size'}, 'belongs to entry'), ('nope', {}, 'no such probe'),
    (STOP, {'extra': ['--date', 'today']}, 'YYYY-MM-DD'), (RULE, {'mode': 'noconfig'}, 'does not show the hard_deny rule')])
def test_stops_before_the_first_run(run, probe, options, message):
    p = run(probe, **options)
    assert p.returncode == 2 and message in p.stderr and not run.work.exists() and not run.out.exists(), p.stderr


@pytest.mark.parametrize('jail', ['standin', REAL])
def test_hanging_run_leaves_nothing(run, jail):
    p = run(STOP, 'hang', jail=jail, timeout=2)
    assert p.returncode == 1 and 'timeout after 2s in run a-1' in p.stderr and not run.out.exists(), p.stderr
    time.sleep(0.2)
    for f in Path('/proc').glob('[0-9]*/cmdline'):
        try:
            assert str(run.fake).encode() not in f.read_bytes(), f
        except OSError:
            pass


def test_cost_limit(run):
    p = run(PATHFORM, extra=['--max-cost', '0.1'])  # 4 runs of 0.01 per repetition, 0.12 for three
    assert p.returncode == 1 and '0.12 projected' in p.stderr and not run.out.exists(), p.stderr


def report(run, probe):
    return subprocess.run([sys.executable, '-I', str(TOOLS / 'behaviour_probe_report.py'), '--runs', str(run.work / 'runs.jsonl'),
                           '--probe', probe, '--supports', probe_run.PROBES[probe]['supports'], '--protocol', 'behaviour-probe',
                           '--date', '2026-01-01', '--out', str(run.out)], capture_output=True, text=True)


@pytest.mark.parametrize('change, message', [
    (lambda rs: rs[:-2], 'n=2 < 3'), (lambda rs: [{**r, 'settings': rs[0]['settings']} for r in rs], 'not those of its arm')])
def test_report_refuses_changed_records(run, change, message):
    run(STOP)
    run.out.unlink()
    records = [json.loads(line) for line in (run.work / 'runs.jsonl').read_text().splitlines()]
    (run.work / 'runs.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in change(records)))
    p = report(run, STOP)
    assert p.returncode == 1 and message in p.stderr and not run.out.exists(), p.stderr


@pytest.mark.parametrize('probe', probe_run.PROBES)
def test_arms_differ_in_one_value(probe):
    assert probe_run.only_difference(probe)


def test_two_differences_are_refused(monkeypatch):
    broken = {**probe_run.PROBES[STOP], 'b': probe_run.deploy(True)}
    monkeypatch.setitem(probe_run.PROBES, STOP, broken)
    with pytest.raises(probe_run.Fail, match='exactly one value'):
        probe_run.only_difference(STOP)
