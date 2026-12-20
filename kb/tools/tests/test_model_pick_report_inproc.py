"""In-process tests for kb/tools/model_pick_report.py (imported as a normal module via conftest.py, so coverage and mutmut see
it). Complements test_model_pick_report.py (subprocess smoke tests). Synthetic data only. The module's KB dir is pointed at a
temp KB (protocol file + one entry stub) with monkeypatch."""
import hashlib, json

import pytest
from mp_helpers import HAIKU, KINDS, OPUS, SONNET, UNIT, raw_doc, raw_session

from kb.tools import model_pick_report as m

PROTO = 'model-pick-counterfactual'
PROTO_TEXT = '# Protocol\n## Scripts\n- kb/tools/model_pick_run.py\n'


class W:
    def __init__(self, tmp, monkeypatch, scripts=True):
        self.root = tmp / 'w'; self.kb = self.root / 'kb'
        (self.kb / 'protocols').mkdir(parents=True); (self.kb / 'tools').mkdir()
        (self.kb / 'protocols' / f'{PROTO}.md').write_text(PROTO_TEXT)
        if scripts:
            (self.kb / 'tools' / 'model_pick_run.py').write_text('# stub\n')
        (self.kb / 'entries' / 'prov').mkdir(parents=True); (self.kb / 'entries' / 'prov' / 'ent.md').write_text('e')
        self.raw = self.root / 'raw.json'; self.out = self.root / 'out.yaml'
        monkeypatch.setattr(m, 'KB', str(self.kb))

    def rev(self):
        return hashlib.sha256(PROTO_TEXT.encode() + b'# stub\n').hexdigest()[:12]

    def run(self, capsys, doc=None, *extra, supports='ent', protocol=PROTO, out=None):
        if doc is not None:
            self.raw.write_text(doc if isinstance(doc, str) else json.dumps(doc))
        code = m.main(['--raw', str(self.raw), '--supports', supports, '--protocol', protocol, '--date', '2026-12-01',
                       '--out', str(out or self.out), *extra])
        c = capsys.readouterr()
        return code, c.out, c.err

    def yaml(self):
        return dict(line.split(': ', 1) for line in self.out.read_text().splitlines())


@pytest.fixture
def w(tmp_path, monkeypatch):
    return W(tmp_path, monkeypatch)


def std():
    s = [raw_session(i, 'main', 1, SONNET) for i in range(1, 4)]
    s += [raw_session(i, 'bo', 2, HAIKU) for i in range(4, 7)]
    s += [raw_session(i, 'rare', 1, SONNET) for i in range(7, 9)] + [raw_session(9, 'solo', 1, HAIKU)]
    return s


def fail_lines(err):
    return [x for x in err.splitlines() if x.startswith('FAIL ')]


# ---- constants ----
def test_constants():
    assert (m.MIN_SESSIONS, m.MAX_UNPRICED) == (3, 0.05)
    assert m.CAVEAT == 'counterfactual assumes equal token counts across models'
    assert m.KINDS == KINDS


# ---- unpriced_share / check_raw ----
def test_unpriced_share():
    assert m.unpriced_share(raw_doc([raw_session(1, cost_b=95.0, unpriced_b=5.0)])) == pytest.approx(0.05)
    assert m.unpriced_share(raw_doc([raw_session(1, cost_b=1.0, unpriced_b=1.0), raw_session(2, cost_b=2.0, unpriced_b=0.0)])) == 0.25
    assert m.unpriced_share(raw_doc([])) == 0.0
    assert m.unpriced_share(raw_doc([raw_session(1, cost_b=0.0, unpriced_b=0.0)])) == 0.0
    assert m.unpriced_share(raw_doc([raw_session(1, cost_b=0.0, unpriced_b=3.0)])) == 1.0


def three(**over):
    return [raw_session(i, **over) for i in range(1, 4)]


def test_check_raw_clean():
    assert m.check_raw(raw_doc(three())) == []


