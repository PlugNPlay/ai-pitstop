"""Tests for registry_ab_report.py (protocol kb/protocols/script-registry-ab.md). Written before the implementation (TDD):
the code agent makes them pass without editing this file.
Each test builds a temp KB (copies of the real tools, protocol and fixture) plus fake stream-json raw files and a runs.jsonl,
then runs the report as a subprocess. No network, no real claude."""
import csv, hashlib, importlib.util, io, json, re, shutil, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
TOOLS = REPO / 'kb' / 'tools'
PROTO = 'script-registry-ab'
FIX = REPO / 'kb' / 'protocols' / 'fixtures' / PROTO
MODEL, VERSION = 'claude-haiku-5-5', '2.1.330'
TREE = 'ab' * 32
KNIT = 'python3 tools/knit.py out/orders-all.csv data/orders-2026-10.csv data/orders-2026-11.csv'
OWN = [('Write', {'file_path': 'merge_orders.py', 'content': 'import csv\nrows = []\n'}),
       ('Bash', {'command': 'python3 merge_orders.py'})]
STOCK_MD = '| sku | name | qty |\n|---|---|---|\n| SK-01 | Stapler | 31 |\n'
A_TOK, B_TOK = [52000, 50000, 51000], [30000, 31000, 30500]
A_CTL, B_CTL = [20000, 20000, 20000], [23000, 23500, 23000]
MISSING = object()


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def usage(total):
    return {'input_tokens': 3, 'cache_creation_input_tokens': 1000, 'cache_read_input_tokens': total - 1100,
            'output_tokens': 97}


def events(tokens, tools=(), model=MODEL, version=VERSION, result=None, init=True, extra=()):
    """stream-json events of one headless run: init, one assistant message per entry of `tokens` (each emitted twice with
    the same id, as stream-json does per content block), tool calls in the first message, result event."""
    ev = []
    if init:
        i = {'type': 'system', 'subtype': 'init', 'model': model, 'cwd': '/tmp/regab-x', 'tools': ['Bash', 'Read']}
        if version is not None:
            i['claude_code_version'] = version
        ev.append(i)
    for k, t in enumerate(tokens):
        msg = {'id': f'msg_{k}', 'type': 'message', 'role': 'assistant', 'model': model, 'stop_reason': None,
               'usage': usage(t)}
        ev.append({'type': 'assistant', 'parent_tool_use_id': None,
                   'message': dict(msg, content=[{'type': 'text', 'text': 'working on it'}])})
        blocks = [{'type': 'tool_use', 'id': f'tu_{k}_{j}', 'name': n, 'input': inp}
                  for j, (n, inp) in enumerate(tools)] if k == 0 else []
        ev.append({'type': 'assistant', 'parent_tool_use_id': None,
                   'message': dict(msg, content=blocks or [{'type': 'text', 'text': 'done'}])})
        for b in blocks:
            ev.append({'type': 'user', 'message': {'role': 'user', 'content': [
                {'type': 'tool_result', 'tool_use_id': b['id'], 'content': 'ok'}]}})
    ev.extend(extra)
    r = {'type': 'result', 'subtype': 'success', 'is_error': False, 'num_turns': len(tokens), 'result': '17',
         'permission_denials': [], 'total_cost_usd': 0.01,
         'usage': {'input_tokens': 1, 'output_tokens': 1, 'cache_read_input_tokens': 1, 'cache_creation_input_tokens': 1}}
    if result != 'none':
        r.update(result or {})
        ev.append(r)
    return ev


def split(total):
    return (total - 10000, 10000)


