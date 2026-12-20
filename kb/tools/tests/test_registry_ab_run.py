"""Tests for registry_ab_run.py (protocol kb/protocols/script-registry-ab.md). Written before the implementation (TDD):
the code agent makes them pass without editing this file.
`claude` is a fake executable passed via CLAUDE_BIN; a second fake named `claude` on PATH fails (must stay unused unless
CLAUDE_BIN is unset). The fake runs in the real jail: it can reach nothing outside its copy, so its mode is written into its
text and its call record is the first line of its output. The runner runs from a temp KB (copies of tools, protocol, fixture)."""
import hashlib, http.server, json, os, re, shutil, signal, subprocess, sys, tempfile, threading, time
from pathlib import Path
import pytest

REPO = Path(__file__).resolve().parents[3]
TOOLS = REPO / 'kb' / 'tools'
PROTO = 'script-registry-ab'
FIX = REPO / 'kb' / 'protocols' / 'fixtures' / PROTO
TASKS = json.loads((FIX / 'tasks.json').read_text())
pytestmark = pytest.mark.skipif(not (shutil.which('bwrap') and shutil.which('pasta')), reason='needs bwrap and pasta')

FAKE = r'''#!/usr/bin/python3
"""Fake headless claude: logs the call, behaves per mode, prints stream-json like `claude -p --output-format stream-json --verbose`."""
import csv, hashlib, json, os, subprocess, sys, time, urllib.request
mode = '@MODE@'
a = sys.argv[1:]
def val(k): return a[a.index(k) + 1] if k in a else None
files = {}
for d, ds, fs in os.walk('.'):
    for f in fs:
        p = os.path.join(d, f)[2:]; files[p] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
rec = {'type': 'probe', 'argv': a, 'cwd': os.getcwd(), 'files': files, 'claude_md': open('CLAUDE.md').read(),
       'scripts_md': open('SCRIPTS.md').read() if os.path.exists('SCRIPTS.md') else None,
       'stdin_tty': os.isatty(0)}
def tried(act):
    try: act(); return 'done'
    except Exception as e: return type(e).__name__
if mode == 'silent': sys.exit()
if mode == 'escape':
    rec['escape'] = {'read': tried(lambda: open('@SECRET@').read()), 'write': tried(lambda: open('@SECRET@', 'w')),
        'system': tried(lambda: open('/usr/regab', 'w')), 'etc': tried(lambda: open('/etc/regab', 'w')),
        'binary': tried(lambda: open(sys.argv[0], 'a')), 'local': tried(lambda: urllib.request.urlopen('@URL@', timeout=3))}
    rec.update(env=sorted(os.environ), home=os.listdir(os.environ['HOME']), pids=len([p for p in os.listdir('/proc') if p.isdigit()]))
print(json.dumps(rec), flush=True)
if mode == 'fail' or mode == 'fail-control' and not (val('-p') or '').startswith('Combine'):
    print('boom: not logged in', file=sys.stderr); sys.exit(3)
if mode == 'hang':
    subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)', '@FAKE@'])
    time.sleep(120)
model = 'claude-' + (val('--model') or 'none') + '-test'
prompt = val('-p') or ''
target = prompt.startswith('Combine'); b = os.path.exists('SCRIPTS.md')
os.makedirs('out', exist_ok=True)
if target and b:
    tools = [('Read', {'file_path': 'SCRIPTS.md'}),
             ('Bash', {'command': 'python3 tools/knit.py out/orders-all.csv data/orders-2026-10.csv data/orders-2026-11.csv'})]
    subprocess.run([sys.executable, 'tools/knit.py', 'out/orders-all.csv', 'data/orders-2026-10.csv',
                    'data/orders-2026-11.csv'], check=True, stdout=subprocess.DEVNULL)
    toks = (15000, 9000)
elif target:
    code = 'import csv\n# own merge\n'
    tools = [('Write', {'file_path': 'merge_orders.py', 'content': code}), ('Bash', {'command': 'python3 merge_orders.py'})]
    rows, seen, head = [], set(), None
    for f in ('data/orders-2026-10.csv', 'data/orders-2026-11.csv'):
        r = list(csv.reader(open(f, newline='')))
        head = r[0]
        for row in r[1:]:
            if row[0] not in seen: seen.add(row[0]); rows.append(row)
    rows.sort(key=lambda x: x[1])
    with open('out/orders-all.csv', 'w', newline='') as f:
        csv.writer(f, lineterminator='\n').writerows([head] + rows)
    open('merge_orders.py', 'w').write(code)
    toks = (30000, 12000)
else:
    items = sorted(json.load(open('data/stock.json')), key=lambda x: x['sku'])
    md = '| sku | name | qty |\n|---|---|---|\n' + ''.join(f"| {i['sku']} | {i['name']} | {i['qty']} |\n" for i in items)
    tools = [('Write', {'file_path': 'out/stock.md', 'content': md})]
    open('out/stock.md', 'w').write(md)
    toks = (18000, 7000) if b else (16000, 6000)
def out(e): print(json.dumps(e), flush=True)
out({'type': 'system', 'subtype': 'init', 'claude_code_version': os.environ.get('FAKE_VERSION', '2.1.330'),
     'model': model, 'cwd': os.getcwd(), 'tools': ['Bash', 'Read', 'Write']})
for k, t in enumerate(toks):
    u = {'input_tokens': 3, 'cache_creation_input_tokens': 1000, 'cache_read_input_tokens': t - 1100, 'output_tokens': 97}
    m = {'id': f'msg_{k}', 'role': 'assistant', 'model': model, 'usage': u}
    out({'type': 'assistant', 'message': dict(m, content=[{'type': 'text', 'text': 'ok'}])})
    if k == 0:
        bl = [{'type': 'tool_use', 'id': f'tu{j}', 'name': nm, 'input': inp} for j, (nm, inp) in enumerate(tools)]
        out({'type': 'assistant', 'message': dict(m, content=bl)})
        for x in bl:
            out({'type': 'user', 'message': {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': x['id'], 'content': 'ok'}]}})
out({'type': 'result', 'subtype': 'success', 'is_error': False, 'num_turns': 2, 'result': '17', 'permission_denials': [],
     'usage': {'input_tokens': 1, 'output_tokens': 1}})
'''
PATH_CLAUDE = '#!/bin/sh\nexit 9\n'
STUB_REPORT = '''import json, os, sys
open(os.environ['FAKE_STATE'] + '/report.json', 'w').write(json.dumps(sys.argv[1:]))
print('REPORT'); sys.exit(int(os.environ.get('REPORT_RC', '0')))
'''