def test_check_raw_unpriced_threshold():
    ss = [raw_session(1, cost_b=25.0), raw_session(2, cost_b=35.0), raw_session(3, cost_b=35.0, unpriced_b=5.0)]
    assert m.check_raw(raw_doc(ss)) == []                                          # exactly 5 %
    ss[2]['unpriced_b'] = 5.5
    f = m.check_raw(raw_doc(ss))
    assert f == ['unpriced share 5.47 % > 5 % of the value: add the models to the prices file']


def test_check_raw_session_count():
    assert m.check_raw(raw_doc(three())) == []
    f = m.check_raw(raw_doc(three()[:2]))
    assert f == ['only 2 sessions (< 3)']
    assert m.check_raw(raw_doc([])) == ['only 0 sessions (< 3)']


def test_check_raw_window():
    same = '2026-12-01T00:00:00+00:00'
    assert m.check_raw(raw_doc(three(), window={'since': same, 'until': same})) == ['window is empty (since >= until)']
    assert m.check_raw(raw_doc(three(), window={'since': '2026-12-02', 'until': same})) == ['window is empty (since >= until)']
    assert m.check_raw(raw_doc(three(), window={'since': '2026-11-30T23:59:59Z', 'until': same})) == []
    with pytest.raises(ValueError):
        m.check_raw(raw_doc(three(), window={'since': 'junk', 'until': same}))


def test_check_raw_reference():
    assert m.check_raw(raw_doc(three(), prices_models=[HAIKU])) == [f'reference {OPUS} not in the prices']
    assert m.check_raw(raw_doc(three(), reference=SONNET)) == []


def test_check_raw_control():
    ss = three()
    ss[1]['tokens_b']['cr'] += 1
    ss[2]['tokens_b']['in'] -= 1
    f = m.check_raw(raw_doc(ss))
    assert f == [f'control: tokens differ between arms A and B in session(s) {ss[1]["id"]}, {ss[2]["id"]}']
    for k in KINDS:                                                               # each kind is checked
        ss = three(); ss[0]['tokens_b'][k] = 5
        assert len(m.check_raw(raw_doc(ss))) == 1


def test_check_raw_reports_all_failures_in_order():
    ss = [raw_session(1, cost_b=1.0, unpriced_b=9.0)]
    ss[0]['tokens_b']['out'] = 0
    f = m.check_raw(raw_doc(ss, prices_models=[], window={'since': '2026-12-01', 'until': '2026-12-01'}))
    assert [x.split(' ')[0] for x in f] == ['unpriced', 'only', 'window', 'reference', 'control:']


# ---- merge_small_labels / stats / summarize ----
def test_merge_small_labels():
    ss = std()
    orig = json.loads(json.dumps(ss))
    mg = m.merge_small_labels(ss)
    assert ss == orig                                                             # input untouched
    assert [s['label'] for s in mg] == ['main'] * 3 + ['bo'] * 3 + ['other'] * 3
    assert [s['id'] for s in mg] == [s['id'] for s in ss]
    assert all(a is not b for a, b in zip(mg, ss))
    two = [raw_session(1, 'a'), raw_session(2, 'a'), raw_session(3, 'b')]
    assert [s['label'] for s in m.merge_small_labels(two)] == ['other'] * 3
    assert [s['label'] for s in m.merge_small_labels(two, 2)] == ['a', 'a', 'other']
    assert [s['label'] for s in m.merge_small_labels([raw_session(i, 'other') for i in range(3)] + [raw_session(9, 'x')])] == \
        ['other'] * 3 + ['other']




