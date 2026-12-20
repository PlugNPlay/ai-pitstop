"""Tests for kb/tools/model_pick_run.py (protocol model-pick-counterfactual; contract: tests/MODEL_PICK_API.md).
Written before the implementation (TDD): the code agent makes them pass without editing this file.
Synthetic transcripts only (built in tmp_path), stdlib + pytest, no network. Costs are hand-computed:
unit k = 100_000 tokens of each kind; per k: opus 4.675, sonnet 2.805, haiku 0.935 USD (see mp_helpers.py)."""
import json, subprocess, sys

import pytest
from mp_helpers import (Lazy, FIX, HAIKU, KINDS, OPUS, SONNET, TOOLS, UNIT, line, mod, session, subagent, ts, user,
                        write_jsonl)

SINCE, UNTIL = '2026-11-01', '2026-12-01'


@pytest.fixture
def run():
    return Lazy('model_pick_run')


@pytest.fixture
def cfg(run):
    class Cfg:                                  # (prices, rules), loaded lazily inside the test body
        def __iter__(self):
            return iter((run.load_prices(FIX / 'prices.json'), run.load_rules(FIX / 'rules.json')))
    return Cfg()


def agg(run, cfg, root, since=SINCE, until=UNTIL, reference=OPUS):
    prices, rules = cfg
    return run.aggregate(root, prices, rules, reference, since, until)


def only(doc):
    assert len(doc['sessions']) == 1, doc['sessions']
    return doc['sessions'][0]


# ---- config loading ----
def test_load_prices_models_and_meta(run):
    p = run.load_prices(FIX / 'prices.json')
    assert p['date'] == '2026-12-01' and p['source'].startswith('https://')
    assert set(p['models']) == {OPUS, SONNET, HAIKU}            # '_source'/'_date' are not models
    assert p['models'][SONNET] == {'in': 3.0, 'cw5': 3.75, 'cw1h': 6.0, 'cr': 0.3, 'out': 15.0}


@pytest.mark.parametrize('body', ['not json', '[]', '{"claude-x": {"in": 1}}',
                                  '{"claude-x": {"in": "a", "cw5": 1, "cw1h": 1, "cr": 1, "out": 1}}'])
def test_load_prices_rejects_bad_files(run, tmp_path, body):
    f = tmp_path / 'p.json'; f.write_text(body)
    with pytest.raises(ValueError):
        run.load_prices(f)


@pytest.mark.parametrize('body', ['not json', '{}', '[{"regex": "(", "label": "x"}]', '[{"label": "x"}]', '[{"regex": "a"}]'])
def test_load_rules_rejects_bad_files(run, tmp_path, body):
    f = tmp_path / 'r.json'; f.write_text(body)
    with pytest.raises(ValueError):
        run.load_rules(f)


# ---- labels ----
def test_label_first_match_wins_and_group_refs(run):
    rules = run.load_rules(FIX / 'rules.json')
    assert run.label_for('TASK build now', rules) == 'task-build'      # rule 2 before rule 3
    assert run.label_for('TASK ', rules) == 'never-reached'            # only rule 3 matches
    assert run.label_for('ROLE:bo-tests do it', rules) == 'bo'         # rule 1 first; cut at '-'
    assert run.label_for('something else', rules) == 'main'            # no match


def test_label_order_is_file_order_not_specificity(run, tmp_path):
    f = tmp_path / 'r.json'
    f.write_text(json.dumps([{'regex': 'a', 'label': 'first'}, {'regex': 'abc', 'label': 'second'}]))
    assert run.label_for('abc', run.load_rules(f)) == 'first'


def test_label_uses_search_not_match(run, tmp_path):
    f = tmp_path / 'r.json'
    f.write_text(json.dumps([{'regex': 'needle', 'label': 'hit'}]))
    assert run.label_for('xx needle xx', run.load_rules(f)) == 'hit'


def test_label_cut_absent_keeps_whole_label(run, tmp_path):
    f = tmp_path / 'r.json'
    f.write_text(json.dumps([{'regex': '^(\\w+-\\w+)', 'label': '\\1'}]))
    assert run.load_rules(f) and run.label_for('bo-x go', run.load_rules(f)) == 'bo-x'