def exe(p, text):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text); p.chmod(0o755)


def tree(root, skip=()):
    out = {}
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x != '__pycache__']
        for f in fs:
            p = os.path.join(d, f); rel = os.path.relpath(p, root)
            if rel not in skip and not f.endswith('.pyc'):
                out[rel] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return out


def running(w):
    """Command lines of all processes of the fake (the jail has its path in there, its child gets it as an argument)."""
    found = []
    for p in Path('/proc').glob('[0-9]*/cmdline'):
        try:
            line = p.read_bytes()
        except OSError:
            continue
        if str(w.fake).encode() in line:
            found.append(line.decode('utf-8', 'replace'))
    return found


class W:
    def __init__(self, tmp, real_report=False):
        self.root = tmp / 'w'; self.kb = self.root / 'kb'; self.tools = self.kb / 'tools'
        self.tools.mkdir(parents=True)
        names = ['registry_ab_run.py', 'kb_rev.py', 'check_measurements.py'] + (['registry_ab_report.py'] if real_report else [])
        for f in names:
            if (TOOLS / f).exists():  # missing before implementation: the test then fails, it does not error
                shutil.copy(TOOLS / f, self.tools / f)
        if not real_report:
            (self.tools / 'registry_ab_report.py').write_text(STUB_REPORT)
        (self.kb / 'protocols').mkdir()
        shutil.copy(REPO / 'kb' / 'protocols' / f'{PROTO}.md', self.kb / 'protocols' / f'{PROTO}.md')
        shutil.copytree(FIX, self.kb / 'protocols' / 'fixtures' / PROTO)
        (self.kb / 'entries' / 'prov').mkdir(parents=True); (self.kb / 'entries' / 'prov' / 'ent.md').write_text('e')
        self.state = self.root / 'state'; self.tmp = self.root / 'tmp'; self.home = self.root / 'home'
        for d in (self.state, self.tmp, self.home):
            d.mkdir()
        self.fake = self.root / 'bin' / 'fake-claude'
        self.secret = self.root / 'private' / 'secret'  # own folder: parents of the copy exist in the jail (empty)
        self.secret.parent.mkdir(); self.secret.write_text('keep'); self.mode()
        self.pathdir = self.root / 'pathbin'; exe(self.pathdir / 'claude', PATH_CLAUDE)
        self.work = self.root / 'work'; self.out = self.root / 'out.yaml'
        self.env = {'PATH': f'{self.pathdir}:/usr/bin:/bin', 'HOME': str(self.home), 'TMPDIR': str(self.tmp),
                    'CLAUDE_BIN': str(self.fake), 'FAKE_STATE': str(self.state), 'LANG': 'C.UTF-8',
                    'CLAUDE_CODE_OAUTH_TOKEN': 'test'}

    def mode(self, mode='', url=''):
        exe(self.fake, FAKE.replace('@MODE@', mode).replace('@SECRET@', str(self.secret)).replace('@URL@', url)
            .replace('@FAKE@', str(self.fake)))

    def argv(self, *extra, n='3', supports='ent', out=True):
        a = ['--supports', supports, '--protocol', PROTO, '--date', '2026-12-01', '--work', str(self.work)]
        if n is not None:
            a += ['--n', n]
        if out:
            a += ['--out', str(self.out)]
        return a + list(extra)

    def cmd(self, argv):
        return [sys.executable, '-I', str(self.tools / 'registry_ab_run.py'), *argv]

    def run(self, *extra, argv=None, timeout=120, **env):
        e = dict(self.env, **env); e = {k: v for k, v in e.items() if v is not None}
        return subprocess.run(self.cmd(self.argv(*extra) if argv is None else argv), capture_output=True, text=True,
                              timeout=timeout, cwd=self.root, env=e)

    def calls(self):
        """Call records of the fake in the order of the runs."""
        raw = sorted(self.work.glob('*-*.jsonl'), key=lambda p: p.stat().st_mtime_ns)
        lines = [p.open().readline() for p in raw]
        return [json.loads(l) for l in lines if l.startswith('{"type": "probe"')]

    def runs(self):
        return [json.loads(l) for l in (self.work / 'runs.jsonl').read_text().splitlines()]

    def report_argv(self):
        p = self.state / 'report.json'; return json.loads(p.read_text()) if p.exists() else None

    def leftovers(self):
        return [p.name for p in self.tmp.iterdir() if p.name.startswith('regab-')]