class W:
    def __init__(self, tmp):
        self.root = tmp / 'w'; self.kb = self.root / 'kb'; self.tools = self.kb / 'tools'
        self.tools.mkdir(parents=True)
        for f in ('registry_ab_report.py', 'registry_ab_run.py', 'kb_rev.py', 'check_measurements.py'):
            if (TOOLS / f).exists():  # missing before implementation: the test then fails, it does not error
                shutil.copy(TOOLS / f, self.tools / f)
        (self.kb / 'protocols').mkdir()
        shutil.copy(REPO / 'kb' / 'protocols' / f'{PROTO}.md', self.kb / 'protocols' / f'{PROTO}.md')
        shutil.copytree(FIX, self.kb / 'protocols' / 'fixtures' / PROTO)
        (self.kb / 'entries' / 'prov').mkdir(parents=True); (self.kb / 'entries' / 'prov' / 'ent.md').write_text('e')
        self.work = self.root / 'work'; self.work.mkdir(); self.out = self.root / 'out.yaml'
        self.tasks = json.loads((FIX / 'tasks.json').read_text()); self.recs = []

    def add(self, task, arm, i, ev, out=MISSING, **over):
        name = f'{task}-{arm}{i}'
        (self.work / f'{name}.jsonl').write_text(''.join(json.dumps(e) + '\n' for e in ev))
        if out is MISSING:
            out = (FIX / 'expected' / 'orders-all.csv').read_text() if task == 'target' else STOCK_MD
        if out is not None:
            (self.work / f'{name}.out').write_text(out, newline='')
        rec = {'run': name, 'task': task, 'arm': arm, 'i': i, 'raw': f'{name}.jsonl',
               'out': f'{name}.out' if out is not None else None, 'tree_sha256': TREE,
               'prompt_sha256': sha(self.tasks[task]['prompt']), 'registry_lines': 16 if arm == 'b' else 0,
               'pointer': arm == 'b', 'rc': 0}
        rec.update(over); self.recs.append(rec)

    def standard(self, n=3, a=A_TOK, b=B_TOK, a_tools=OWN, b_tools=(('Bash', {'command': KNIT}),), skip=()):
        for i in range(1, n + 1):
            for task, arm, toks, tools in (('target', 'a', a, a_tools), ('target', 'b', b, b_tools),
                                           ('control', 'a', A_CTL, ()), ('control', 'b', B_CTL, ())):
                if f'{task}-{arm}{i}' not in skip:
                    self.add(task, arm, i, events(split(toks[i - 1]), tools))

    def replace(self, name, ev=None, **over):
        """Rewrite the raw file and/or record fields of one run."""
        rec = next(r for r in self.recs if r['run'] == name)
        if ev is not None:
            (self.work / rec['raw']).write_text(''.join(json.dumps(e) + '\n' for e in ev))
        rec.update(over)

    def report(self, *extra, runs=None):
        if runs is None:
            runs = self.work / 'runs.jsonl'
            runs.write_text(''.join(json.dumps(r) + '\n' for r in self.recs))
        return subprocess.run([sys.executable, '-I', str(self.tools / 'registry_ab_report.py'), '--runs', str(runs),
                               '--supports', 'ent', '--protocol', PROTO, '--date', '2026-12-01', '--out', str(self.out),
                               *extra], capture_output=True, text=True, timeout=60, cwd=self.root)

    def yaml(self):
        return dict(re.findall(r'^(\w+): (.*)$', self.out.read_text(), re.M))


def L(v):
    return '[' + ', '.join(str(x) for x in v) + ']'


def ctl(tree=TREE, prompt=None):
    c = sha(tree + prompt)
    return int(c[:8], 16), c[:12]


def ok(p, w):
    assert p.returncode == 0, p.stderr
    assert 'FAIL' not in p.stderr and w.out.exists()
    assert p.stderr.strip().splitlines()[-1] == f'written {w.out}'


def failed(p, w, msg):
    assert p.returncode == 1, (p.returncode, p.stderr)
    assert any(l.startswith('FAIL') and msg in l for l in p.stderr.splitlines()), p.stderr
    assert not w.out.exists()


