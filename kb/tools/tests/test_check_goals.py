"""'measured' needs a file that measures that goal; every control value must match (paired protocols: per position);
unknown metrics fail."""
import os, subprocess, sys
import pytest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(script, kb):
    return subprocess.run([sys.executable, '-I', os.path.join(TOOLS, script), str(kb)], capture_output=True, text=True)


def kb_with(tmp_path, kind='{cost: estimate, quality: measured, speed: estimate, reliability: estimate}', **fields):
    fm = dict(supports='x', protocol='p', protocol_rev='r', date='2026-01-01', tool_version='1.0', model='m', metric='points',
              setup='s', a_label='a', b_label='b', a_runs='[1, 1, 1]', b_runs='[2, 2, 2]', control_metric='c',
              a_control='[100, 100, 100]', b_control='[100, 101, 99]')
    fm.update(fields)
    for d in ('entries/general', 'measurements/x', 'protocols'): (tmp_path / d).mkdir(parents=True)
    (tmp_path / 'protocols/p.md').write_text('p\n')
    (tmp_path / 'entries/general/x.md').write_text(
        '---\nid: x\ntitle: t\ncategory: technique\nprovider: general\ntrust: measured\nsource: s\nretrieved: 2026-01-01\n'
        'quote: q\napplies_to: a\neffect: {cost: 0, quality: 0, speed: 0, reliability: 0}\n'
        f'effect_kind: {kind}\nreview_after: 2027-01-01\n---\n')
    (tmp_path / 'measurements/x/2026-01-01-a.yaml').write_text(''.join(f'{k}: {v}\n' for k, v in fm.items()))
    return tmp_path


def only(goal):
    return '{%s}' % ', '.join(f'{g}: {"measured" if g == goal else "estimate"}' for g in ('cost', 'quality', 'speed', 'reliability'))


def test_valid_kb_passes(tmp_path):
    kb = kb_with(tmp_path)
    for script in ('check_entries.py', 'check_measurements.py'):
        p = run(script, kb)
        assert p.returncode == 0, p.stdout + p.stderr


@pytest.mark.parametrize('goal', ['cost', 'speed'])
def test_measured_goal_without_a_measurement_of_it_fails(goal, tmp_path):
    p = run('check_entries.py', kb_with(tmp_path, only(goal)))
    assert p.returncode == 1 and f'measured for {goal}, but no file' in p.stdout, p.stdout


def test_one_word_measured_needs_all_four_goals(tmp_path):
    p = run('check_entries.py', kb_with(tmp_path, 'measured'))
    assert p.returncode == 1 and 'measured for cost, speed, reliability, but' in p.stdout, p.stdout


@pytest.mark.parametrize('goal,a,b,rc', [('cost', '[1]', '[2]', 0), ('speed', '[1]', '[2]', 0), ('cost', '[1]', '[]', 1),
                                         ('cost', '[1]', 'n/a', 1)])
def test_recorded_quantity_backs_only_with_values_in_both_arms(goal, a, b, rc, tmp_path):
    name = 'output_tokens' if goal == 'cost' else 'seconds'
    p = run('check_entries.py', kb_with(tmp_path, only(goal), **{f'a_{name}': a, f'b_{name}': b}))
    assert p.returncode == rc, p.stdout


def test_control_values_do_not_back_a_goal(tmp_path):
    p = run('check_entries.py', kb_with(tmp_path, only('cost'), a_control_task_tokens='[1]', b_control_task_tokens='[1]'))
    assert p.returncode == 1, p.stdout


@pytest.mark.parametrize('arm', ['a_control', 'b_control'])
def test_one_deviating_control_value_fails(arm, tmp_path):
    p = run('check_measurements.py', kb_with(tmp_path, **{arm: '[100, 100, 102]'}))
    assert p.returncode == 1 and f'1 {arm} value(s) over 1 %' in p.stdout, p.stdout


@pytest.mark.parametrize('b,rc', [('[0, 0, 0]', 0), ('[0, 0, 1]', 1), ('[0, 0, nan]', 1)])
def test_control_median_zero(b, rc, tmp_path):
    p = run('check_measurements.py', kb_with(tmp_path, a_control='[0, 0, 0]', b_control=b))
    assert p.returncode == rc, p.stdout


def test_unknown_metric_fails_and_says_where_to_add_it(tmp_path):
    p = run('check_measurements.py', kb_with(tmp_path, metric='vibes'))
    assert p.returncode == 1 and "unknown metric 'vibes'" in p.stdout and 'GOAL_METRICS in kb/tools/check_measurements.py' in p.stdout, p.stdout


PAIRED = ['transcript-cost-counterfactual', 'model-pick-counterfactual']
SPREAD = '[100, 5000, 70]'  # per-session control: spreads far more than 1 %