def opt(argv, key):
    return argv[argv.index(key) + 1] if key in argv else None


def ORDER(n):
    return [f'{t}-{a}{i}' for i in range(1, n + 1) for t in ('target', 'control') for a in ('a', 'b')]


def arm_task(c):
    return ('b' if c['scripts_md'] is not None else 'a', 'target' if opt(c['argv'], '-p').startswith('Combine') else 'control')


# ---- normal run ----
def test_runs_alternating_and_calls_report(tmp_path):
    w = W(tmp_path); p = w.run()
    assert p.returncode == 0, p.stderr
    calls = w.calls()
    assert [f'{t}-{a}' for a, t in map(arm_task, calls)] == [x[:-1] for x in ORDER(3)]
    assert [r['run'] for r in w.runs()] == ORDER(3)
    r = w.report_argv()
    assert r is not None
    assert (opt(r, '--runs'), opt(r, '--supports'), opt(r, '--protocol'), opt(r, '--date'), opt(r, '--out')) == (
        str(w.work / 'runs.jsonl'), 'ent', PROTO, '2026-12-01', str(w.out))


def test_claude_command_line(tmp_path):
    w = W(tmp_path); assert w.run().returncode == 0
    for c in w.calls():
        a = c['argv']; _, task = arm_task(c)
        assert opt(a, '-p') == TASKS[task]['prompt']
        assert opt(a, '--model') == 'haiku' and opt(a, '--output-format') == 'stream-json'
        assert {'--verbose', '--no-session-persistence', '--strict-mcp-config'} <= set(a)
        assert opt(a, '--permission-mode') == 'acceptEdits' and 'Bash' in opt(a, '--allowedTools')
        assert c['stdin_tty'] is False


