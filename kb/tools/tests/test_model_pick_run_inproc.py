"""In-process tests for kb/tools/model_pick_run.py: the module is imported normally (conftest.py puts kb/tools on sys.path),
so coverage and mutmut see it. Complements test_model_pick_run.py (subprocess smoke tests). Synthetic data only."""
import hashlib, json, re, sys
from datetime import datetime, timezone

import pytest
from mp_helpers import FIX, HAIKU, KINDS, OPUS, SONNET, UNIT, PER_K, line, session, subagent, ts, user, write_jsonl

from kb.tools import model_pick_run as r

SINCE, UNTIL = r.parse_ts('2026-11-01'), r.parse_ts('2026-12-01')


def jf(tmp_path, body, name='f.json'):
    f = tmp_path / name
    f.write_text(body if isinstance(body, str) else json.dumps(body))
    return f


# ---- parse_ts ----
@pytest.mark.parametrize('s,expect', [
    ('2026-11-01', datetime(2026, 11, 1, tzinfo=timezone.utc)),
    ('  2026-11-01  ', datetime(2026, 11, 1, tzinfo=timezone.utc)),
    ('2026-11-10T10:00:00Z', datetime(2026, 11, 10, 10, tzinfo=timezone.utc)),
    ('2026-11-10T10:00:00z', datetime(2026, 11, 10, 10, tzinfo=timezone.utc)),
    ('2026-11-10T10:00:00', datetime(2026, 11, 10, 10, tzinfo=timezone.utc)),
    ('2026-11-10T10:00:00+02:00', datetime(2026, 11, 10, 8, tzinfo=timezone.utc)),
    ('2026-11-10T10:00:00.5Z', datetime(2026, 11, 10, 10, 0, 0, 500000, tzinfo=timezone.utc)),
    ('2026-11-10T10:00:00.123Z', datetime(2026, 11, 10, 10, 0, 0, 123000, tzinfo=timezone.utc)),
    ('2026-11-10T10:00:00.123456789Z', datetime(2026, 11, 10, 10, 0, 0, 123456, tzinfo=timezone.utc)),
])
def test_parse_ts_ok(s, expect):
    t = r.parse_ts(s)
    assert t == expect and t.utcoffset().total_seconds() == 0


@pytest.mark.parametrize('bad', [None, 5, '', 'garbage', '2026-13-45'])
def test_parse_ts_rejects(bad):
    with pytest.raises(ValueError):
        r.parse_ts(bad)


def test_parse_ts_message_for_non_string():
    with pytest.raises(ValueError, match="not a timestamp: None"):
        r.parse_ts(None)


# ---- load_prices / load_rules ----
def test_load_prices_in_process(tmp_path):
    p = r.load_prices(FIX / 'prices.json')
    assert set(p) == {'models', 'date', 'source'} and p['date'] == '2026-12-01'
    assert p['models'][HAIKU] == {'in': 1.0, 'cw5': 1.25, 'cw1h': 2.0, 'cr': 0.1, 'out': 5.0}
    assert list(p['models'][HAIKU]) == list(KINDS)
    f = jf(tmp_path, {'m': {'in': 1, 'cw5': 2, 'cw1h': 3, 'cr': 4, 'out': 5, 'extra': 'x'}})
    assert r.load_prices(f) == {'models': {'m': {'in': 1, 'cw5': 2, 'cw1h': 3, 'cr': 4, 'out': 5}}, 'date': '', 'source': ''}


def test_load_prices_errors(tmp_path):
    with pytest.raises(ValueError, match='^not JSON: '):
        r.load_prices(jf(tmp_path, 'nope'))
    with pytest.raises(ValueError, match='^prices file is not a JSON object$'):
        r.load_prices(jf(tmp_path, '[]'))
    with pytest.raises(ValueError, match='^model m: needs a number for each of in, cw5, cw1h, cr, out$'):
        r.load_prices(jf(tmp_path, {'m': {'in': 1}}))
    with pytest.raises(ValueError, match='model m'):
        r.load_prices(jf(tmp_path, {'m': 5}))
    for k in KINDS:
        d = {x: 1 for x in KINDS}; del d[k]
        with pytest.raises(ValueError):
            r.load_prices(jf(tmp_path, {'m': d}))
    with pytest.raises(ValueError):                     # bool is not a number
        r.load_prices(jf(tmp_path, {'m': {**{x: 1 for x in KINDS}, 'out': True}}))
    with pytest.raises(OSError):
        r.load_prices(tmp_path / 'missing.json')


