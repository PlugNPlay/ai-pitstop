"""Tests for ab_ctx_run.py: characterization against ab_ctx_run.sh (if still there) + unit tests.
`claude` and `tmux` are fakes; PATH holds only the fakes plus a few symlinked system tools, so the real claude is unreachable."""
import importlib.util, os, re, runpy, shutil, signal, subprocess, sys
from pathlib import Path
import pytest

HERE = Path(__file__).resolve().parent.parent
NEW, OLD = HERE / 'ab_ctx_run.py', HERE / 'ab_ctx_run.sh'


def load():
    spec = importlib.util.spec_from_file_location('ab_ctx_run', NEW)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod


def exe(p, text):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text); p.chmod(0o755)


TMUX = r'''#!/usr/bin/env python3
import sys, os, json, re
a = sys.argv[1:]; st = os.environ['FAKE_STATE']; mode = os.environ.get('FAKE_MODE', '')
open(st + '/tmux.log', 'a').write(' '.join(a) + '\n')
sf = st + '/sessions.json'
s = json.load(open(sf)) if os.path.exists(sf) else {}
def save(): json.dump(s, open(sf, 'w'))
def turn(info, n):
    os.makedirs(os.path.dirname(info['file']), exist_ok=True)
    msg = {'id': f'm{n}', 'usage': {}, 'stop_reason': 'end_turn'}
    with open(info['file'], 'a') as f:
        f.write('not json\n' + json.dumps({'type': 'user'}) + '\n' + (json.dumps({'type': 'assistant', 'message': msg}) + '\n') * 2)
if mode == 'fail-' + a[0]: sys.exit(7)
if a[0] == 'new-session':
    name, cwd, uid = a[a.index('-s') + 1], a[a.index('-c') + 1], a[a.index('--session-id') + 1]
    slug = re.sub('[^A-Za-z0-9]', '-', cwd) if mode != 'otherdir' else 'elsewhere'
    s[name] = {'file': f"{os.environ['HOME']}/.claude/projects/{slug}/{uid}.jsonl"}
    if mode not in ('silent', 'trust'): turn(s[name], 1)
    save()
elif a[0] == 'send-keys' and a[-1] == 'Enter':
    if mode != 'noturn2': turn(s[a[2]], 2)
elif a[0] == 'capture-pane': print('Do you TRUST this folder?' if mode == 'trust' else 'pane')
elif a[0] == 'ls': print('\n'.join(list(s) + ['other', 'abctx-a1-1']))
elif a[0] == 'kill-session': s.pop(a[2], None); save()
'''
CLAUDE = '''#!/bin/sh
echo "$PWD $*" >> "$FAKE_STATE/claude.log"
[ "$FAKE_MODE" = mcpfail ] && exit 1
printf 'x: a - \\342\\234\\224 Connected\\ny: b - \\342\\234\\227\\nz: c - \\342\\234\\224 Connected\\n'
'''
REPORT = '''import sys, os
print('REPORT', ' '.join(sys.argv[1:])); print('report-err', file=sys.stderr)
sys.exit(int(os.environ.get('REPORT_RC', '0')))
'''
TOOLS = ('bash', 'env', 'python3', 'realpath', 'seq', 'sed', 'grep', 'ls', 'head', 'dirname', 'xargs')