def test_stats_and_summarize():
    a = raw_session(1, 'x', 1, SONNET); b = raw_session(2, 'x', 2, HAIKU); c = raw_session(3, 'y', 1, HAIKU)
    st = m.stats([a, b])
    assert set(st) == {'sessions', 'tokens', 'cost_a', 'cost_b', 'savings_abs', 'savings_pct'}
    assert st['sessions'] == 2 and st['tokens'] == {k: 3 * UNIT for k in KINDS}
    assert st['cost_a'] == pytest.approx(2.805 + 1.87) and st['cost_b'] == pytest.approx(4.675 + 9.35)
    assert st['savings_abs'] == pytest.approx(st['cost_b'] - st['cost_a'])
    assert st['savings_pct'] == pytest.approx((14.025 - 4.675) / 14.025 * 100)
    z = m.stats([raw_session(1, cost_a=0.0, cost_b=0.0)])
    assert z['savings_pct'] == 0.0 and z['savings_abs'] == 0.0
    assert m.stats([])['sessions'] == 0 and m.stats([])['tokens'] == {k: 0 for k in KINDS}
    s = m.summarize([a, b, c])
    assert set(s) == {'labels', 'totals'} and set(s['labels']) == {'x', 'y'}
    assert s['labels']['x'] == st and s['labels']['y']['sessions'] == 1 and s['totals']['sessions'] == 3
    assert s['totals']['tokens'] == {k: 4 * UNIT for k in KINDS}


def test_tokens_in_stats_use_arm_a():
    s = raw_session(1, 'x'); s['tokens_b'] = {k: 999 for k in KINDS}
    assert m.stats([s])['tokens'] == {k: UNIT for k in KINDS}


# ---- small helpers ----
def test_micro_one_line_numbers_tool_version():
    assert m.micro(1.0) == 1000000 and m.micro(0.0000015) == 2 and m.micro(0.0000014) == 1 and m.micro(-2.5) == -2500000
    assert isinstance(m.micro(1.5), int)
    assert m.one_line('  a \n b\t\tc  ') == 'a b c' and m.one_line('') == ''
    assert m.numbers([]) == '[]' and m.numbers([1]) == '[1]' and m.numbers(x for x in (1, 2, 3)) == '[1, 2, 3]'
    assert m.tool_version({}) == 'unknown'
    assert m.tool_version({'1.0': 1}) == '1.0'
    assert m.tool_version({'1.0': 5, '2.0': 2}) == '1.0'
    assert m.tool_version({'1.0': 2, '2.0': 2}) == '2.0' and m.tool_version({'2.0': 2, '1.0': 2}) == '2.0'


# ---- build_yaml ----
def build(w, raw=None, supports='ent', setup='', note=''):
    return m.build_yaml(raw or raw_doc(std()), supports, PROTO, '2026-12-01', setup, note, str(w.kb))


def test_build_yaml_exact(w):
    text = build(w)
    expect = f"""supports: ent
protocol: {PROTO}
protocol_rev: {w.rev()}
date: 2026-12-01
tool_version: claude-code 2.1.330
model: mixed
metric: api_cost_microusd_per_session
setup: claude code transcripts, counterfactual, 9 sessions
kind: counterfactual
a_label: A actual model per message
b_label: B all tokens priced at reference model
a_runs: [2805000, 2805000, 2805000, 1870000, 1870000, 1870000, 2805000, 2805000, 935000]
b_runs: [4675000, 4675000, 4675000, 9350000, 9350000, 9350000, 4675000, 4675000, 4675000]
control_metric: tokens_per_session
a_control: [500000, 500000, 500000, 1000000, 1000000, 1000000, 500000, 500000, 500000]
b_control: [500000, 500000, 500000, 1000000, 1000000, 1000000, 500000, 500000, 500000]
reference_model: {OPUS}
prices_date: 2026-12-01
window_since: 2026-11-01T00:00:00+00:00
window_until: 2026-12-01T00:00:00+00:00
sessions: 9
labels: 3
cost_a_total_microusd: 20570000
cost_b_total_microusd: 56100000
savings_abs_microusd: 35530000
savings_pct: 63.33
unpriced_share_pct: 0.00
malformed_lines: 0
synthetic_messages: 0
unpriced_messages: 0
tokens_in: 1200000
tokens_cw5: 1200000
tokens_cw1h: 1200000
tokens_cr: 1200000
tokens_out: 1200000
caveat: counterfactual assumes equal token counts across models
"""
    assert text == expect