def test_load_prices_underscore_keys_skipped_even_if_odd(tmp_path):
    p = r.load_prices(jf(tmp_path, {'_x': 'whatever', '_date': 7, 'm': {x: 2.5 for x in KINDS}}))
    assert list(p['models']) == ['m'] and p['date'] == '7'


def test_load_rules(tmp_path):
    rules = r.load_rules(FIX / 'rules.json')
    assert len(rules) == 3 and [x[1] for x in rules] == ['\\1-\\2', 'task-\\1', 'never-reached']
    assert [x[2] for x in rules] == ['-', None, None] and rules[0][0].pattern == '^ROLE:([a-z]+)-([a-z]+)'


def test_load_rules_errors(tmp_path):
    with pytest.raises(ValueError, match='^not JSON: '):
        r.load_rules(jf(tmp_path, '{'))
    with pytest.raises(ValueError, match='^rules file is not a JSON list$'):
        r.load_rules(jf(tmp_path, '{}'))
    with pytest.raises(ValueError, match='^rule 1: needs string "regex" and "label"$'):
        r.load_rules(jf(tmp_path, [{'regex': 'a', 'label': 'b'}, {'regex': 'a'}]))
    with pytest.raises(ValueError, match='rule 0'):
        r.load_rules(jf(tmp_path, [{'label': 'b'}]))
    with pytest.raises(ValueError, match='rule 0'):
        r.load_rules(jf(tmp_path, ['x']))
    with pytest.raises(ValueError, match='^rule 0: bad regex: '):
        r.load_rules(jf(tmp_path, [{'regex': '(', 'label': 'b'}]))
    assert r.load_rules(jf(tmp_path, [])) == []


# ---- label_for / price_tokens ----
def test_label_for():
    rules = r.load_rules(FIX / 'rules.json')
    assert r.label_for('ROLE:bo-writer', rules) == 'bo'
    assert r.label_for('TASK build', rules) == 'task-build'
    assert r.label_for('TASK ', rules) == 'never-reached'
    assert r.label_for('zzz', rules) == 'main'
    assert r.label_for('zzz', []) == 'main'
    assert r.label_for('say TASK x', rules) == 'main'
    assert r.label_for('xx abc', [(re.compile('abc'), 'L', None)]) == 'L'      # re.search, not match
    assert r.label_for('a-b', [(re.compile('(.)-(.)'), '\\2+\\1', None)]) == 'b+a'
    assert r.label_for('a-b', [(re.compile('(.)-(.)'), '\\1-\\2', '-')]) == 'a'
    assert r.label_for('abab', [(re.compile('a'), 'x-y-z', '-')]) == 'x'
    assert r.label_for('a', [(re.compile('a'), 'x-y', '')]) == 'x-y'


def test_price_tokens():
    tok = {'in': 1_000_000, 'cw5': 2_000_000, 'cw1h': 3_000_000, 'cr': 4_000_000, 'out': 5_000_000}
    rates = {'in': 1, 'cw5': 10, 'cw1h': 100, 'cr': 1000, 'out': 10000}
    assert r.price_tokens(tok, rates) == 1 + 20 + 300 + 4000 + 50000
    assert r.price_tokens({k: 0 for k in KINDS}, rates) == 0


# ---- first_user_text ----
@pytest.mark.parametrize('entry,expect', [
    ({'message': {'content': 'hello'}}, 'hello'),
    ({'message': {'content': [{'type': 'text', 'text': 'blk'}]}}, 'blk'),
    ({'message': {'content': [{'type': 'image'}, 'str', {'type': 'text', 'text': 5}, {'type': 'text', 'text': 'late'},
                              {'type': 'text', 'text': 'later'}]}}, 'late'),
    ({'message': {'content': [{'text': 'no type'}]}}, ''),
    ({'message': {'content': []}}, ''),
    ({'message': {'content': 5}}, ''),
    ({'message': {'content': None}}, ''),
    ({'message': {}}, ''),
    ({'message': 'str'}, ''),
    ({}, ''),
])
def test_first_user_text(entry, expect):
    assert r.first_user_text(entry) == expect


# ---- count / message_of ----
def test_count():
    assert r.count({'a': 0}, 'a') == 0 and r.count({'a': 7}, 'a') == 7
    for bad in ({}, {'a': -1}, {'a': 1.0}, {'a': '1'}, {'a': True}, {'a': None}):
        with pytest.raises(ValueError, match='^a$'):
            r.count(bad, 'a')