def test_first_user_text_list_content(run, cfg, tmp_path):
    root = tmp_path / 'r'
    first = {'type': 'user', 'timestamp': ts(), 'message': {'role': 'user', 'content': [
        {'type': 'tool_result', 'content': 'ignored'}, {'type': 'text', 'text': 'TASK listed'}]}}
    write_jsonl(root / 'p' / 's.jsonl', [first, line('m1', SONNET, ts())])
    assert only(agg(run, cfg, root))['label'] == 'task-listed'


def test_only_first_user_message_decides_label(run, cfg, tmp_path):
    root = tmp_path / 'r'
    write_jsonl(root / 'p' / 's.jsonl', [user('plain start'), user('TASK later'), line('m1', SONNET, ts())])
    assert only(agg(run, cfg, root))['label'] == 'main'


# ---- cost arms, exact values ----
def test_cost_arms_exact(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'hello', [line('m1', SONNET, ts(10, 10)), line('m2', HAIKU, ts(10, 11), k=2)])
    s = only(agg(run, cfg, root))
    assert s['cost_a'] == pytest.approx(1 * 2.805 + 2 * 0.935, abs=1e-9)    # 4.675
    assert s['cost_b'] == pytest.approx(3 * 4.675, abs=1e-9)               # 14.025 all at opus
    assert s['tokens_a'] == {k: 3 * UNIT for k in KINDS}
    assert s['unpriced_b'] == 0 and s['messages'] == 2 and s['label'] == 'main'


def test_each_kind_priced_with_its_own_rate(run, cfg, tmp_path):
    root = tmp_path / 'r'
    z = {'in': 0, 'cw5': 0, 'cw1h': 0, 'cr': 0, 'out': 0}
    session(root, 'p', 's', 'x', [
        line('m1', SONNET, ts(), **dict(z, **{'in': 1_000_000})),
        line('m2', SONNET, ts(), **dict(z, cw1h=1_000_000)),
        line('m3', SONNET, ts(), **dict(z, cr=2_000_000)),
        line('m4', SONNET, ts(), **dict(z, out=1_000_000))])
    s = only(agg(run, cfg, root))
    assert s['cost_a'] == pytest.approx(3.0 + 6.0 + 0.6 + 15.0, abs=1e-9)
    assert s['cost_b'] == pytest.approx(5.0 + 10.0 + 1.0 + 25.0, abs=1e-9)
    assert s['tokens_a'] == {'in': 1_000_000, 'cw5': 0, 'cw1h': 1_000_000, 'cr': 2_000_000, 'out': 1_000_000}


def test_price_tokens_function(run):
    rates = {'in': 3.0, 'cw5': 3.75, 'cw1h': 6.0, 'cr': 0.3, 'out': 15.0}
    assert run.price_tokens({'in': 1_000_000, 'cw5': 0, 'cw1h': 0, 'cr': 0, 'out': 500_000}, rates) == pytest.approx(10.5)
    assert run.price_tokens({k: 0 for k in KINDS}, rates) == 0


def test_cache_creation_without_split_counts_as_cw5(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [line('m1', SONNET, ts(), split=False)])   # cache_creation_input_tokens = 200k, no split
    s = only(agg(run, cfg, root))
    assert s['tokens_a']['cw5'] == 2 * UNIT and s['tokens_a']['cw1h'] == 0
    assert s['cost_a'] == pytest.approx(0.1 * (3 + 2 * 3.75 + 0.3 + 15), abs=1e-9)


def test_control_tokens_equal_in_both_arms(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [line('m1', SONNET, ts()), line('m2', HAIKU, ts(), k=3, cr=12345)])
    s = only(agg(run, cfg, root))
    assert s['tokens_a'] == s['tokens_b'] and s['tokens_a']['cr'] == UNIT + 12345


# ---- dedup / synthetic / unpriced ----
def test_duplicate_message_id_counted_once(run, cfg, tmp_path):
    root = tmp_path / 'r'
    m = line('m1', SONNET, ts())
    session(root, 'p', 's', 'x', [m, m, dict(m, timestamp=ts(10, 12)), line('m2', SONNET, ts())])
    s = only(agg(run, cfg, root))
    assert s['messages'] == 2 and s['cost_a'] == pytest.approx(2 * 2.805, abs=1e-9)


def test_same_id_in_different_sessions_counts_per_session(run, cfg, tmp_path):
    root = tmp_path / 'r'
    for n in 'ab':
        session(root, 'p', n, 'x', [line('m1', SONNET, ts())])
    doc = agg(run, cfg, root)
    assert len(doc['sessions']) == 2 and all(s['messages'] == 1 for s in doc['sessions'])