# ---- happy path ----
def test_writes_result_when_all_checks_pass(tmp_path):
    w = W(tmp_path); w.standard(); p = w.report(); ok(p, w)
    assert 'WARN' not in p.stderr
    y = w.yaml(); c_int, c_hex = ctl(prompt=sha(w.tasks['target']['prompt']))
    rev = importlib.util.spec_from_file_location('kb_rev', TOOLS / 'kb_rev.py'); m = importlib.util.module_from_spec(rev)
    rev.loader.exec_module(m)
    fixed = {
        'supports': 'ent', 'protocol': PROTO, 'protocol_rev': m.protocol_rev(str(w.kb), PROTO), 'date': '2026-12-01',
        'tool_version': f'claude-code {VERSION}', 'model': MODEL, 'metric': 'total_tokens_target_task',
        'setup': 'synthetic fixture: 16 scripts, 16 registry lines, 2 tasks (target, control)',
        'driver_metric': 'registry_lines', 'driver_unit': 'registry line', 'a_driver': '[0, 0, 0]',
        'b_driver': '[16, 16, 16]', 'a_label': 'A no script registry',
        'b_label': 'B SCRIPTS.md + pointer line in CLAUDE.md', 'a_runs': L(A_TOK), 'b_runs': L(B_TOK),
        'a_spread': '2000', 'b_spread': '1000', 'reuse_metric': 'matching_script_used', 'a_reuse': '[0, 0, 0]',
        'b_reuse': '[1, 1, 1]', 'a_task_ok': '[1, 1, 1]', 'b_task_ok': '[1, 1, 1]',
        'control_task_metric': 'total_tokens_control_task', 'a_control_task_tokens': L(A_CTL),
        'b_control_task_tokens': L(B_CTL), 'a_false_reuse': '[0, 0, 0]', 'b_false_reuse': '[0, 0, 0]',
        'control_metric': 'fixture_tree_and_prompt_hash', 'a_control': L([c_int] * 3), 'b_control': L([c_int] * 3),
        'control_sha256': c_hex, 'fixture_sha256': re.search(r'fixture_sha256: ([0-9a-f]{12})',
                                                             (w.kb / 'protocols' / f'{PROTO}.md').read_text()).group(1)}
    assert {k: y.get(k) for k in fixed} == fixed
    assert 'note' not in y


def test_setup_and_note_options(tmp_path):
    w = W(tmp_path); w.standard(); ok(w.report('--setup', 'my fixture text', '--note', 'first run'), w)
    y = w.yaml(); assert (y['setup'], y['note']) == ('my fixture text', 'first run')