def entry(**over):
    e = line('m1', SONNET, ts(), 1, version='2.1.9')
    e.update(over)
    return e


def test_message_of_split_and_version():
    mid, model, t, tokens, version = r.message_of(line('m1', HAIKU, ts(day=3, hour=4, minute=5), 2, version='9.9'))
    assert (mid, model, version) == ('m1', HAIKU, '9.9')
    assert t == datetime(2026, 11, 3, 4, 5, tzinfo=timezone.utc)
    assert tokens == {k: 2 * UNIT for k in KINDS}


def test_message_of_cw_split_values_distinct():
    e = line('m', SONNET, ts(), 1, **{'cw5': 11, 'cw1h': 22, 'in': 1, 'cr': 3, 'out': 4})
    assert r.message_of(e)[3] == {'in': 1, 'cw5': 11, 'cw1h': 22, 'cr': 3, 'out': 4}


def test_message_of_no_split_uses_total_as_cw5():
    e = line('m', SONNET, ts(), 1, split=False, **{'cw5': 11, 'cw1h': 22})
    assert r.message_of(e)[3]['cw5'] == 33 and r.message_of(e)[3]['cw1h'] == 0
    e = line('m', SONNET, ts(), 1, **{'cw5': 11, 'cw1h': 22}); e['message']['usage']['cache_creation'] = 'x'
    assert r.message_of(e)[3]['cw5'] == 33


def test_message_of_split_missing_one_field_is_malformed():
    for drop in ('ephemeral_5m_input_tokens', 'ephemeral_1h_input_tokens'):
        e = line('m', SONNET, ts()); del e['message']['usage']['cache_creation'][drop]
        with pytest.raises(ValueError):
            r.message_of(e)


def test_message_of_version_not_string_is_none():
    assert r.message_of(entry(version=5))[4] is None
    e = entry(); del e['version']
    assert r.message_of(e)[4] is None


@pytest.mark.parametrize('mutate,msg', [
    (lambda e: e.pop('message'), 'id/model'),
    (lambda e: e.update(message='x'), 'id/model'),
    (lambda e: e['message'].pop('id'), 'id/model'),
    (lambda e: e['message'].update(id=5), 'id/model'),
    (lambda e: e['message'].pop('model'), 'id/model'),
    (lambda e: e['message'].update(model=None), 'id/model'),
    (lambda e: e['message'].pop('usage'), 'usage'),
    (lambda e: e['message'].update(usage=[]), 'usage'),
    (lambda e: e['message']['usage'].pop('input_tokens'), 'input_tokens'),
    (lambda e: e['message']['usage'].pop('output_tokens'), 'output_tokens'),
    (lambda e: e['message']['usage'].pop('cache_read_input_tokens'), 'cache_read_input_tokens'),
    (lambda e: e['message']['usage'].update(output_tokens=-1), 'output_tokens'),
    (lambda e: e.pop('timestamp'), 'not a timestamp'),
    (lambda e: e.update(timestamp='junk'), 'Invalid isoformat|isoformat|Invalid'),
])
def test_message_of_malformed(mutate, msg):
    e = entry(); mutate(e)
    with pytest.raises(ValueError, match=msg):
        r.message_of(e)


# ---- read_session ----
def rs(tmp_path, items, since=SINCE, until=UNTIL):
    return r.read_session(write_jsonl(tmp_path / 's.jsonl', items), since, until)


def test_read_session_messages_exact(tmp_path):
    s = rs(tmp_path, [user('first'), user('second'), line('a', SONNET, ts(10), 1, version='7'), line('b', HAIKU, ts(11), 2)])
    assert set(s) == {'first_user_text', 'messages', 'malformed', 'synthetic'}
    assert s['first_user_text'] == 'first' and s['malformed'] == 0 and s['synthetic'] == 0
    a, b = s['messages']
    assert set(a) == {'id', 'model', 'ts', 'tokens', 'version'}
    assert a == {'id': 'a', 'model': SONNET, 'ts': r.parse_ts(ts(10)), 'tokens': {k: UNIT for k in KINDS}, 'version': '7'}
    assert b['id'] == 'b' and b['model'] == HAIKU and b['tokens']['out'] == 2 * UNIT and b['version'] == '2.1.330'