class World:
    def __init__(self, root):
        root.mkdir(); self.root = root; self.home = root / 'home'; self.state = root / 'state'
        self.kb = root / 'kb'; self.tools = self.kb / 'tools'; self.W = root / 'work ü.d'
        self.fake = root / 'fake'; self.sys = root / 'sys'
        for d in (self.home, self.state, self.tools, self.W, self.sys):
            d.mkdir(parents=True)
        (self.kb / 'entries/prov').mkdir(parents=True); (self.kb / 'entries/prov/ent.md').write_text('e')
        (self.kb / 'protocols').mkdir(); (self.kb / 'protocols/proto.md').write_text('p')
        (self.tools / 'ab_ctx_report.py').write_text(REPORT)
        for t in TOOLS:
            (self.sys / t).symlink_to(shutil.which(t, path='/usr/bin:/bin'))
        exe(self.sys / 'sleep', '#!/bin/sh\nexit 0\n')
        exe(self.fake / 'tmux', TMUX); exe(self.fake / 'claude', CLAUDE)
        for f in ('A.json', 'B.json'):
            (root / f).write_text('{}')
        self.env = {'HOME': str(self.home), 'FAKE_STATE': str(self.state), 'PATH': f'{self.fake}:{self.sys}',
                    'LANG': 'en_US.UTF-8'}

    def args(self, *mid, rep=None):
        rep = ['--supports', 'ent', '--protocol', 'proto', '--out', 'o.yml'] if rep is None else rep
        return [str(self.root / 'A.json'), str(self.root / 'B.json'), str(self.W), *mid, '--', *rep]

    def read(self, name):
        p = self.state / name; return p.read_text() if p.exists() else ''


@pytest.fixture
def w(tmp_path, monkeypatch):
    w = World(tmp_path / 'w')
    for k, v in w.env.items():
        monkeypatch.setenv(k, v)
    monkeypatch.delenv('FAKE_MODE', raising=False); monkeypatch.delenv('REPORT_RC', raising=False)
    monkeypatch.chdir(w.root)
    assert shutil.which('claude') == str(w.fake / 'claude')
    return w


def run(w, capfd, monkeypatch, argv):
    m = load(); monkeypatch.setattr(m.time, 'sleep', lambda s: None)
    rc = m.main(argv, here=str(w.tools)); o = capfd.readouterr(); return rc, o.out, o.err


def test_full_run(w, capfd, monkeypatch):
    rc, out, err = run(w, capfd, monkeypatch, w.args('2', 'opus'))
    assert rc == 0
    files = re.findall(r'/\S[^\n]*?\.jsonl', (w.W / 'ab-runs.txt').read_text())
    assert len(files) == 4
    assert out.startswith('REPORT --a ') and out.endswith(
        '--mcp-connected 2 --supports ent --protocol proto --out o.yml\n')
    assert err.startswith('connected MCP servers: 2\nrun a1 done\nrun b1 done\nrun a2 done\nrun b2 done\n')
    runs = (w.W / 'ab-runs.txt').read_text().splitlines()
    assert [r.split()[0] for r in runs] == ['a1', 'b1', 'a2', 'b2'] and str(w.root / 'B.json') in runs[1]
    log = w.read('tmux.log')
    assert f'-x 200 -y 50 -c {w.W} claude --model opus --settings {w.root}/A.json --session-id ' in log
    assert f'send-keys -t abctx-a1-{os.getpid()} -l Reply only with: OK\n' in log
    assert w.read('claude.log') == f'{w.W} mcp list\n'


def test_defaults_n3_haiku_and_transcript_elsewhere(w, capfd, monkeypatch):
    monkeypatch.setenv('FAKE_MODE', 'otherdir')
    rc, out, err = run(w, capfd, monkeypatch, w.args())
    assert rc == 0 and err.count(' done') == 6 and '--model haiku' in w.read('tmux.log') and '/elsewhere/' in out


def test_report_exit_code(w, capfd, monkeypatch):
    monkeypatch.setenv('REPORT_RC', '1'); assert run(w, capfd, monkeypatch, w.args('1'))[0] == 1


@pytest.mark.parametrize('mode,msg', [('trust', 'FAIL trust dialog in '),
                                      ('silent', 'FAIL timeout waiting for turn 1 '),
                                      ('noturn2', 'FAIL timeout waiting for turn 2 ')])
def test_blocked_run_cleans_up(w, capfd, monkeypatch, mode, msg):
    monkeypatch.setenv('FAKE_MODE', mode)
    rc, out, err = run(w, capfd, monkeypatch, w.args('1'))
    assert (rc, out) == (1, '') and msg in err
    assert f'kill-session -t abctx-a1-{os.getpid()}\n' in w.read('tmux.log')
    assert 'kill-session -t other' not in w.read('tmux.log')