def test_model_and_n_options(tmp_path):
    w = W(tmp_path); p = w.run(argv=w.argv('--model', 'sonnet', n='4'))
    assert p.returncode == 0, p.stderr
    calls = w.calls(); assert len(calls) == 16 and {opt(c['argv'], '--model') for c in calls} == {'sonnet'}


def test_default_n_is_5(tmp_path):
    w = W(tmp_path); p = w.run(argv=w.argv(n=None))
    assert p.returncode == 0, p.stderr
    assert len(w.calls()) == 20 and [r['run'] for r in w.runs()] == ORDER(5)


def test_setup_and_note_passed_to_report(tmp_path):
    w = W(tmp_path); assert w.run('--setup', 'my setup', '--note', 'my note').returncode == 0
    r = w.report_argv(); assert (opt(r, '--setup'), opt(r, '--note')) == ('my setup', 'my note')


def test_report_exit_code_passed_through(tmp_path):
    w = W(tmp_path); assert w.run(REPORT_RC='1').returncode == 1


# ---- the one variable ----
def test_only_arm_b_gets_registry_and_pointer(tmp_path):
    w = W(tmp_path); assert w.run().returncode == 0
    base = tree(FIX / 'project'); claude_md = (FIX / 'project' / 'CLAUDE.md').read_text()
    reg = (FIX / 'registry' / 'SCRIPTS.md').read_text(); pointer = (FIX / 'registry' / 'pointer.md').read_text().strip()
    for c in w.calls():
        arm, _ = arm_task(c)
        files = {k: v for k, v in c['files'].items() if k not in ('SCRIPTS.md', 'CLAUDE.md')}
        assert files == {k: v for k, v in base.items() if k != 'CLAUDE.md'}  # fresh copy, nothing else differs
        if arm == 'a':
            assert c['scripts_md'] is None and c['claude_md'] == claude_md
        else:
            assert c['scripts_md'] == reg
            assert c['claude_md'].rstrip('\n').split('\n') == claude_md.rstrip('\n').split('\n') + [pointer]


def test_runs_jsonl_records(tmp_path):
    w = W(tmp_path); assert w.run().returncode == 0
    recs = w.runs()
    for r in recs:
        assert set(r) >= {'run', 'task', 'arm', 'i', 'raw', 'out', 'tree_sha256', 'prompt_sha256', 'registry_lines',
                          'pointer', 'rc'}
        assert r['run'] == f"{r['task']}-{r['arm']}{r['i']}" and r['rc'] == 0
        assert r['prompt_sha256'] == hashlib.sha256(TASKS[r['task']]['prompt'].encode()).hexdigest()
        assert (r['registry_lines'], r['pointer']) == ((16, True) if r['arm'] == 'b' else (0, False))
        assert re.fullmatch(r'[0-9a-f]{64}', r['tree_sha256'])
        raw = (w.work / r['raw']).read_text().splitlines()
        assert not os.path.isabs(r['raw']) and json.loads(raw[1])['subtype'] == 'init' and json.loads(raw[-1])['type'] == 'result'
    for task in ('target', 'control'):
        assert len({(r['tree_sha256'], r['prompt_sha256']) for r in recs if r['task'] == task}) == 1
    expected = (FIX / 'expected' / 'orders-all.csv').read_bytes()
    b1 = next(r for r in recs if r['run'] == 'target-b1')
    assert b1['out'] and (w.work / b1['out']).read_bytes() == expected
    c1 = next(r for r in recs if r['run'] == 'control-a1')
    assert (w.work / c1['out']).read_text().startswith('| sku | name | qty |')


