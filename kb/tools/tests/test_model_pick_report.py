"""Tests for kb/tools/model_pick_report.py (protocol model-pick-counterfactual; contract: tests/MODEL_PICK_API.md).
Written before the implementation (TDD): the code agent makes them pass without editing this file.
Raw JSON inputs are built by hand (mp_helpers.raw_doc), so these tests do not depend on model_pick_run.py, except the
end-to-end test at the bottom. Temp KB = copies of the real tools + a protocol file written here + one entry stub.
Hand-computed scenario (STD): main 3x sonnet k=1, bo 3x haiku k=2, rare 2x sonnet k=1, solo 1x haiku k=1 ->
rare+solo merge into 'other' (3 sessions). USD per k: opus 4.675, sonnet 2.805, haiku 0.935."""
import importlib.util, json, re, shutil, subprocess, sys
from pathlib import Path

import pytest
from mp_helpers import (Lazy, FIX, HAIKU, KINDS, OPUS, SONNET, TOOLS, UNIT, line, mod, raw_doc, raw_session, session, ts)

PROTO = 'model-pick-counterfactual'
SCRIPTS = ('model_pick_run.py', 'model_pick_report.py', 'kb_rev.py', 'check_measurements.py')


def std_sessions():
    s = [raw_session(i, 'main', 1, SONNET) for i in range(1, 4)]
    s += [raw_session(i, 'bo', 2, HAIKU) for i in range(4, 7)]
    s += [raw_session(i, 'rare', 1, SONNET) for i in range(7, 9)]
    s += [raw_session(9, 'solo', 1, HAIKU)]
    return s


class W:
    def __init__(self, tmp):
        self.root = tmp / 'w'; self.kb = self.root / 'kb'; self.tools = self.kb / 'tools'
        self.tools.mkdir(parents=True)
        for f in SCRIPTS:
            if (TOOLS / f).exists():           # missing before implementation: the test then fails, it does not error
                shutil.copy(TOOLS / f, self.tools / f)
        (self.kb / 'protocols').mkdir()
        (self.kb / 'protocols' / f'{PROTO}.md').write_text(
            '# Protocol: model-pick-counterfactual\n## Scripts\n- kb/tools/model_pick_run.py\n- kb/tools/model_pick_report.py\n')
        (self.kb / 'entries' / 'prov').mkdir(parents=True); (self.kb / 'entries' / 'prov' / 'ent.md').write_text('e')
        self.raw = self.root / 'raw.json'; self.out = self.root / 'out.yaml'

    def report(self, doc=None, *extra, supports='ent', protocol=PROTO):
        if doc is not None:
            self.raw.write_text(doc if isinstance(doc, str) else json.dumps(doc))
        assert (self.tools / 'model_pick_report.py').exists(), 'model_pick_report.py does not exist yet (red)'
        return subprocess.run([sys.executable, '-I', str(self.tools / 'model_pick_report.py'), '--raw', str(self.raw),
                               '--supports', supports, '--protocol', protocol, '--date', '2026-12-01', '--out', str(self.out),
                               *extra], capture_output=True, text=True, timeout=60, cwd=self.root)

    def yaml(self):
        return dict(re.findall(r'^(\w+): (.*)$', self.out.read_text(), re.M))


def ok(p, w):
    assert p.returncode == 0, p.stderr
    assert 'FAIL' not in p.stderr and w.out.exists()
    assert p.stderr.strip().splitlines()[-1] == f'written {w.out}'


def failed(p, w, msg):
    assert p.returncode == 1, (p.returncode, p.stderr)
    assert any(l.startswith('FAIL') and msg in l for l in p.stderr.splitlines()), p.stderr
    assert not w.out.exists()


@pytest.fixture
def rep():
    return Lazy('model_pick_report')


def L(v):
    return '[' + ', '.join(str(x) for x in v) + ']'


def rev(w):
    spec = importlib.util.spec_from_file_location('kb_rev', TOOLS / 'kb_rev.py'); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.protocol_rev(str(w.kb), PROTO)