@pytest.mark.parametrize('cmd', ['new-session', 'send-keys', 'kill-session'])
def test_tmux_failure(w, capfd, monkeypatch, cmd):
    monkeypatch.setenv('FAKE_MODE', 'fail-' + cmd); assert run(w, capfd, monkeypatch, w.args('1'))[0] == 7


def test_n_zero(w, capfd, monkeypatch):
    rc, out, _ = run(w, capfd, monkeypatch, w.args('0'))
    assert rc == 0 and out.startswith('REPORT --a --b --mcp-connected 2')


def test_without_separator_and_empty_arg(w, capfd, monkeypatch):
    a = w.args()[:3] + ['1', '', '--supports', 'ent', '--protocol', 'proto', '--out', 'o']
    rc, out, _ = run(w, capfd, monkeypatch, a)
    assert rc == 0 and '--mcp-connected 2  --supports' in out


@pytest.mark.parametrize('rep,msg', [
    (['--supports', 'nope', '--protocol', 'proto', '--out', 'o'], "FAIL no such entry: 'nope'"),
    (['--protocol', 'proto', '--out', 'o'], "FAIL no such entry: ''"),
    (['--supports', 'ent', '--protocol', 'nope', '--out', 'o'], "FAIL no such protocol: 'nope'"),
    (['--supports', 'ent', '--protocol', 'proto'], 'FAIL --out FILE missing'),
    (['--supports', 'ent', '--protocol', 'proto', '--out'], 'FAIL --out FILE missing')])
def test_precondition(w, capfd, monkeypatch, rep, msg):
    rc, _, err = run(w, capfd, monkeypatch, w.args(rep=rep))
    assert rc == 2 and msg in err and w.read('tmux.log') == '' and w.read('claude.log') == ''


def test_no_entries_dir(w, capfd, monkeypatch):
    shutil.rmtree(w.kb / 'entries'); assert run(w, capfd, monkeypatch, w.args())[0] == 2


@pytest.mark.parametrize('tool', ['tmux', 'claude'])
def test_tool_missing(w, capfd, monkeypatch, tool):
    (w.fake / tool).unlink()
    rc, _, err = run(w, capfd, monkeypatch, w.args()); assert rc == 2 and f'FAIL {tool} not installed' in err


@pytest.mark.parametrize('n', [0, 1, 2])
def test_missing_positional(w, capfd, monkeypatch, n):
    rc, _, err = run(w, capfd, monkeypatch, w.args()[:n])
    assert rc == 1 and f'${n+1}: unbound variable' in err


def test_bad_path(w, capfd, monkeypatch):
    assert run(w, capfd, monkeypatch, ['/no/such/dir/A', 'B', 'W'])[0] == 1


def test_workdir_missing(w, capfd, monkeypatch):
    a = w.args(); a[2] = str(w.root / 'nodir')
    rc, _, err = run(w, capfd, monkeypatch, a)
    assert rc == 1 and 'connected MCP servers: \n' in err and w.read('tmux.log') == 'ls -F #S\n'


def test_mcp_list_failure_counts_zero(w, capfd, monkeypatch):
    monkeypatch.setenv('FAKE_MODE', 'mcpfail')
    assert '--mcp-connected 0 ' in run(w, capfd, monkeypatch, w.args('1'))[1]


@pytest.mark.parametrize('content', [b'\xff\n', b'[1]\n'])
def test_turns_broken_transcript(tmp_path, content):
    p = tmp_path / 't'; p.write_bytes(content); m = load()
    assert m.turns(str(p)) == 0 and m.turns('') == 0 and m.turns(str(tmp_path / 'none')) == 0


def test_interrupt_cleans_up(w, capfd, monkeypatch):
    m = load()

    def boom(s): raise KeyboardInterrupt
    monkeypatch.setattr(m.time, 'sleep', boom)
    assert m.main(w.args('1'), here=str(w.tools)) == 130
    assert f'kill-session -t abctx-a1-{os.getpid()}\n' in w.read('tmux.log')


