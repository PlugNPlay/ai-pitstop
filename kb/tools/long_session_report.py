#!/usr/bin/env python3
"""Report for protocol long-session-ab. Reads runs.jsonl of long_session_run.py (never typed numbers) and writes one result
file ONLY if all checks pass; checks go to stderr. Stdlib only. Exit 1 if a check fails.
usage: python3 -I kb/tools/long_session_report.py --runs RUNS.jsonl --scenario NAME --date YYYY-MM-DD --out OUT.yaml"""
import argparse, json, os, re, sys, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kb_rev import protocol_rev
from long_session_run import SCENARIOS, plan, traits

PROTOCOL = 'long-session-ab'
ARMS = ('a', 'a2', 'b')


def prompt_tokens(r):
    return sum(r['usage'][k] for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))


def group(runs):
    """{arm: {repetition: its calls in order}}. Adds `cost` (micro-USD) to each call: Claude Code reports the cost of the
    whole session so far, so a call costs the difference."""
    before = {}
    for r in runs:
        r['cost'] = round(1e6 * (r['session_cost'] - before.get(r['session'], 0)))
        before[r['session']] = r['session_cost']
    numbers = sorted({r['i'] for r in runs})
    return {arm: {i: [r for r in runs if (r['arm'], r['i']) == (arm, i)] for i in numbers} for arm in ARMS}


def per_arm(arms, value):
    """{arm: [value(calls) of each repetition]}"""
    return {arm: [value(records) for records in repetitions.values()] for arm, repetitions in arms.items()}


def cost_of(records, kind):
    return [r['cost'] for r in records if r['step']['kind'] == kind]


def right(r):
    return re.sub(r'[\s.]+$', '', r['answer']).strip() == r['expected']


def words_kept(records):
    """Access words still known at the end (scenario compact-window)."""
    last = records[-1]
    return sum(word in last['answer'] for word in last['expected'].split())


def problems(arms, scenario):
    """Every reason why these runs are no valid measurement."""
    out, model = [], SCENARIOS[scenario]['model']
    if len(arms['a']) < 3:
        return [f'need n >= 3 complete repetitions, found {len(arms["a"])}']
    if len({r['version'] for repetitions in arms.values() for records in repetitions.values() for r in records}) != 1:
        out.append('Claude Code versions differ')
    for arm, repetitions in arms.items():
        window, (low, high) = (traits(scenario, arm)[k] for k in ('window', 'size'))
        for i, records in repetitions.items():
            if [r['step'] for r in records] != plan(scenario, arm):
                out.append(f'{arm}-{i}: calls do not belong to scenario {scenario} or are incomplete')
                continue
            for r in records:
                name = f'{arm}-{i} {r["step"]["kind"]}{r["step"]["number"]}'
                if r['window'] != window:
                    out.append(f'{name}: auto-compact window {r["window"]}, expected {window}')
                if r['error'] or r['turns'] != 1 + len(r['compactions']) or r['tools']:  # a compaction counts as a turn
                    out.append(f'{name}: error, more turns than expected ({r["turns"]}) or tools on ({r["tools"]})')
                if [m.split('[')[0] for m in r['models']] != [model]:
                    out.append(f'{name}: answered by {r["models"]}, not {model}')
                if r['step']['kind'] != 'recall' and not right(r):
                    out.append(f'{name}: wrong answer {r["answer"][:60]!r}, expected {r["expected"]!r}')
            if min(r['cost'] for r in records) <= 0:
                out.append(f'{arm}-{i}: session cost does not grow with every call, cost per call unknown')
            compactions, size = sum(len(r['compactions']) for r in records), prompt_tokens(records[-1])
            if (compactions > 0) != bool(window):
                out.append(f'{arm}-{i}: {compactions} compactions, expected {"at least one" if window else "none"}')
            if not low < size <= high:
                out.append(f'{arm}-{i}: last prompt has {size} tokens, expected more than {low} and up to {high}')
    return out