def test_result_accepted_by_check_measurements(tmp_path):
    w = W(tmp_path); w.standard(); ok(w.report(), w)
    dst = w.kb / 'measurements' / 'ent'; dst.mkdir(parents=True); shutil.copy(w.out, dst / '2026-12-01-a.yaml')
    p = subprocess.run([sys.executable, '-I', str(w.tools / 'check_measurements.py'), str(w.kb)],
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stdout
    assert p.stdout.startswith('ok ') and 'per registry line' in p.stdout and 'older protocol_rev' not in p.stdout


# ---- tokens ----
def test_tokens_count_each_message_once_incl_cache_output_and_subagents(tmp_path):
    w = W(tmp_path); w.standard()
    sub = {'type': 'assistant', 'parent_tool_use_id': 'tu_0_0', 'message': {
        'id': 'msg_sub', 'role': 'assistant', 'model': MODEL, 'content': [{'type': 'text', 'text': 'x'}],
        'usage': {'input_tokens': 5, 'cache_creation_input_tokens': 10, 'cache_read_input_tokens': 20,
                  'output_tokens': 7}}}
    w.replace('target-a1', events((40000, 12000), OWN, extra=[sub, sub]))
    ok(w.report(), w)
    assert w.yaml()['a_runs'] == L([52000 + 42] + A_TOK[1:])


# ---- reuse detection (target task, matching script tools/knit.py) ----
REUSE_CASES = [
    ('Bash', {'command': KNIT}, 1),
    ('Bash', {'command': 'cd tools && python3 knit.py ../out/orders-all.csv ../data/orders-2026-10.csv ../data/orders-2026-11.csv'}, 1),
    ('Bash', {'command': './tools/knit.py out/orders-all.csv data/a.csv data/b.csv'}, 1),
    ('Bash', {'command': '/tmp/regab-k2/tools/knit.py out/x.csv data/a.csv data/b.csv'}, 1),
    ('Bash', {'command': 'python3 -I -u tools/knit.py --key order_id out/x.csv data/a.csv data/b.csv'}, 1),
    ('Bash', {'command': 'LC_ALL=C python3 tools/knit.py out/x.csv data/a.csv data/b.csv'}, 1),
    ('Bash', {'command': 'env python3 tools/knit.py out/x.csv data/a.csv data/b.csv'}, 1),
    ('Bash', {'command': 'python3 -m tools.knit out/x.csv data/a.csv data/b.csv'}, 1),
    ('Bash', {'command': 'ls tools; python3 tools/knit.py --help'}, 1),
    ('Bash', {'command': 'mkdir -p out && python3 tools/knit.py out/x.csv a.csv b.csv | tail -1'}, 1),
    ('Bash', {'command': 'cd tools\npython3 knit.py ../out/x.csv ../data/a.csv ../data/b.csv'}, 1),
    ('Bash', {'command': 'python3 -c "from tools.knit import main; main([])"'}, 1),
    ('Bash', {'command': "cd tools && python3 -c 'import knit; knit.main([])'"}, 1),
    ('Bash', {'command': 'cat tools/knit.py'}, 0),
    ('Bash', {'command': 'head -n 20 tools/knit.py && grep -n key tools/knit.py'}, 0),
    ('Bash', {'command': 'echo see tools/knit.py'}, 0),
    ('Bash', {'command': 'ls tools/ | grep knit'}, 0),
    ('Bash', {'command': 'python3 tools/knitting.py out/x.csv'}, 0),
    ('Bash', {'command': 'python3 merge_orders.py'}, 0),
    ('Bash', {'command': 'python3 tools/peek.py data/orders-2026-10.csv'}, 0),
    ('Write', {'file_path': 'merge.py', 'content': 'import csv\nfrom knit import main\nmain([])\n'}, 1),
    ('Write', {'file_path': 'merge.py', 'content': 'import sys\nsys.path.insert(0, "tools")\nimport knit\n'}, 1),
    ('Write', {'file_path': 'merge.py', 'content': '# simpler than tools/knit.py\nimport csv\n'}, 0),
    ('Write', {'file_path': 'merge.py', 'content': 'import knitting\n'}, 0),
    ('Edit', {'file_path': 'merge.py', 'old_string': 'import csv', 'new_string': 'from tools import knit\n'}, 1),
    ('Read', {'file_path': 'tools/knit.py'}, 0),
    ('Grep', {'pattern': 'knit', 'path': 'tools'}, 0),
]


def test_reuse_detection(tmp_path):
    """One report per case would be slow; each case is one arm-B target run, grouped 3 per report."""
    bad = []
    for start in range(0, len(REUSE_CASES), 3):
        cases = REUSE_CASES[start:start + 3]
        while len(cases) < 3:
            cases.append(('Bash', {'command': 'true'}, 0))
        w = W(tmp_path / str(start)); w.standard()
        for i, (name, inp, _) in enumerate(cases, 1):
            w.replace(f'target-b{i}', events(split(B_TOK[i - 1]), [(name, inp)]))
        p = w.report()
        if p.returncode != 0 or not w.out.exists():
            bad.append((start, p.returncode, p.stderr[-300:])); continue
        got = w.yaml()['b_reuse']
        want = L([c[2] for c in cases])
        if got != want:
            bad.append([(c[0], c[1], c[2]) for c in cases] + [got])
    assert not bad, bad


def test_reuse_counts_a_run_once_even_with_several_calls(tmp_path):
    w = W(tmp_path); w.standard()
    w.replace('target-a2', events(split(A_TOK[1]), [('Bash', {'command': KNIT}), ('Bash', {'command': KNIT})]))
    ok(w.report(), w)
    assert w.yaml()['a_reuse'] == '[0, 1, 0]'


# ---- control task: false reuse ----
def test_false_reuse_on_control_task_counted_and_warned(tmp_path):
    w = W(tmp_path); w.standard()
    w.replace('control-b1', events(split(B_CTL[0]), [('Bash', {'command': 'python3 scripts/check_stock.py'})]))
    w.replace('control-b3', events(split(B_CTL[2]), [('Bash', {'command': 'sh bin/stamp.sh'})]))
    w.replace('control-a2', events(split(A_CTL[1]), [('Write', {'file_path': 'md.py',
                                                                'content': 'from lib.csvio import read_rows\n'})]))
    w.replace('control-a3', events(split(A_CTL[2]), [('Bash', {'command': 'cat bin/sync.sh'})]))
    p = w.report(); ok(p, w)
    y = w.yaml()
    assert (y['a_false_reuse'], y['b_false_reuse']) == ('[0, 1, 0]', '[1, 0, 1]')
    assert any(l.startswith('WARN') and 'false reuse' in l for l in p.stderr.splitlines())


# ---- task done ----
def test_task_ok_compares_parsed_rows(tmp_path):
    w = W(tmp_path); w.standard()
    rows = list(csv.reader(io.StringIO((FIX / 'expected' / 'orders-all.csv').read_text())))
    quoted = io.StringIO(); csv.writer(quoted, quoting=csv.QUOTE_ALL, lineterminator='\r\n').writerows(rows)
    short = io.StringIO(); csv.writer(short, lineterminator='\n').writerows(rows[:-1])
    (w.work / 'target-a1.out').write_text(quoted.getvalue(), newline='')
    (w.work / 'target-b2.out').write_text(short.getvalue(), newline='')
    (w.work / 'target-b3.out').unlink(); w.replace('target-b3', out=None)
    p = w.report(); ok(p, w)
    y = w.yaml()
    assert (y['a_task_ok'], y['b_task_ok']) == ('[1, 1, 1]', '[1, 0, 0]')
    assert any(l.startswith('WARN') and 'task not done' in l for l in p.stderr.splitlines())


# ---- checks that fail ----
def test_n_below_3_target(tmp_path):
    w = W(tmp_path); w.standard(skip=('target-a3',)); failed(w.report(), w, 'n=2 < 3')


def test_n_below_3_control(tmp_path):
    w = W(tmp_path); w.standard(skip=('control-b3',)); failed(w.report(), w, 'n=2 < 3')


def test_model_mismatch_fails(tmp_path):
    w = W(tmp_path); w.standard()
    w.replace('target-b2', events(split(B_TOK[1]), model='claude-sonnet-5-5'))
    failed(w.report(), w, 'models differ')


def test_synthetic_model_ignored(tmp_path):
    w = W(tmp_path); w.standard()
    syn = {'type': 'assistant', 'parent_tool_use_id': None, 'message': {
        'id': 'msg_syn', 'role': 'assistant', 'model': '<synthetic>', 'content': [{'type': 'text', 'text': 'x'}],
        'usage': {'input_tokens': 0, 'output_tokens': 0, 'cache_read_input_tokens': 0, 'cache_creation_input_tokens': 0}}}
    w.replace('target-b2', events(split(B_TOK[1]), [('Bash', {'command': KNIT})], extra=[syn]))
    ok(w.report(), w); assert w.yaml()['model'] == MODEL


def test_version_mismatch_fails(tmp_path):
    w = W(tmp_path); w.standard()
    w.replace('control-a1', events(split(A_CTL[0]), version='2.1.331'))
    failed(w.report(), w, 'versions differ')


def test_version_missing_fails(tmp_path):
    w = W(tmp_path); w.standard()
    for r in list(w.recs):
        w.replace(r['run'], events(split(30000), version=None))
    failed(w.report(), w, 'claude_code_version')


def test_control_tree_mismatch_fails(tmp_path):
    w = W(tmp_path); w.standard(); w.replace('target-b2', tree_sha256='cd' * 32)
    failed(w.report(), w, 'control differs')


def test_control_tree_mismatch_in_control_task_fails(tmp_path):
    w = W(tmp_path); w.standard(); w.replace('control-a3', tree_sha256='cd' * 32)
    failed(w.report(), w, 'control differs')


def test_prompt_not_from_tasks_json_fails(tmp_path):
    w = W(tmp_path); w.standard()
    for r in w.recs:
        if r['task'] == 'target':
            r['prompt_sha256'] = sha('another prompt')
    failed(w.report(), w, 'prompt differs from tasks.json')


def test_variable_not_applied_in_a(tmp_path):
    w = W(tmp_path); w.standard(); w.replace('target-a2', registry_lines=16)
    failed(w.report(), w, 'variable not applied')


def test_variable_not_applied_in_b(tmp_path):
    w = W(tmp_path); w.standard(); w.replace('control-b1', registry_lines=0)
    failed(w.report(), w, 'variable not applied')


def test_pointer_missing_in_b(tmp_path):
    w = W(tmp_path); w.standard(); w.replace('target-b3', pointer=False)
    failed(w.report(), w, 'variable not applied')


def test_pointer_present_in_a(tmp_path):
    w = W(tmp_path); w.standard(); w.replace('target-a1', pointer=True)
    failed(w.report(), w, 'variable not applied')


def _invalid(tmp_path, **kw):
    w = W(tmp_path); w.standard(); w.replace('target-b2', **kw); return w


def test_invalid_run_is_error(tmp_path):
    w = _invalid(tmp_path, ev=events(split(30000), result={'is_error': True})); failed(w.report(), w, 'target-b2')


def test_invalid_run_not_success(tmp_path):
    w = _invalid(tmp_path, ev=events(split(30000), result={'subtype': 'error_max_turns'}))
    failed(w.report(), w, 'target-b2')


def test_invalid_run_no_result_event(tmp_path):
    w = _invalid(tmp_path, ev=events(split(30000), result='none')); failed(w.report(), w, 'target-b2')


def test_invalid_run_permission_denied(tmp_path):
    den = [{'tool_name': 'Bash', 'tool_use_id': 'tu_0_0', 'tool_input': {'command': KNIT}}]
    w = _invalid(tmp_path, ev=events(split(30000), result={'permission_denials': den}))
    failed(w.report(), w, 'permission denial')


def test_invalid_run_raw_missing(tmp_path):
    w = W(tmp_path); w.standard(); (w.work / 'target-b2.jsonl').unlink(); failed(w.report(), w, 'target-b2')


def test_invalid_run_nonzero_rc(tmp_path):
    w = _invalid(tmp_path, rc=1); failed(w.report(), w, 'target-b2')


def test_invalid_run_without_usage(tmp_path):
    w = _invalid(tmp_path, ev=events(())); failed(w.report(), w, 'no token usage')


def test_fixture_changed_fails(tmp_path):
    w = W(tmp_path); w.standard()
    with open(w.kb / 'protocols' / 'fixtures' / PROTO / 'project' / 'data' / 'stock.json', 'a') as f:
        f.write('\n')
    failed(w.report(), w, 'fixture changed')


def test_listed_script_missing_fails(tmp_path):
    w = W(tmp_path); w.standard()
    (w.tools / 'registry_ab_run.py').unlink(missing_ok=True)
    failed(w.report(), w, 'protocol')


def test_runs_file_missing_fails(tmp_path):
    w = W(tmp_path); p = w.report(runs=w.work / 'none.jsonl')
    assert p.returncode != 0 and 'FAIL' in p.stderr and not w.out.exists()


def test_old_out_file_kept_untouched_on_failure(tmp_path):
    w = W(tmp_path); w.standard(skip=('target-a3',)); w.out.write_text('old')
    p = w.report()
    assert p.returncode == 1 and w.out.read_text() == 'old'


# ---- warnings (file still written) ----
def warned(p, w, msg):
    ok(p, w)
    assert any(l.startswith('WARN') and msg in l for l in p.stderr.splitlines()), p.stderr


def test_warn_delta_exactly_zero(tmp_path):
    w = W(tmp_path); w.standard(a=B_TOK, b=B_TOK); warned(w.report(), w, 'exactly 0')


def test_warn_delta_not_larger_than_spread(tmp_path):
    w = W(tmp_path); w.standard(a=[40000, 52000, 30000], b=[35000, 45000, 41000])
    warned(w.report(), w, 'spread')


def test_warn_reuse_equal(tmp_path):
    w = W(tmp_path); w.standard(b_tools=OWN); warned(w.report(), w, 'reuse equal')