@pytest.mark.parametrize('sig', [signal.SIGTERM, signal.SIGHUP])
def test_signal_cleans_up_and_restores_handler(w, capfd, monkeypatch, sig):
    m = load(); before = signal.getsignal(sig)
    monkeypatch.setattr(m.time, 'sleep', lambda s: os.kill(os.getpid(), sig))
    assert m.main(w.args('1'), here=str(w.tools)) == 128 + sig
    assert f'kill-session -t abctx-a1-{os.getpid()}\n' in w.read('tmux.log') and signal.getsignal(sig) == before


def test_report_killed_by_signal(w, capfd, monkeypatch):
    (w.tools / 'ab_ctx_report.py').write_text('import os\nos.kill(os.getpid(), 9)\n')
    assert run(w, capfd, monkeypatch, w.args('1'))[0] == 137


def test_script_entry(w, capfd, monkeypatch):
    # default `here` = the real tools dir; stops at the missing --out/entry precondition before any tool runs
    monkeypatch.setattr(sys, 'argv', ['x', *w.args(rep=[])])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(NEW), run_name='__main__')
    assert e.value.code == 2 and w.read('claude.log') == ''


# ---- characterization ----
def normalise(s):
    s = re.sub(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', 'UUID', s)
    return re.sub(r'(abctx-[ab]\d+)-(?!1\b)\d+', r'\1-PID', s)


NOSLEEP = ('import runpy,sys,time; time.sleep=lambda s:None; sys.argv=sys.argv[1:]; '
           'runpy.run_path(sys.argv[0], run_name="__main__")')
OK = ['--supports', 'ent', '--protocol', 'proto', '--out', 'o']


@pytest.mark.skipif(not OLD.exists(), reason='old .sh removed')
@pytest.mark.parametrize('mode,mid,rep,rc_env', [
    ('', [], None, '0'), ('', ['2', 'opus'], None, '1'), ('', ['0'], None, '0'), ('', ['1', ''], None, '0'),
    ('', ['abc'], None, '0'), ('otherdir', ['1'], None, '0'), ('trust', ['1'], None, '0'),
    ('silent', ['1'], None, '0'), ('noturn2', ['1'], None, '0'), ('fail-new-session', ['1'], None, '0'),
    ('fail-send-keys', ['1'], None, '0'), ('fail-kill-session', ['1'], None, '0'), ('mcpfail', ['1'], None, '0'),
    ('', [], [], '0'), ('', [], ['--supports', 'ent', '--protocol', 'zz', '--out', 'o'], '0'), ('', [], OK[:4], '0'),
    ('nosep', ['1'], OK, '0'), ('nowork', ['1'], None, '0'), ('notmux', [], None, '0'), ('short', [], None, '0')])
def test_same_as_old(tmp_path, mode, mid, rep, rc_env):
    res = []
    for kind in ('sh', 'py'):
        w = World(tmp_path / 'c')
        shutil.copy(OLD, w.tools / 'ab_ctx_run.sh'); shutil.copy(NEW, w.tools / 'ab_ctx_run.py')
        a = w.args(*mid, rep=rep)
        if mode == 'nosep': a.remove('--')
        if mode == 'nowork': a[2] = str(w.root / 'nodir')
        if mode == 'notmux': (w.fake / 'tmux').unlink()
        if mode == 'short': a = a[:2]
        cmd = (['bash', str(w.tools / 'ab_ctx_run.sh')] if kind == 'sh'
               else [sys.executable, '-c', NOSLEEP, str(w.tools / 'ab_ctx_run.py')])
        p = subprocess.run(cmd + a, capture_output=True, text=True, cwd=w.root, timeout=120,
                           env=dict(w.env, FAKE_MODE=mode, REPORT_RC=rc_env))
        runs = w.W / 'ab-runs.txt'
        err = '' if mode in ('short', 'nowork') else p.stderr  # shell's own error wording differs
        res.append((p.returncode, normalise(p.stdout), normalise(err),
                    normalise(runs.read_text()) if runs.exists() else None,
                    normalise(w.read('tmux.log')), w.read('claude.log')))
        shutil.rmtree(w.root)
    assert res[0] == res[1]