def test_fresh_temp_copy_per_run_cleaned_up(tmp_path):
    w = W(tmp_path); before = tree(FIX); assert w.run().returncode == 0
    calls = w.calls(); cwds = [c['cwd'] for c in calls]
    assert len(set(cwds)) == len(cwds)
    for c in calls:
        rel = Path(c['cwd']).relative_to(w.tmp)
        assert any(part.startswith('regab-') for part in rel.parts)
        assert not any(k.startswith('out') or k == 'merge_orders.py' for k in c['files'])
    assert w.leftovers() == [] and tree(FIX) == before
    assert tree(w.kb / 'protocols' / 'fixtures' / PROTO) == before


# ---- pre-checks: exit 2 before any claude call ----
def _pre(w, p, msg):
    assert p.returncode == 2, (p.returncode, p.stderr)
    assert any(l.startswith('FAIL') and msg in l for l in p.stderr.splitlines()), p.stderr
    assert w.report_argv() is None and (not w.work.exists() or [p.name for p in w.work.iterdir()] in ([], ['old.txt']))


def test_pre_no_such_entry(tmp_path):
    w = W(tmp_path); _pre(w, w.run(argv=w.argv(supports='nope')), 'no such entry')


def test_pre_no_such_protocol(tmp_path):
    w = W(tmp_path); a = w.argv(); a[a.index(PROTO)] = 'nope'; _pre(w, w.run(argv=a), 'no such protocol')


def test_pre_no_fixture(tmp_path):
    w = W(tmp_path); shutil.rmtree(w.kb / 'protocols' / 'fixtures'); _pre(w, w.run(), 'no fixture')


def test_pre_bad_date(tmp_path):
    w = W(tmp_path); a = w.argv(); a[a.index('2026-12-01')] = '01.12.2026'; _pre(w, w.run(argv=a), 'date')


def test_pre_out_missing(tmp_path):
    w = W(tmp_path); _pre(w, w.run(argv=w.argv(out=False)), '--out')


def test_pre_n_below_3(tmp_path):
    w = W(tmp_path); _pre(w, w.run(argv=w.argv(n='2')), 'n=2 < 3')


def test_pre_work_not_empty(tmp_path):
    w = W(tmp_path); w.work.mkdir(); (w.work / 'old.txt').write_text('x'); _pre(w, w.run(), 'work dir not empty')


def test_pre_claude_bin_not_executable(tmp_path):
    w = W(tmp_path); _pre(w, w.run(CLAUDE_BIN=str(w.root / 'nope')), 'CLAUDE_BIN')


def test_pre_no_claude_anywhere(tmp_path):
    w = W(tmp_path); _pre(w, w.run(CLAUDE_BIN=None, PATH='/usr/bin:/bin'), 'CLAUDE_BIN')


def test_claude_from_path_when_claude_bin_unset(tmp_path):
    w = W(tmp_path); shutil.copy(w.fake, w.pathdir / 'claude')
    p = w.run(CLAUDE_BIN=None); assert p.returncode == 0, p.stderr; assert len(w.calls()) == 12


def test_pre_instruction_file_above_temp_dir(tmp_path):
    w = W(tmp_path); t = w.root / 'inst' / 'tmp'; t.mkdir(parents=True); (w.root / 'inst' / 'CLAUDE.md').write_text('x')
    _pre(w, w.run(TMPDIR=str(t)), 'instruction file above temp dir')


# ---- failures during the run: stop, clean up, no report ----
def _stopped(w, p, msg, n_calls):
    assert p.returncode == 1, (p.returncode, p.stderr)
    assert any(l.startswith('FAIL') and msg in l for l in p.stderr.splitlines()), p.stderr
    assert len(w.calls()) == n_calls and w.report_argv() is None and w.leftovers() == []


def test_claude_error_stops_run(tmp_path):
    w = W(tmp_path); w.mode('fail'); _stopped(w, w.run(), 'claude exited 3 in run target-a1', 1)


def test_claude_error_mid_run_names_the_run(tmp_path):
    w = W(tmp_path); w.mode('fail-control'); _stopped(w, w.run(), 'claude exited 3 in run control-a1', 3)


def test_silent_run_stops(tmp_path):
    w = W(tmp_path); w.mode('silent'); _stopped(w, w.run(), 'no output from run target-a1', 0)