def extra(arms):
    """Lines only scenario compact-window has: what the smaller window costs, when it pays off, what it forgets."""
    growth = {k: st.median(v) for k, v in per_arm(arms, lambda v: sum(cost_of(v, 'read'))).items()}
    short = {k: st.median(sum(v, [])) for k, v in per_arm(arms, lambda v: cost_of(v, 'sum')).items()}
    kept = per_arm(arms, words_kept)
    more, less = growth['b'] - growth['a'], short['a'] - short['b']
    pays = 'never' if less <= 0 else f'{max(more, 0) / less:.1f}'
    return f"""growth_cost_median: A {growth['a']:g}, B {growth['b']:g}
short_question_cost_median: A {short['a']:g}, B {short['b']:g}
break_even_short_questions: {pays}
b_compactions: {per_arm(arms, lambda v: sum(len(r['compactions']) for r in v))['b']}
a_words_kept: {kept['a']}
b_words_kept: {kept['b']}
words_total: {sum(step['kind'] == 'read' for step in plan('compact-window', 'a'))}
"""


def main():
    p = argparse.ArgumentParser()
    for key in ('runs', 'scenario', 'date', 'out'):
        p.add_argument('--' + key, required=True)
    o = p.parse_args()
    try:
        with open(o.runs, encoding='utf-8') as f:
            arms = group([json.loads(line) for line in f])
        bad = [f'no such scenario: {o.scenario}'] if o.scenario not in SCENARIOS else problems(arms, o.scenario)
    except (OSError, ValueError, KeyError, TypeError) as e:
        bad = [f'raw data unreadable or incomplete: {e!r}']
    rev = protocol_rev(KB, PROTOCOL)
    if not rev:
        bad.append('protocol file or one of its listed scripts missing')
    if bad:
        for x in bad:
            print('FAIL ' + x, file=sys.stderr)
        print('nothing written', file=sys.stderr)
        return 1
    info = SCENARIOS[o.scenario]
    value = per_arm(arms, lambda v: sum(r['cost'] for r in v if r['step']['measured']))
    correct = per_arm(arms, lambda v: sum(right(r) for r in v if r['step']['kind'] != 'recall'))
    last = per_arm(arms, lambda v: prompt_tokens(v[-1]))
    total = sum(sum(v) for v in per_arm(arms, lambda v: sum(r['cost'] for r in v)).values())
    version = next(iter(arms['a'].values()))[0]['version']
    delta, noise = st.median(value['b']) - st.median(value['a']), value['a'] + value['a2']
    if abs(delta) <= 2 * (max(noise) - min(noise)):
        print(f'WARN delta {delta:+g} not larger than twice the spread of the unchanged runs: rerun with n=6', file=sys.stderr)
    text = f"""supports: {info['entry']}
protocol: {PROTOCOL}
protocol_rev: {rev}
date: {o.date}
tool_version: claude-code {version}
model: {info['model']}
metric: cost_micro_usd
pattern: {o.scenario}
setup: synthetic headless sessions, no user settings, no MCP servers, no tools
kind: ab
a_label: A {info['a']['label']}
b_label: B {info['b']['label']}
a_runs: {value['a']}
a2_runs: {value['a2']}
b_runs: {value['b']}
control_metric: right_answers
a_control: {correct['a']}
b_control: {correct['b']}
a_last_prompt_tokens: {last['a']}
b_last_prompt_tokens: {last['b']}
{extra(arms) if o.scenario == 'compact-window' else ''}list_price_usd_all_calls: {total / 1e6:.2f}
note: list price of the measured calls of one arm; every arm has its own session; A2 repeats A and shows the noise
"""
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    with open(o.out, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'{o.scenario}: cost median A {st.median(value["a"]):g}, B {st.median(value["b"]):g} micro-USD, B-A {delta:+g} '
          f'({100 * delta / st.median(value["a"]):+.0f} %)\nwritten {o.out}', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