def test_synthetic_ignored_but_counted(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [line('m1', SONNET, ts()), line('m2', '<synthetic>', ts(), k=50)])
    doc = agg(run, cfg, root); s = only(doc)
    assert s['cost_a'] == pytest.approx(2.805, abs=1e-9) and s['unpriced_b'] == 0 and s['messages'] == 1
    assert doc['synthetic_messages'] == 1 and doc['unpriced_messages'] == 0


def test_synthetic_only_session_is_not_a_session(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [line('m1', '<synthetic>', ts())])
    doc = agg(run, cfg, root)
    assert doc['sessions'] == [] and doc['synthetic_messages'] == 1


def test_unpriced_model_reported_not_dropped_silently(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [line('m1', SONNET, ts()), line('m2', 'claude-future-9', ts(), k=2)])
    doc = agg(run, cfg, root); s = only(doc)
    assert doc['unpriced_messages'] == 1
    assert s['unpriced_b'] == pytest.approx(2 * 4.675, abs=1e-9)         # weighted at the reference price
    assert s['cost_a'] == pytest.approx(2.805, abs=1e-9) and s['cost_b'] == pytest.approx(4.675, abs=1e-9)
    assert s['tokens_a'] == s['tokens_b'] == {k: UNIT for k in KINDS}    # unpriced tokens leave both arms
    assert s['messages'] == 2


# ---- window ----
def test_window_since_inclusive_until_exclusive(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [
        line('before', SONNET, '2026-10-31T23:59:59.999Z'),
        line('at_since', SONNET, '2026-11-01T00:00:00.000Z'),
        line('inside', SONNET, '2026-11-15T12:00:00.000Z'),
        line('at_until', SONNET, '2026-12-01T00:00:00.000Z'),
        line('after', SONNET, '2026-12-01T00:00:00.001Z')])
    s = only(agg(run, cfg, root))
    assert s['messages'] == 2 and s['cost_a'] == pytest.approx(2 * 2.805, abs=1e-9)


def test_window_accepts_datetimes_and_offsets(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [line('a', SONNET, '2026-11-10T09:59:59Z'), line('b', SONNET, '2026-11-10T10:00:00Z'),
                                  line('c', SONNET, '2026-11-10T11:59:59Z'), line('d', SONNET, '2026-11-10T12:00:00Z')])
    doc = agg(run, cfg, root, since='2026-11-10T10:00:00Z', until='2026-11-10T12:00:00Z')
    assert only(doc)['messages'] == 2
    root2 = tmp_path / 'r2'                                  # 01:00+02:00 == 23:00Z of the previous day
    session(root2, 'p', 's', 'x', [line('a', SONNET, '2026-11-10T01:00:00+02:00')])
    assert agg(run, cfg, root2, since='2026-11-09T23:00:00Z', until='2026-11-09T23:00:01Z')['sessions'] != []
    assert agg(run, cfg, root2, since='2026-11-10', until='2026-11-11')['sessions'] == []


def test_session_without_message_in_window_is_omitted(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 'old', 'x', [line('m1', SONNET, '2026-01-01T00:00:00Z')])
    session(root, 'p', 'new', 'x', [line('m2', SONNET, ts())])
    assert len(agg(run, cfg, root)['sessions']) == 1


def test_parse_ts(run):
    from datetime import datetime, timezone
    assert run.parse_ts('2026-11-01') == datetime(2026, 11, 1, tzinfo=timezone.utc)
    assert run.parse_ts('2026-11-01T00:00:00.000Z') == datetime(2026, 11, 1, tzinfo=timezone.utc)
    assert run.parse_ts('2026-11-01T02:00:00+02:00') == datetime(2026, 11, 1, tzinfo=timezone.utc)
    for bad in ('', 'yesterday', '2026-13-01', None):
        with pytest.raises(ValueError):
            run.parse_ts(bad)


# ---- malformed ----
def test_malformed_lines_skipped_and_counted(run, cfg, tmp_path):
    root = tmp_path / 'r'
    bad_usage = line('bad1', SONNET, ts()); del bad_usage['message']['usage']
    no_id = line('x', SONNET, ts()); del no_id['message']['id']
    bad_ts = line('bad2', SONNET, 'not a time')
    neg = line('bad3', SONNET, ts(), **{'in': -5})
    session(root, 'p', 's', 'x', [line('m1', SONNET, ts()), '{"truncated": ', '[1, 2]', 'null', '', bad_usage, no_id, bad_ts,
                                  neg, line('m2', SONNET, ts())])
    doc = agg(run, cfg, root); s = only(doc)
    assert s['messages'] == 2 and s['cost_a'] == pytest.approx(2 * 2.805, abs=1e-9)
    assert doc['malformed_lines'] == 7     # truncated, [1,2], null, bad_usage, no_id, bad_ts, neg; the blank line is not counted