# ---- happy path: exact YAML ----
def test_writes_result_with_exact_values(tmp_path):
    w = W(tmp_path); p = w.report(raw_doc(std_sessions())); ok(p, w)
    y = w.yaml()
    fixed = {
        'supports': 'ent', 'protocol': PROTO, 'protocol_rev': rev(w), 'date': '2026-12-01',
        'tool_version': 'claude-code 2.1.330', 'model': 'mixed', 'metric': 'api_cost_microusd_per_session',
        'setup': 'claude code transcripts, counterfactual, 9 sessions', 'kind': 'counterfactual',
        'a_label': 'A actual model per message', 'b_label': 'B all tokens priced at reference model',
        'a_runs': L([2805000] * 3 + [1870000] * 3 + [2805000] * 2 + [935000]),
        'b_runs': L([4675000] * 3 + [9350000] * 3 + [4675000] * 3),
        'control_metric': 'tokens_per_session',
        'a_control': L([500000] * 3 + [1000000] * 3 + [500000] * 3),
        'b_control': L([500000] * 3 + [1000000] * 3 + [500000] * 3),
        'reference_model': OPUS, 'prices_date': '2026-12-01', 'window_since': '2026-11-01T00:00:00+00:00',
        'window_until': '2026-12-01T00:00:00+00:00', 'sessions': '9', 'labels': '3',
        'cost_a_total_microusd': '20570000', 'cost_b_total_microusd': '56100000', 'savings_abs_microusd': '35530000',
        'savings_pct': '63.33', 'unpriced_share_pct': '0.00', 'malformed_lines': '0', 'synthetic_messages': '0',
        'unpriced_messages': '0', 'tokens_in': '1200000', 'tokens_cw5': '1200000', 'tokens_cw1h': '1200000',
        'tokens_cr': '1200000', 'tokens_out': '1200000',
        'caveat': 'counterfactual assumes equal token counts across models'}
    assert {k: y.get(k) for k in fixed} == fixed
    assert 'note' not in y
    # per kind: main 3*100k + bo 3*200k + rare 2*100k + solo 100k = 1.2M


def test_token_totals_are_sum_over_sessions(tmp_path):
    w = W(tmp_path)
    ss = [raw_session(i, 'main', k) for i, k in ((1, 1), (2, 2), (3, 3))]
    ok(w.report(raw_doc(ss)), w)
    assert w.yaml()['tokens_in'] == str(6 * UNIT)


def test_setup_and_note_options(tmp_path):
    w = W(tmp_path); ok(w.report(raw_doc(std_sessions()), '--setup', 'my text', '--note', 'first run'), w)
    y = w.yaml(); assert (y['setup'], y['note']) == ('my text', 'first run')


def test_stdout_label_table_sorted_other_last_then_total(tmp_path):
    w = W(tmp_path); p = w.report(raw_doc(std_sessions())); ok(p, w)
    rows = [l.split('\t') for l in p.stdout.strip().splitlines()]
    assert rows[0] == ['label', 'sessions', 'cost_a', 'cost_b', 'savings_abs', 'savings_pct']
    assert rows[1:] == [['bo', '3', '5.610000', '28.050000', '22.440000', '80.00'],
                        ['main', '3', '8.415000', '14.025000', '5.610000', '40.00'],
                        ['other', '3', '6.545000', '14.025000', '7.480000', '53.33'],
                        ['TOTAL', '9', '20.570000', '56.100000', '35.530000', '63.33']]


def test_tool_version_most_common_then_highest_then_unknown(tmp_path):
    for versions, want in (({'2.1.330': 5, '2.1.331': 2}, '2.1.330'), ({'2.1.330': 2, '2.1.331': 2}, '2.1.331'),
                           ({}, 'unknown')):
        w = W(tmp_path / want.replace('.', '_') / str(len(versions)))
        ok(w.report(raw_doc(std_sessions(), versions=versions)), w)
        assert w.yaml()['tool_version'] == f'claude-code {want}'


def test_yaml_has_no_paths_names_urls_or_label_text(tmp_path):
    w = W(tmp_path)
    ss = [raw_session(i, 'secretrole', 1) for i in range(1, 4)] + [raw_session(i, 'otherrole/sub', 1) for i in range(4, 7)]
    ok(w.report(raw_doc(ss, prices_source='https://example.invalid/x')), w)
    text = w.out.read_text()
    assert not re.search(r'/home/|/Users/|@|https?://|secretrole|otherrole', text)
    assert str(tmp_path) not in text
    assert all(re.fullmatch(r'\w+: .*', l) for l in text.strip().splitlines())        # flat key: value lines only