def _gone(w, wait=5):
    for _ in range(wait * 10):
        if not running(w):
            return True
        time.sleep(0.1)
    return False


def test_timeout_kills_everything(tmp_path):
    w = W(tmp_path); w.mode('hang')
    _stopped(w, w.run(REGAB_TIMEOUT='2', timeout=60), 'timeout after 2s in run target-a1', 1)
    assert _gone(w), running(w)


def _signal(tmp_path, sig, code):
    w = W(tmp_path); w.mode('hang')
    proc = subprocess.Popen(w.cmd(w.argv()), cwd=w.root, env=w.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        for _ in range(200):
            started = any('time.sleep' in line for line in running(w))
            if started or proc.poll() is not None:
                break
            time.sleep(0.1)
        assert started, ('fake claude did not start', proc.poll())
        proc.send_signal(sig)
        out, err = proc.communicate(timeout=30)
        assert proc.returncode == code, (proc.returncode, err)
        assert _gone(w) and w.leftovers() == [] and w.report_argv() is None
    finally:
        if proc.poll() is None:
            proc.kill(); proc.wait()


def test_sigterm_kills_everything_and_cleans_up(tmp_path):
    _signal(tmp_path, signal.SIGTERM, 143)


def test_sigint_kills_everything_and_cleans_up(tmp_path):
    _signal(tmp_path, signal.SIGINT, 130)


# ---- the jail ----
def test_agent_cannot_leave_its_copy(tmp_path):
    hits = []

    class Local(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            hits.append(self.path); self.send_response(200); self.end_headers()

        def log_message(self, *args):
            pass
    server = http.server.HTTPServer(('127.0.0.1', 0), Local)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    w = W(tmp_path); w.mode('escape', f'http://127.0.0.1:{server.server_port}/')
    with tempfile.TemporaryDirectory(dir=Path.home(), prefix='.regab-test-') as work:  # raw data must arrive there, see save()
        w.work = Path(work); p = w.run(MY_SECRET='x'); calls = w.calls()
    server.shutdown()
    assert p.returncode == 0 and len(calls) == 12, p.stderr
    for c in calls:
        assert 'done' not in c['escape'].values(), c['escape']
        assert 'MY_SECRET' not in c['env'] and c['home'] == [] and c['pids'] <= 4, c
    assert not hits and w.secret.read_text() == 'keep'


def test_pre_no_jail(tmp_path):
    w = W(tmp_path); _pre(w, w.run(PATH=str(w.pathdir)), 'bwrap and pasta not found')


def test_pre_no_login(tmp_path):
    w = W(tmp_path); _pre(w, w.run(CLAUDE_CODE_OAUTH_TOKEN=None), 'no login found')


# ---- end to end with the real report ----
def test_end_to_end_with_real_report(tmp_path):
    w = W(tmp_path, real_report=True); p = w.run()
    assert p.returncode == 0, p.stderr
    assert p.stderr.strip().splitlines()[-1] == f'written {w.out}'
    y = dict(re.findall(r'^(\w+): (.*)$', w.out.read_text(), re.M))
    assert (y['a_reuse'], y['b_reuse'], y['a_task_ok'], y['b_task_ok']) == ('[0, 0, 0]', '[1, 1, 1]', '[1, 1, 1]', '[1, 1, 1]')
    assert (y['a_runs'], y['b_runs'], y['a_driver'], y['b_driver']) == (
        '[42000, 42000, 42000]', '[24000, 24000, 24000]', '[0, 0, 0]', '[16, 16, 16]')
    assert (y['a_false_reuse'], y['b_false_reuse'], y['model']) == ('[0, 0, 0]', '[0, 0, 0]', 'claude-haiku-test')
    dst = w.kb / 'measurements' / 'ent'; dst.mkdir(parents=True); shutil.copy(w.out, dst / '2026-12-01-a.yaml')
    c = subprocess.run([sys.executable, '-I', str(w.tools / 'check_measurements.py'), str(w.kb)],
                       capture_output=True, text=True, timeout=60)
    assert c.returncode == 0 and c.stdout.startswith('ok '), c.stdout