def paired_kb(tmp_path, protocol, a=SPREAD, b=SPREAD):
    kb = kb_with(tmp_path, protocol=protocol, a_control=a, b_control=b)
    (kb / f'protocols/{protocol}.md').write_text('p\n')
    return run('check_measurements.py', kb)


@pytest.mark.parametrize('protocol', PAIRED)
def test_paired_protocol_accepts_spreading_equal_control(protocol, tmp_path):
    p = paired_kb(tmp_path, protocol)
    assert p.returncode == 0, p.stdout + p.stderr


@pytest.mark.parametrize('protocol', PAIRED)
@pytest.mark.parametrize('b,message', [
    ('[100, 5001, 70]', '1 session(s) with a_control != b_control, first position 2'),  # 0.02 % off
    ('[5000, 100, 70]', '2 session(s) with a_control != b_control, first position 1'),  # same median, swapped
    ('[100, 5000, 70, 70]', 'a_control has 3 values, b_control 4'),
    ('[100, 5000]', 'b_control needs n>=3 numbers'),
    ('[100, nan, 70]', 'b_control: non-finite value at position 2'),
])
def test_paired_protocol_rejects_unequal_control(protocol, b, message, tmp_path):
    p = paired_kb(tmp_path, protocol, b=b)
    assert p.returncode == 1 and message in p.stdout, p.stdout + p.stderr


def test_unlisted_protocol_gets_no_paired_rule(tmp_path):
    p = paired_kb(tmp_path, 'some-other-counterfactual')
    assert p.returncode == 1 and 'over 1 % from a_control median' in p.stdout, p.stdout


@pytest.mark.parametrize('name', ['task_ok', 'comprehension'])
@pytest.mark.parametrize('b,rc', [('[1, 1, 1]', 0), ('[]', 1)])
def test_task_ok_and_comprehension_back_quality(name, b, rc, tmp_path):
    kb = kb_with(tmp_path, only('quality'), metric='output_tokens', **{f'a_{name}': '[1, 1, 1]', f'b_{name}': b})
    p = run('check_entries.py', kb)
    assert p.returncode == rc, p.stdout


def test_entry_that_is_not_utf8_fails_without_traceback(tmp_path):
    kb = kb_with(tmp_path)
    (kb / 'entries/general/x.md').write_bytes(b'\xff\xfe')
    p = run('check_entries.py', kb)
    assert p.returncode == 1 and 'not UTF-8' in p.stdout and not p.stderr, p.stdout + p.stderr


@pytest.mark.parametrize('field,value,message', [
    ('a_runs', '[1, , 3]', 'a_runs: empty value at position 2'),
    ('b_control', '[100, 100, inf]', 'b_control: non-finite value at position 3'),
    ('a_runs', '[nan, 1, 1]', 'a_runs: non-finite value at position 1'),
    ('a_driver', '[1, 1, 1,]', 'a_driver: empty value at position 4'),
    ('a2_runs', '[1e999, 1, 1]', 'a2_runs: non-finite value at position 1'),
    ('a_output_tokens', '[1,, 3]', 'a_output_tokens: empty value at position 2'),
    ('a_runs', 'n/a', 'a_runs needs n>=3 numbers'),
    ('a_runs', '5', 'a_runs needs n>=3 numbers')])
def test_broken_value_fails_and_names_file_and_field(field, value, message, tmp_path):
    p = run('check_measurements.py', kb_with(tmp_path, **{field: value}))
    assert p.returncode == 1 and '2026-01-01-a.yaml' in p.stdout and message in p.stdout and not p.stderr, p.stdout + p.stderr


def test_hash_that_parses_as_infinity_is_not_read(tmp_path):
    p = run('check_measurements.py', kb_with(tmp_path, a_text_sha256='123e45678901'))
    assert p.returncode == 0, p.stdout


@pytest.mark.parametrize('extra,rc', [
    ({}, 1), ({'a_points': '[1, 1, 1]', 'b_points': '[2, 2, 2]'}, 1),
    ({'a_false_success': '[1, 0, 0]', 'b_false_success': '[0, 0, 0]'}, 0),
    ({'a_damaged': '[0, 0, 0]', 'b_damaged': '[0, 0, 0]'}, 0),
    ({'a_damaged': '[0, 0]', 'b_damaged': '[0, 0]'}, 1),
    ({'a_damaged': '[0, , 0, 0]', 'b_damaged': '[0, 0, 0]'}, 1)])
def test_points_alone_do_not_back_reliability(extra, rc, tmp_path):
    p = run('check_entries.py', kb_with(tmp_path, only('reliability'), **extra))
    assert p.returncode == rc and not p.stderr, p.stdout + p.stderr