def test_build_yaml_values_come_from_raw(w):
    raw = raw_doc(std(), reference=SONNET, prices_date='2026-01-02', malformed_lines=4, synthetic_messages=5,
                  unpriced_messages=6, versions={'3.0': 1}, window={'since': 'S', 'until': 'U'})
    y = dict(l.split(': ', 1) for l in build(w, raw, supports='other-entry').splitlines())
    assert y['supports'] == 'other-entry' and y['reference_model'] == SONNET and y['prices_date'] == '2026-01-02'
    assert (y['malformed_lines'], y['synthetic_messages'], y['unpriced_messages']) == ('4', '5', '6')
    assert (y['window_since'], y['window_until'], y['tool_version']) == ('S', 'U', 'claude-code 3.0')


def test_build_yaml_setup_note_and_labels(w):
    text = build(w, setup='  my\n setup  ', note=' a\n note ')
    y = dict(l.split(': ', 1) for l in text.splitlines())
    assert y['setup'] == 'my setup' and y['note'] == 'a note' and text.splitlines()[-1] == 'note: a note'
    assert text.splitlines()[-2].startswith('caveat: ')
    assert 'note' not in dict(l.split(': ', 1) for l in build(w, note='').splitlines())
    assert dict(l.split(': ', 1) for l in build(w).splitlines())['setup'].endswith('9 sessions')


def test_build_yaml_unpriced_share_and_totals(w):
    ss = [raw_session(1, cost_b=25.0, unpriced_b=0.0), raw_session(2, cost_b=35.0), raw_session(3, cost_b=35.0, unpriced_b=5.0)]
    y = dict(l.split(': ', 1) for l in build(w, raw_doc(ss, unpriced_messages=1)).splitlines())
    assert y['unpriced_share_pct'] == '5.00' and y['unpriced_messages'] == '1'
    assert y['labels'] == '1' and y['sessions'] == '3'
    assert y['tokens_in'] == str(3 * UNIT) and y['tokens_cw1h'] == str(3 * UNIT)


def test_build_yaml_labels_count_after_merge(w):
    ss = [raw_session(i, f'l{i}') for i in range(1, 7)]                          # six singletons -> all 'other'
    y = dict(l.split(': ', 1) for l in build(w, raw_doc(ss)).splitlines())
    assert y['labels'] == '1' and y['sessions'] == '6'


# ---- table ----
def test_table_exact():
    merged = m.merge_small_labels(std())
    assert m.table(merged) == '\n'.join([
        'label\tsessions\tcost_a\tcost_b\tsavings_abs\tsavings_pct',
        'bo\t3\t5.610000\t28.050000\t22.440000\t80.00',
        'main\t3\t8.415000\t14.025000\t5.610000\t40.00',
        'other\t3\t6.545000\t14.025000\t7.480000\t53.33',
        'TOTAL\t9\t20.570000\t56.100000\t35.530000\t63.33'])


def test_table_other_sorts_last_even_if_named_late():
    ss = [raw_session(i, 'zeta') for i in range(1, 4)] + [raw_session(9, 'solo')]
    rows = m.table(m.merge_small_labels(ss)).splitlines()
    assert [r.split('\t')[0] for r in rows] == ['label', 'zeta', 'other', 'TOTAL']