def test_read_session_no_user_and_empty_user(tmp_path):
    assert rs(tmp_path, [line('a', SONNET, ts())])['first_user_text'] == ''
    assert rs(tmp_path, [])['first_user_text'] == '' and rs(tmp_path, [])['messages'] == []
    u = {'type': 'user', 'message': {'content': 5}}                      # user content neither str nor list
    assert rs(tmp_path, [u, user('later')])['first_user_text'] == ''     # first user line decides, even if it has no text
    assert rs(tmp_path, [{'type': 'user', 'message': {'content': []}}])['first_user_text'] == ''


def test_read_session_malformed_counting(tmp_path):
    bad = entry(); del bad['message']['id']
    items = ['not json', '[1, 2]', '"str"', '', '   ', bad, {'type': 'summary'}, {'type': 'system'}, {'no': 'type'},
             line('ok', SONNET, ts())]
    s = rs(tmp_path, items)
    assert s['malformed'] == 4 and len(s['messages']) == 1 and s['synthetic'] == 0


def test_read_session_dedupe_window_synthetic(tmp_path):
    s = rs(tmp_path, [
        line('a', SONNET, ts(10)), line('a', HAIKU, ts(11)),                        # duplicate: first wins
        line('old', SONNET, '2026-10-31T23:59:59.999Z'), line('lo', SONNET, '2026-11-01T00:00:00Z'),
        line('hi', SONNET, '2026-12-01T00:00:00Z'), line('last', SONNET, '2026-11-30T23:59:59Z'),
        line('syn', '<synthetic>', ts(12)), line('syn', '<synthetic>', ts(12)), line('syn2', '<synthetic>', ts(13)),
        line('syn_out', '<synthetic>', '2026-10-01T00:00:00Z'),
    ])
    assert [m['id'] for m in s['messages']] == ['a', 'lo', 'last'] and s['messages'][0]['model'] == SONNET
    assert s['synthetic'] == 2 and s['malformed'] == 0


def test_read_session_duplicate_outside_window_first_wins(tmp_path):
    s = rs(tmp_path, [line('a', SONNET, '2026-10-01T00:00:00Z'), line('a', SONNET, ts(10))])
    assert s['messages'] == []


def test_read_session_malformed_dup_not_deduped(tmp_path):
    bad = line('a', SONNET, ts()); bad['message']['usage']['output_tokens'] = -1
    s = rs(tmp_path, [bad, line('a', SONNET, ts())])
    assert s['malformed'] == 1 and len(s['messages']) == 1


def test_read_session_user_after_assistant_still_first_user(tmp_path):
    s = rs(tmp_path, [line('a', SONNET, ts()), user('late')])
    assert s['first_user_text'] == 'late'


def test_read_session_undecodable_bytes(tmp_path):
    f = tmp_path / 'b.jsonl'
    f.write_bytes(b'\xff\xfe garbage\n' + json.dumps(line('a', SONNET, ts())).encode() + b'\n')
    s = r.read_session(f, SINCE, UNTIL)
    assert s['malformed'] == 1 and len(s['messages']) == 1


def test_read_session_unreadable_file(tmp_path):
    for p in (tmp_path / 'missing.jsonl', tmp_path):                   # not found / is a directory
        s = r.read_session(p, SINCE, UNTIL)
        assert s == {'first_user_text': '', 'messages': [], 'malformed': 1, 'synthetic': 0}


# ---- jsonl_files / subdirs ----
def test_jsonl_files_and_subdirs(tmp_path):
    for n in ('b.jsonl', 'a.jsonl', 'c.txt', 'd.jsonl.bak'):
        (tmp_path / n).write_text('x')
    (tmp_path / 'dir.jsonl').mkdir(); (tmp_path / 'zdir').mkdir(); (tmp_path / 'adir').mkdir()
    assert r.jsonl_files(tmp_path) == [str(tmp_path / 'a.jsonl'), str(tmp_path / 'b.jsonl')]
    assert [e.name for e in r.subdirs(tmp_path)] == ['adir', 'dir.jsonl', 'zdir']
    assert r.jsonl_files(tmp_path / 'nope') == [] and r.jsonl_files(tmp_path / 'a.jsonl') == []


# ---- session_entry ----
def prices():
    return r.load_prices(FIX / 'prices.json')


def msg(model, k=1, **kinds):
    t = {x: k * UNIT for x in KINDS}; t.update(kinds)
    return {'id': 'x', 'model': model, 'ts': SINCE, 'tokens': t, 'version': None}