def test_other_line_types_are_neither_malformed_nor_counted(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [line('m1', SONNET, ts())], extra=[{'type': 'summary', 'summary': 's'}, {'type': 'system'}])
    doc = agg(run, cfg, root)
    assert doc['malformed_lines'] == 0 and only(doc)['messages'] == 1


def test_unreadable_file_does_not_crash(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [line('m1', SONNET, ts())])
    (root / 'p' / 'bin.jsonl').write_bytes(b'\xff\xfe\x00garbage\n')
    doc = agg(run, cfg, root)
    assert len(doc['sessions']) == 1 and doc['malformed_lines'] >= 1


# ---- subagents, files ----
def test_subagent_label_is_parent_label_plus_sub(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's1', 'ROLE:bo-tests go', [line('m1', SONNET, ts())])
    subagent(root, 'p', 's1', 'agent-aaa', [line('s1', HAIKU, ts(), k=2)], first='TASK ignored-own-prompt')
    session(root, 'p', 's2', 'plain', [line('m2', SONNET, ts())])
    subagent(root, 'p', 's2', 'agent-bbb', [line('s2', HAIKU, ts())])
    doc = agg(run, cfg, root)
    assert sorted(s['label'] for s in doc['sessions']) == ['bo', 'bo/sub', 'main', 'main/sub']
    sub = next(s for s in doc['sessions'] if s['label'] == 'bo/sub')
    assert sub['cost_a'] == pytest.approx(2 * 0.935, abs=1e-9) and sub['messages'] == 1


def test_subagent_without_parent_file_is_main_sub(run, cfg, tmp_path):
    root = tmp_path / 'r'
    subagent(root, 'p', 'gone', 'agent-x', [line('m1', HAIKU, ts())])
    assert only(agg(run, cfg, root))['label'] == 'main/sub'