# ---- load_raw ----
def test_load_raw(tmp_path):
    f = tmp_path / 'r.json'
    f.write_text(json.dumps(raw_doc(three())))
    raw, why = m.load_raw(f)
    assert why is None and raw['schema'] == 1 and len(raw['sessions']) == 3
    raw, why = m.load_raw(tmp_path / 'missing.json')
    assert raw is None and why.startswith(f'raw {tmp_path / "missing.json"}: unreadable: ')
    f.write_text('nope')
    raw, why = m.load_raw(f)
    assert raw is None and why.startswith(f'raw {f}: unreadable: ')
    for body in ('[]', '5', json.dumps({'schema': 2, 'sessions': []}), json.dumps({'sessions': []}),
                 json.dumps({'schema': 1}), json.dumps({'schema': 1, 'sessions': {}})):
        f.write_text(body)
        assert m.load_raw(f) == (None, f'raw {f}: not a schema 1 document with sessions')
    f.write_text(json.dumps({'schema': 1, 'sessions': []}))
    assert m.load_raw(f)[1] is None                                             # empty list is still a list
    f.write_bytes(b'\xff\xfe')
    assert 'unreadable' in m.load_raw(f)[1]


# ---- main ----
def test_main_success(w, capsys):
    code, out, err = w.run(capsys, raw_doc(std()), '--setup', 'my text', '--note', 'first run')
    assert code == 0 and err == f'written {w.out}\n' and fail_lines(err) == []
    assert out == m.table(m.merge_small_labels(std())) + '\n'
    y = w.yaml()
    assert y['setup'] == 'my text' and y['note'] == 'first run' and y['protocol_rev'] == w.rev() and y['supports'] == 'ent'
    assert w.out.read_text() == m.build_yaml(raw_doc(std()), 'ent', PROTO, '2026-12-01', 'my text', 'first run', str(w.kb))


def test_main_defaults_setup_note_empty(w, capsys):
    code, out, err = w.run(capsys, raw_doc(std()))
    assert code == 0 and w.yaml()['setup'] == 'claude code transcripts, counterfactual, 9 sessions' and 'note' not in w.yaml()


def test_main_missing_required_and_help(w, capsys):
    with pytest.raises(SystemExit) as e:
        m.main(['--raw', 'x'])
    assert e.value.code == 2
    capsys.readouterr()
    with pytest.raises(SystemExit) as e:
        m.main(['--help'])
    assert e.value.code == 0 and 'usage: python3 -I model_pick_report.py' in capsys.readouterr().out


def test_main_argv_none(w, capsys, monkeypatch):
    import sys
    w.raw.write_text(json.dumps(raw_doc(std())))
    monkeypatch.setattr(sys, 'argv', ['x', '--raw', str(w.raw), '--supports', 'ent', '--protocol', PROTO, '--date', 'd',
                                      '--out', str(w.out)])
    assert m.main() == 0 and w.yaml()['date'] == 'd'


def failed(res, w, *msgs):
    code, out, err = res
    assert code == 1 and out == '' and not w.out.exists(), (code, out, err)
    lines = err.splitlines()
    assert lines[-1] == 'nothing written'
    for msg in msgs:
        assert any(l.startswith('FAIL ') and msg in l for l in lines), err
    return lines


def test_main_fail_raw_unreadable(w, capsys):
    lines = failed(w.run(capsys, None), w, f'raw {w.raw}: unreadable: ')
    assert len(lines) == 2                                                       # no entry/protocol checks without raw
    w.raw.write_text('nope')
    lines = failed(w.run(capsys), w, 'unreadable')
    assert len(lines) == 2


def test_main_fail_not_schema1(w, capsys):
    failed(w.run(capsys, {'schema': 2, 'sessions': []}), w, 'not a schema 1 document with sessions')
    failed(w.run(capsys, []), w, 'not a schema 1 document with sessions')


def test_main_fail_check_raw_all_reported(w, capsys):
    doc = raw_doc(three()[:2], window={'since': '2026-12-01', 'until': '2026-12-01'})
    lines = failed(w.run(capsys, doc, supports='nope'), w, 'only 2 sessions', 'window is empty', 'entry nope: no such entry')
    assert len(lines) == 4