def test_result_accepted_by_check_measurements(tmp_path):
    w = W(tmp_path); ok(w.report(raw_doc(std_sessions())), w)
    dst = w.kb / 'measurements' / 'ent'; dst.mkdir(parents=True); shutil.copy(w.out, dst / '2026-12-01-a.yaml')
    p = subprocess.run([sys.executable, '-I', str(w.tools / 'check_measurements.py'), str(w.kb)],
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stdout
    assert p.stdout.startswith('ok ') and 'median b-a = +1870000 api_cost_microusd_per_session' in p.stdout
    assert 'older protocol_rev' not in p.stdout


# ---- negative: checks fail, no YAML ----
def test_unpriced_share_over_5_percent_fails_without_yaml(tmp_path):
    w = W(tmp_path)
    ss = [raw_session(1, 'main', cost_b=25.0), raw_session(2, 'main', cost_b=35.0), raw_session(3, 'main', cost_b=35.0, unpriced_b=5.5)]
    failed(w.report(raw_doc(ss)), w, 'unpriced')
    assert not w.out.exists()


def test_unpriced_share_exactly_5_percent_passes(tmp_path):
    w = W(tmp_path)
    ss = [raw_session(1, 'main', cost_b=25.0), raw_session(2, 'main', cost_b=35.0), raw_session(3, 'main', cost_b=35.0, unpriced_b=5.0)]
    ok(w.report(raw_doc(ss, unpriced_messages=1)), w)
    assert w.yaml()['unpriced_share_pct'] == '5.00' and w.yaml()['unpriced_messages'] == '1'


def test_unpriced_share_weighted_by_value_not_message_count(tmp_path):
    w = W(tmp_path)   # 1 unpriced message in 1000, but 50 % of the value -> fail ; the opposite case is the previous tests
    ss = [raw_session(i, 'main', cost_b=10.0, unpriced_b=(10.0 if i == 1 else 0)) for i in range(1, 4)]
    failed(w.report(raw_doc(ss, unpriced_messages=1)), w, 'unpriced')


def test_unpriced_share_function(rep):
    assert rep.unpriced_share(raw_doc([raw_session(1, cost_b=95.0, unpriced_b=5.0)])) == pytest.approx(0.05)
    assert rep.unpriced_share(raw_doc([])) == 0.0
    assert rep.unpriced_share(raw_doc([raw_session(1, cost_b=0.0, unpriced_b=0.0)])) == 0.0


def test_fewer_than_3_sessions_fails(tmp_path):
    w = W(tmp_path)
    failed(w.report(raw_doc([raw_session(1), raw_session(2)])), w, 'sessions')


def test_exactly_3_sessions_passes(tmp_path):
    w = W(tmp_path)
    ok(w.report(raw_doc([raw_session(i) for i in range(1, 4)])), w)


def test_zero_sessions_fails(tmp_path):
    w = W(tmp_path)
    failed(w.report(raw_doc([])), w, 'sessions')


@pytest.mark.parametrize('since, until', [('2026-12-01T00:00:00+00:00', '2026-12-01T00:00:00+00:00'),
                                          ('2026-12-02T00:00:00+00:00', '2026-12-01T00:00:00+00:00')])
def test_empty_window_fails(tmp_path, since, until):
    w = W(tmp_path)
    failed(w.report(raw_doc(std_sessions(), window={'since': since, 'until': until})), w, 'window')


def test_reference_missing_in_prices_fails(tmp_path):
    w = W(tmp_path)
    failed(w.report(raw_doc(std_sessions(), prices_models=[HAIKU, SONNET])), w, 'reference')


def test_control_mismatch_fails(tmp_path):
    w = W(tmp_path); ss = std_sessions(); ss[0]['tokens_b'] = dict(ss[0]['tokens_b'], cr=ss[0]['tokens_b']['cr'] + 1)
    failed(w.report(raw_doc(ss)), w, 'control')


def test_control_mismatch_other_session_and_kind(tmp_path):
    w = W(tmp_path); ss = std_sessions(); ss[5]['tokens_b'] = dict(ss[5]['tokens_b'], out=0)
    failed(w.report(raw_doc(ss)), w, 'control')


def test_all_failures_listed_not_just_first(tmp_path):
    w = W(tmp_path)
    p = w.report(raw_doc([raw_session(1), raw_session(2)], prices_models=[SONNET],
                         window={'since': '2026-12-01T00:00:00+00:00', 'until': '2026-12-01T00:00:00+00:00'}))
    fails = [l for l in p.stderr.splitlines() if l.startswith('FAIL')]
    assert p.returncode == 1 and not w.out.exists()
    assert {m for m in ('sessions', 'window', 'reference') if any(m in f for f in fails)} == {'sessions', 'window', 'reference'}


def test_unknown_entry_fails(tmp_path):
    w = W(tmp_path)
    failed(w.report(raw_doc(std_sessions()), supports='nope'), w, 'entry')
    failed(w.report(supports='../x'), w, 'entry')


def test_missing_protocol_fails(tmp_path):
    w = W(tmp_path)
    failed(w.report(raw_doc(std_sessions()), protocol='no-such-protocol'), w, 'protocol')


def test_protocol_listing_missing_script_fails(tmp_path):
    w = W(tmp_path)
    (w.kb / 'protocols' / f'{PROTO}.md').write_text('## Scripts\n- kb/tools/does_not_exist.py\n')
    failed(w.report(raw_doc(std_sessions())), w, 'protocol')


def test_bad_raw_file_fails_cleanly(tmp_path):
    w = W(tmp_path)
    for bad in ('not json', '[]', json.dumps({'schema': 99, 'sessions': []}), json.dumps({'schema': 1})):
        p = w.report(bad)
        assert p.returncode == 1 and not w.out.exists() and 'Traceback' not in p.stderr
        assert any(l.startswith('FAIL') and 'raw' in l for l in p.stderr.splitlines()), p.stderr
    w.raw.unlink()
    p = w.report()
    assert p.returncode == 1 and 'FAIL' in p.stderr and 'Traceback' not in p.stderr


def test_failure_leaves_existing_out_untouched(tmp_path):
    w = W(tmp_path); w.out.write_text('old')
    p = w.report(raw_doc([raw_session(1)]))
    assert p.returncode == 1 and w.out.read_text() == 'old'


# ---- functions ----
def test_merge_small_labels_exact(rep):
    out = rep.merge_small_labels(std_sessions())
    assert [s['label'] for s in out] == ['main'] * 3 + ['bo'] * 3 + ['other'] * 3
    assert std_sessions()[6]['label'] == 'rare'                               # input not mutated
    keep = rep.merge_small_labels(std_sessions(), min_sessions=2)
    assert [s['label'] for s in keep][6:] == ['rare', 'rare', 'other']        # threshold is a parameter; 2 stays at min 2


def test_merge_small_labels_two_small_labels_become_one_other(rep):
    ss = [raw_session(1, 'a'), raw_session(2, 'a'), raw_session(3, 'b'), raw_session(4, 'b')]
    assert [s['label'] for s in rep.merge_small_labels(ss)] == ['other'] * 4


def test_merge_small_labels_exactly_3_stays(rep):
    ss = [raw_session(i, 'a') for i in range(3)] + [raw_session(9, 'b')]
    assert [s['label'] for s in rep.merge_small_labels(ss)] == ['a', 'a', 'a', 'other']


def test_merge_counts_existing_other_label_together(rep):
    ss = [raw_session(1, 'other'), raw_session(2, 'other'), raw_session(3, 'x')]
    assert [s['label'] for s in rep.merge_small_labels(ss)] == ['other'] * 3


def test_summarize_exact(rep):
    s = rep.summarize(rep.merge_small_labels(std_sessions()))
    assert list(s) == ['labels', 'totals'] and set(s['labels']) == {'main', 'bo', 'other'}
    bo = s['labels']['bo']
    assert bo['sessions'] == 3 and bo['tokens'] == {k: 600_000 for k in KINDS}
    assert bo['cost_a'] == pytest.approx(5.61, abs=1e-9) and bo['cost_b'] == pytest.approx(28.05, abs=1e-9)
    assert bo['savings_abs'] == pytest.approx(22.44, abs=1e-9) and bo['savings_pct'] == pytest.approx(80.0, abs=1e-9)
    o = s['labels']['other']
    assert o['cost_a'] == pytest.approx(6.545, abs=1e-9) and o['savings_pct'] == pytest.approx(53.3333, abs=1e-3)
    t = s['totals']
    assert t['sessions'] == 9 and t['tokens'] == {k: 1_200_000 for k in KINDS}
    assert t['cost_a'] == pytest.approx(20.57, abs=1e-9) and t['cost_b'] == pytest.approx(56.1, abs=1e-9)
    assert t['savings_abs'] == pytest.approx(35.53, abs=1e-9) and t['savings_pct'] == pytest.approx(63.3333, abs=1e-3)


def test_summarize_negative_savings_and_zero_cost(rep):
    ss = [raw_session(1, 'x', cost_a=10.0, cost_b=4.0)]
    t = rep.summarize(ss)['totals']
    assert t['savings_abs'] == pytest.approx(-6.0) and t['savings_pct'] == pytest.approx(-150.0)
    z = rep.summarize([raw_session(1, 'x', cost_a=0.0, cost_b=0.0)])['totals']
    assert z['savings_pct'] == 0.0


def test_check_raw_returns_messages(rep):
    assert rep.check_raw(raw_doc(std_sessions())) == []
    msgs = rep.check_raw(raw_doc([raw_session(1)], prices_models=[]))
    assert any('sessions' in m for m in msgs) and any('reference' in m for m in msgs)
    assert all(not m.startswith('FAIL') for m in msgs)


def test_build_yaml_in_process(rep, tmp_path):
    w = W(tmp_path)
    text = rep.build_yaml(raw_doc(std_sessions()), 'ent', PROTO, '2026-12-01', setup='', note='', kb_dir=str(w.kb))
    assert text.endswith('\n') and 'supports: ent\n' in text and f'protocol_rev: {rev(w)}\n' in text


# ---- end to end: run -> report ----
def test_end_to_end_run_then_report(tmp_path):
    for f in ('model_pick_run.py', 'model_pick_report.py'):
        assert (TOOLS / f).exists(), f'{f} does not exist yet (red)'
    w = W(tmp_path)
    root = tmp_path / 'tr'
    for i in range(3):
        session(root, 'p', f'm{i}', 'plain', [line(f'a{i}', SONNET, ts())])
        session(root, 'p', f'b{i}', 'ROLE:bo-x go', [line(f'b{i}', HAIKU, ts(), k=2), line(f'b{i}', HAIKU, ts(), k=2)])
    session(root, 'p', 'single', 'TASK one', [line('c', SONNET, ts()), line('syn', '<synthetic>', ts()), '{broken'])
    raw = tmp_path / 'raw.json'
    p = subprocess.run([sys.executable, '-I', str(w.tools / 'model_pick_run.py'), '--root', str(root), '--prices',
                        str(FIX / 'prices.json'), '--rules', str(FIX / 'rules.json'), '--since', '2026-11-01', '--until',
                        '2026-12-01', '--out', str(raw)], capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    r = w.report(raw.read_text()); ok(r, w)
    y = w.yaml()
    assert (y['sessions'], y['labels'], y['malformed_lines'], y['synthetic_messages']) == ('7', '3', '1', '1')
    assert (y['cost_a_total_microusd'], y['cost_b_total_microusd'], y['savings_abs_microusd'], y['savings_pct']) == \
        ('16830000', '46750000', '29920000', '64.00')
    assert [l.split('\t')[0] for l in r.stdout.strip().splitlines()] == ['label', 'bo', 'main', 'other', 'TOTAL']


def test_stdout_other_row_comes_last_even_if_alphabetically_earlier(tmp_path):
    w = W(tmp_path)
    ss = [raw_session(i, 'zeta') for i in range(1, 4)] + [raw_session(9, 'a')]
    p = w.report(raw_doc(ss)); ok(p, w)
    assert [l.split('\t')[0] for l in p.stdout.strip().splitlines()] == ['label', 'zeta', 'other', 'TOTAL']