def test_walks_all_projects_and_ignores_other_files(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p1', 'a', 'x', [line('m1', SONNET, ts())])
    session(root, 'p2', 'a', 'x', [line('m1', SONNET, ts())])      # same session name + message id in another project
    (root / 'p1' / 'notes.txt').write_text('{}')
    doc = agg(run, cfg, root)
    assert len(doc['sessions']) == 2 and doc['files'] == 2
    assert len({s['id'] for s in doc['sessions']}) == 2


def test_session_ids_are_hashes_not_paths(run, cfg, tmp_path):
    root = tmp_path / 'secret-root'
    session(root, 'proj-private', 'sess-private', 'my private prompt text', [line('m1', SONNET, ts())])
    doc = agg(run, cfg, root)
    text = json.dumps(doc, default=str)
    for leak in ('secret-root', 'proj-private', 'sess-private', 'my private prompt text', str(tmp_path)):
        assert leak not in text
    assert len(only(doc)['id']) == 12 and int(only(doc)['id'], 16) >= 0


def test_session_id_stable_across_runs(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [line('m1', SONNET, ts())])
    assert only(agg(run, cfg, root))['id'] == only(agg(run, cfg, root))['id']


def test_doc_metadata(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 'a', 'x', [line('m1', SONNET, ts(), version='2.1.330'), line('m2', SONNET, ts(), version='2.1.330')])
    session(root, 'p', 'b', 'x', [line('m3', SONNET, ts(), version='2.1.331')])
    doc = agg(run, cfg, root)
    assert doc['schema'] == 1 and doc['reference'] == OPUS and doc['prices_date'] == '2026-12-01'
    assert doc['prices_models'] == sorted([HAIKU, OPUS, SONNET])
    assert doc['window'] == {'since': '2026-11-01T00:00:00+00:00', 'until': '2026-12-01T00:00:00+00:00'}
    assert doc['versions'] == {'2.1.330': 2, '2.1.331': 1}               # per message counted once
    assert doc['files'] == 2


def test_reference_other_than_default(run, cfg, tmp_path):
    root = tmp_path / 'r'
    session(root, 'p', 's', 'x', [line('m1', HAIKU, ts())])
    s = only(agg(run, cfg, root, reference=SONNET))
    assert s['cost_b'] == pytest.approx(2.805, abs=1e-9) and s['cost_a'] == pytest.approx(0.935, abs=1e-9)


def test_aggregate_rejects_unknown_reference(run, cfg, tmp_path):
    with pytest.raises(ValueError, match='reference'):
        agg(run, cfg, tmp_path / 'does-not-exist', reference='claude-nope')


# ---- CLI ----
def cli(*args):
    assert (TOOLS / 'model_pick_run.py').exists(), 'model_pick_run.py does not exist yet (red)'
    return subprocess.run([sys.executable, '-I', str(TOOLS / 'model_pick_run.py'), *args], capture_output=True, text=True,
                          timeout=60)


def base_args(root, out, **over):
    a = {'--root': str(root), '--prices': str(FIX / 'prices.json'), '--rules': str(FIX / 'rules.json'), '--since': SINCE,
         '--until': UNTIL, '--out': str(out)}
    a.update(over)
    return [x for kv in a.items() for x in kv]


def test_cli_writes_raw_json(tmp_path):
    root = tmp_path / 'r'; out = tmp_path / 'raw.json'
    session(root, 'p', 's', 'x', [line('m1', SONNET, ts())])
    p = cli(*base_args(root, out))
    assert p.returncode == 0, p.stderr
    assert p.stderr.strip().splitlines()[-1] == f'written {out}'
    doc = json.loads(out.read_text())
    assert doc['reference'] == OPUS and len(doc['sessions']) == 1 and 'FAIL' not in p.stderr


def test_cli_missing_reference_fails_before_parsing(tmp_path):
    out = tmp_path / 'raw.json'
    root = tmp_path / 'no-such-dir'                 # would FAIL on its own: proves the reference check comes first
    p = cli(*base_args(root, out, **{'--reference': 'claude-nope'}))
    assert p.returncode == 1 and not out.exists()
    fails = [l for l in p.stderr.splitlines() if l.startswith('FAIL')]
    assert len(fails) == 1 and 'reference' in fails[0] and 'claude-nope' in fails[0]


def test_cli_reference_default_is_opus_id(tmp_path):
    prices = tmp_path / 'p.json'                    # prices without opus: the default reference must be the opus id
    prices.write_text(json.dumps({'_date': 'd', '_source': 's', SONNET: {'in': 1, 'cw5': 1, 'cw1h': 1, 'cr': 1, 'out': 1}}))
    out = tmp_path / 'raw.json'
    p = cli(*base_args(tmp_path / 'r', out, **{'--prices': str(prices)}))
    assert p.returncode == 1 and 'FAIL' in p.stderr and OPUS in p.stderr and not out.exists()


@pytest.mark.parametrize('over, msg', [
    ({'--root': 'NOPE'}, 'root'), ({'--since': 'yesterday'}, 'since'), ({'--until': 'x'}, 'until'),
    ({'--prices': 'NOPE'}, 'prices'), ({'--rules': 'NOPE'}, 'rules')])
def test_cli_bad_inputs_fail_cleanly(tmp_path, over, msg):
    root = tmp_path / 'r'; session(root, 'p', 's', 'x', [line('m1', SONNET, ts())]); out = tmp_path / 'raw.json'
    over = {k: (str(tmp_path / 'missing') if v == 'NOPE' else v) for k, v in over.items()}
    p = cli(*base_args(root, out, **over))
    assert p.returncode == 1 and not out.exists() and 'Traceback' not in p.stderr
    assert any(l.startswith('FAIL') and msg in l for l in p.stderr.splitlines()), p.stderr


def test_cli_empty_root_still_writes_zero_sessions(tmp_path):
    root = tmp_path / 'r'; root.mkdir(); out = tmp_path / 'raw.json'
    p = cli(*base_args(root, out))
    assert p.returncode == 0 and json.loads(out.read_text())['sessions'] == []     # the report decides (sessions >= 3)


def test_main_returns_exit_code_in_process(run, tmp_path, capsys):
    root = tmp_path / 'r'; out = tmp_path / 'raw.json'
    session(root, 'p', 's', 'x', [line('m1', SONNET, ts())])
    assert run.main(base_args(root, out)) == 0 and out.exists()
    out.unlink()
    assert run.main(base_args(root, out, **{'--reference': 'claude-nope'})) == 1 and not out.exists()
    assert 'FAIL' in capsys.readouterr().err