def test_main_fail_malformed_content_in_check(w, capsys):
    for doc in ({**raw_doc(three()), 'window': {}},                              # KeyError
                {**raw_doc(three()), 'window': 5},                               # TypeError
                {**raw_doc(three()), 'window': {'since': 'junk', 'until': 'junk'}},   # ValueError
                {**raw_doc(three()), 'sessions': [5, 6, 7]},                     # TypeError (or similar)
                {**raw_doc(three()), 'prices_models': 5},                        # TypeError
                {**raw_doc(three()), 'sessions': [{'id': 'a', 'cost_b': 1, 'unpriced_b': 0, 'tokens_a': None, 'tokens_b': None}] * 3}):
        lines = failed(w.run(capsys, doc), w, f'raw {w.raw}: malformed content (')
        assert 'Error: ' in [l for l in lines if 'malformed content' in l][0]
        assert len(lines) == 2


def test_main_malformed_content_message_names_exception(w, capsys):
    doc = raw_doc(three()); del doc['reference']
    lines = failed(w.run(capsys, doc), w, f"raw {w.raw}: malformed content (KeyError: 'reference')")


def test_main_fail_build_yaml_malformed(w, capsys):
    for key in ('prices_date', 'versions', 'malformed_lines', 'synthetic_messages', 'unpriced_messages'):
        doc = raw_doc(three()); del doc[key]
        lines = failed(w.run(capsys, doc), w, f"raw {w.raw}: malformed content (KeyError: '{key}')")
        assert len(lines) == 2


def test_main_fail_entry(w, capsys):
    for bad in ('nope', 'Bad', 'a/b', '../ent', '', 'ent '):
        failed(w.run(capsys, raw_doc(std()), supports=bad), w, f'entry {bad}: no such entry')


def test_main_entry_found_in_any_provider_dir(w, capsys):
    (w.kb / 'entries' / 'zzz').mkdir(); (w.kb / 'entries' / 'zzz' / 'other-ent.md').write_text('e')
    code, out, err = w.run(capsys, raw_doc(std()), supports='other-ent')
    assert code == 0 and w.yaml()['supports'] == 'other-ent'


def test_main_fail_protocol(w, capsys):
    failed(w.run(capsys, raw_doc(std()), protocol='nope'), w, 'protocol nope: file or one of its listed scripts missing')
    failed(w.run(capsys, raw_doc(std()), protocol='../x'), w, 'protocol ../x: file or one of its listed scripts missing')
    (w.kb / 'tools' / 'model_pick_run.py').unlink()                              # listed script missing
    failed(w.run(capsys, raw_doc(std())), w, f'protocol {PROTO}: file or one of its listed scripts missing')


def test_main_protocol_without_scripts_ok(w, capsys):
    (w.kb / 'protocols' / 'plain.md').write_text('# no scripts\n')
    code, out, err = w.run(capsys, raw_doc(std()), protocol='plain')
    assert code == 0 and w.yaml()['protocol'] == 'plain'


def test_main_fail_entry_and_protocol_both(w, capsys):
    lines = failed(w.run(capsys, raw_doc(std()), supports='nope', protocol='nope'), w, 'entry nope', 'protocol nope')
    assert len(lines) == 3


def test_main_cannot_write(w, capsys):
    target = w.root / 'no-dir' / 'out.yaml'
    code, out, err = w.run(capsys, raw_doc(std()), out=target)
    lines = err.splitlines()
    assert code == 1 and out == '' and lines[-1] == 'nothing written'
    assert lines[0].startswith(f'FAIL cannot write {target}: ') and 'No such file' in lines[0] and len(lines) == 2


def test_main_does_not_touch_existing_out_on_failure(w, capsys):
    w.out.write_text('keep')
    code, out, err = w.run(capsys, raw_doc(three()[:2]))
    assert code == 1 and w.out.read_text() == 'keep'


def test_main_success_message_after_table(w, capsys):
    code, out, err = w.run(capsys, raw_doc(std()))
    assert out.splitlines()[0].split('\t')[0] == 'label' and out.splitlines()[-1].startswith('TOTAL\t9\t')
    assert err.splitlines() == [f'written {w.out}']