def test_session_entry_exact():
    e = r.session_entry('proj/a.jsonl', 'lab', [msg(SONNET, 1), msg(HAIKU, 2)], prices(), OPUS)
    assert set(e) == {'id', 'label', 'messages', 'tokens_a', 'tokens_b', 'cost_a', 'cost_b', 'unpriced_b'}
    assert e['id'] == hashlib.sha256(b'proj/a.jsonl').hexdigest()[:12] and len(e['id']) == 12
    assert e['label'] == 'lab' and e['messages'] == 2
    assert e['tokens_a'] == e['tokens_b'] == {k: 3 * UNIT for k in KINDS}
    assert e['cost_a'] == pytest.approx(PER_K[SONNET] + 2 * PER_K[HAIKU])
    assert e['cost_b'] == pytest.approx(3 * PER_K[OPUS]) and e['unpriced_b'] == 0.0


def test_session_entry_unpriced_accumulates_and_excluded_from_tokens():
    ms = [msg('claude-unknown', 1), msg(SONNET, 1), msg('claude-other', 2)]
    e = r.session_entry('p/a.jsonl', 'l', ms, prices(), OPUS)
    assert e['messages'] == 3
    assert e['unpriced_b'] == pytest.approx(3 * PER_K[OPUS])             # two unpriced messages add up
    assert e['tokens_a'] == e['tokens_b'] == {k: UNIT for k in KINDS}
    assert e['cost_a'] == pytest.approx(PER_K[SONNET]) and e['cost_b'] == pytest.approx(PER_K[OPUS])


def test_session_entry_tokens_per_kind_distinct():
    m = msg(SONNET, 1, **{'in': 1, 'cw5': 2, 'cw1h': 3, 'cr': 4, 'out': 5})
    e = r.session_entry('p', 'l', [m, m], prices(), OPUS)
    assert e['tokens_a'] == e['tokens_b'] == {'in': 2, 'cw5': 4, 'cw1h': 6, 'cr': 8, 'out': 10}


# ---- aggregate ----
def agg(root, since='2026-11-01', until='2026-12-01', reference=OPUS):
    return r.aggregate(root, prices(), r.load_rules(FIX / 'rules.json'), reference, since, until)


def test_aggregate_reference_checked_first(tmp_path):
    with pytest.raises(ValueError, match='^reference claude-nope not in prices$'):
        agg(tmp_path / 'does-not-exist', reference='claude-nope')


def test_aggregate_empty_root(tmp_path):
    d = agg(tmp_path)
    assert d == {'schema': 1, 'window': {'since': '2026-11-01T00:00:00+00:00', 'until': '2026-12-01T00:00:00+00:00'},
                 'reference': OPUS, 'prices_models': [HAIKU, OPUS, SONNET], 'prices_date': '2026-12-01', 'files': 0,
                 'malformed_lines': 0, 'synthetic_messages': 0, 'unpriced_messages': 0, 'versions': {}, 'sessions': []}


def test_aggregate_accumulates_over_files(tmp_path):
    session(tmp_path, 'p1', 's1', 'TASK a', [line('a1', SONNET, ts(), 1, version='1.0'), line('a2', 'claude-x', ts(), 1, version='1.0'),
                                          line('s1', '<synthetic>', ts()), line('a1', SONNET, ts())], extra=['junk'])
    session(tmp_path, 'p1', 's2', 'TASK b', [line('b1', HAIKU, ts(), 2, version='2.0'), line('b2', 'claude-y', ts(), 1, version=None),
                                          line('b3', 'claude-y', ts(), 1, version='1.0'), line('s2', '<synthetic>', ts()),
                                          line('s3', '<synthetic>', ts())], extra=['junk', 'junk2'])
    session(tmp_path, 'p2', 's3', 'zzz', [line('c1', OPUS, ts(), 1, version='2.0'), line('c2', SONNET, ts(), 1, version='2.0')], extra=['{'])
    d = agg(tmp_path)
    assert d['files'] == 3 and d['malformed_lines'] == 4 and d['synthetic_messages'] == 3
    assert d['unpriced_messages'] == 3                                        # a2, b2, b3
    assert d['versions'] == {'1.0': 3, '2.0': 3}                              # b2: version None -> not counted
    assert len(d['sessions']) == 3 and [s['id'] for s in d['sessions']] == sorted(s['id'] for s in d['sessions'])
    by = {s['label']: s for s in d['sessions']}
    assert set(by) == {'task-a', 'task-b', 'main'}
    assert by['task-a']['messages'] == 2 and by['task-b']['messages'] == 3
    assert by['task-a']['unpriced_b'] == pytest.approx(PER_K[OPUS]) and by['task-b']['unpriced_b'] == pytest.approx(2 * PER_K[OPUS])
    assert by['task-b']['cost_a'] == pytest.approx(2 * PER_K[HAIKU])
    assert by['main']['cost_a'] == pytest.approx(PER_K[OPUS] + PER_K[SONNET]) and by['main']['cost_b'] == pytest.approx(2 * PER_K[OPUS])


def test_aggregate_session_ids_from_relative_path(tmp_path):
    session(tmp_path, 'proj', 's1', 'x', [line('a', SONNET, ts())])
    subagent(tmp_path, 'proj', 's1', 'ag', [line('b', SONNET, ts())])
    ids = {s['id'] for s in agg(tmp_path)['sessions']}
    assert ids == {hashlib.sha256(b'proj/s1.jsonl').hexdigest()[:12],
                   hashlib.sha256(b'proj/s1/subagents/ag.jsonl').hexdigest()[:12]}


def test_aggregate_subagent_labels(tmp_path):
    session(tmp_path, 'p', 'with', 'TASK w', [line('a', SONNET, ts())])
    subagent(tmp_path, 'p', 'with', 'x1', [line('b', SONNET, ts())], first='TASK ignored')
    subagent(tmp_path, 'p', 'orphan', 'x2', [line('c', SONNET, ts())], first='TASK ignored')
    (tmp_path / 'p' / 'other').mkdir()                                       # session dir without subagents folder
    d = agg(tmp_path)
    assert sorted(s['label'] for s in d['sessions']) == ['main/sub', 'task-w', 'task-w/sub']
    assert d['files'] == 3


def test_aggregate_files_without_messages_counted_but_no_session(tmp_path):
    session(tmp_path, 'p', 's1', 'x', [line('a', SONNET, '2026-10-01T00:00:00Z'), line('s', '<synthetic>', ts())])
    d = agg(tmp_path)
    assert d['files'] == 1 and d['sessions'] == [] and d['synthetic_messages'] == 1


def test_aggregate_window_and_ignored_files(tmp_path):
    session(tmp_path, 'p', 's1', 'x', [line('a', SONNET, '2026-11-15T00:00:00Z'), line('b', SONNET, '2026-11-20T00:00:00Z')])
    (tmp_path / 'p' / 'notes.txt').write_text('x')
    (tmp_path / 'loose.jsonl').write_text('x')                               # file directly in root: not a project
    d = agg(tmp_path, since='2026-11-16', until='2026-12-01')
    assert d['files'] == 1 and d['sessions'][0]['messages'] == 1
    assert d['window'] == {'since': '2026-11-16T00:00:00+00:00', 'until': '2026-12-01T00:00:00+00:00'}


# ---- main ----
def run_main(tmp_path, capsys, **over):
    out = tmp_path / 'out.json'
    args = {'root': str(tmp_path / 'root'), 'prices': str(FIX / 'prices.json'), 'rules': str(FIX / 'rules.json'),
            'since': '2026-11-01', 'until': '2026-12-01', 'out': str(out)}
    args.update(over)
    code = r.main([x for k, v in args.items() for x in (f'--{k}', v)])
    return code, capsys.readouterr().err, out


def test_main_success(tmp_path, capsys):
    session(tmp_path / 'root', 'p', 's1', 'TASK a', [line('a', SONNET, ts())])
    code, err, out = run_main(tmp_path, capsys)
    text = out.read_text()
    assert code == 0 and err == f'written {out}\n'
    assert text.endswith('}\n') and text.startswith('{\n "schema": 1')            # indent=1
    d = json.loads(text)
    assert d['reference'] == OPUS and d['sessions'][0]['label'] == 'task-a'
    assert 'TASK' not in text and str(tmp_path) not in text


def test_main_reference_option(tmp_path, capsys):
    session(tmp_path / 'root', 'p', 's1', 'x', [line('a', SONNET, ts())])
    code, err, out = run_main(tmp_path, capsys, reference=SONNET)
    d = json.loads(out.read_text())
    assert code == 0 and d['reference'] == SONNET and d['sessions'][0]['cost_b'] == pytest.approx(PER_K[SONNET])


def test_default_reference_and_kinds():
    assert r.DEFAULT_REFERENCE == OPUS and r.KINDS == KINDS


def test_main_default_reference_is_opus(tmp_path, capsys):
    (tmp_path / 'root').mkdir()
    code, err, out = run_main(tmp_path, capsys)
    assert code == 0 and json.loads(out.read_text())['reference'] == OPUS


def fails(code, err, out, *parts):
    assert code == 1 and err.startswith('FAIL ') and err.count('\n') == 1 and not out.exists(), err
    for p in parts:
        assert p in err, err


def test_main_fail_reference(tmp_path, capsys):
    (tmp_path / 'root').mkdir()
    code, err, out = run_main(tmp_path, capsys, reference='claude-nope')
    fails(code, err, out, 'reference claude-nope is not a model in the prices file')


def test_main_fail_prices(tmp_path, capsys):
    (tmp_path / 'root').mkdir()
    code, err, out = run_main(tmp_path, capsys, prices=str(tmp_path / 'nope.json'))
    fails(code, err, out, f'prices {tmp_path / "nope.json"}: ')
    bad = jf(tmp_path, 'x')
    code, err, out = run_main(tmp_path, capsys, prices=str(bad))
    fails(code, err, out, f'prices {bad}: not JSON')


def test_main_fail_rules(tmp_path, capsys):
    (tmp_path / 'root').mkdir()
    code, err, out = run_main(tmp_path, capsys, rules=str(tmp_path / 'nope.json'))
    fails(code, err, out, f'rules {tmp_path / "nope.json"}: ')
    bad = jf(tmp_path, '{}')
    code, err, out = run_main(tmp_path, capsys, rules=str(bad))
    fails(code, err, out, f'rules {bad}: rules file is not a JSON list')


def test_main_fail_since_until(tmp_path, capsys):
    (tmp_path / 'root').mkdir()
    code, err, out = run_main(tmp_path, capsys, since='garbage')
    fails(code, err, out, "since 'garbage': ")
    code, err, out = run_main(tmp_path, capsys, until='junk')
    fails(code, err, out, "until 'junk': ")


def test_main_fail_root(tmp_path, capsys):
    code, err, out = run_main(tmp_path, capsys)
    fails(code, err, out, f'root {tmp_path / "root"}: not a directory')


def test_main_check_order(tmp_path, capsys):
    code, err, out = run_main(tmp_path, capsys, prices=str(tmp_path / 'nope.json'), reference='claude-nope')
    fails(code, err, out, 'prices ')
    code, err, out = run_main(tmp_path, capsys, reference='claude-nope', rules=str(tmp_path / 'nope.json'))
    fails(code, err, out, 'reference ')
    code, err, out = run_main(tmp_path, capsys, rules=str(tmp_path / 'nope.json'), since='x')
    fails(code, err, out, 'rules ')
    code, err, out = run_main(tmp_path, capsys, since='x')                    # root also missing
    fails(code, err, out, 'since ')


def test_main_cannot_write(tmp_path, capsys):
    (tmp_path / 'root').mkdir()
    target = tmp_path / 'no-dir' / 'out.json'
    code, err, out = run_main(tmp_path, capsys, out=str(target))
    assert code == 1 and err.startswith(f'FAIL cannot write {target}: ') and 'No such file' in err and err.count('\n') == 1


def test_main_missing_required_arg(tmp_path):
    with pytest.raises(SystemExit) as e:
        r.main(['--root', str(tmp_path)])
    assert e.value.code == 2


def test_main_argv_none_uses_sys_argv(tmp_path, capsys, monkeypatch):
    (tmp_path / 'root').mkdir()
    monkeypatch.setattr(sys, 'argv', ['x', '--root', str(tmp_path / 'root'), '--prices', str(FIX / 'prices.json'),
                                      '--rules', str(FIX / 'rules.json'), '--since', '2026-11-01', '--until', '2026-12-01',
                                      '--out', str(tmp_path / 'o.json')])
    assert r.main() == 0


def test_fail_helper(capsys):
    assert r.fail('boom') == 1 and capsys.readouterr().err == 'FAIL boom\n'


def test_help_text(capsys):
    with pytest.raises(SystemExit) as e:
        r.main(['--help'])
    assert e.value.code == 0 and 'usage: python3 -I model_pick_run.py' in capsys.readouterr().out
