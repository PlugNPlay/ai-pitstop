#!/usr/bin/env python3
"""Report for protocol cache-break-ab. Reads runs.jsonl of cache_break_run.py (never typed numbers) and writes one result
file ONLY if all checks pass; checks go to stderr. Stdlib only. Exit 1 if a check fails.
usage: python3 -I kb/tools/cache_break_report.py --runs RUNS.jsonl --scenario NAME --date YYYY-MM-DD --out OUT.yaml"""
import argparse, json, os, sys, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kb_rev import protocol_rev
from cache_break_run import SCENARIOS, settings

PROTOCOL = 'cache-break-ab'
A_NOTE = {'cache-prefix-order': ' (changed line in the last message)',
          'restrict-tools-keep-list-stable': ' (tool stays in the list, the message forbids its use)'}
KEPT = 5  # percent: below this share of fresh tokens the cache counts as kept


def fresh(r):
    """Tokens of the prompt that did not come from the cache."""
    return r['usage']['cache_creation_input_tokens'] + r['usage']['input_tokens']


def total(r):
    return fresh(r) + r['usage']['cache_read_input_tokens']


def problems(runs, scenario):
    """Every reason why these runs are no valid measurement."""
    out = []
    steps = {k: [r for r in runs if r['step'] == k] for k in ('round1', 'a', 'a2', 'b')}
    count = len(steps['round1'])
    if count < 3 or any(len(v) != count for v in steps.values()):
        return ['need n >= 3 complete repetitions, found ' + ', '.join(f'{k} {len(v)}' for k, v in steps.items())]
    if len({r['version'] for r in runs}) != 1:
        out.append('Claude Code versions differ')
    base = steps['a'][0]['settings']['model']
    for r in runs:
        name = f'{r["step"]}-{r["i"]}'
        if r['settings'] != settings(scenario, r['step'], base):
            out.append(f'{name}: settings do not belong to scenario {scenario}')
        if r['error'] or r['turns'] != 1:
            out.append(f'{name}: error or more than one request (turns {r["turns"]})')
        if [m.split('[')[0] for m in r['models']] != [r['settings']['model']]:
            out.append(f'{name}: answered by {r["models"]}, not {r["settings"]["model"]}')
        servers = [(s['name'], s['status']) for s in r['mcp']]
        if servers != ([('depot', 'connected')] if r['settings']['mcp'] else []):
            out.append(f'{name}: MCP servers {servers}')
        expected = r['settings']['tools'].split(',') + ['mcp__depot__stock'] * r['settings']['mcp']
        if sorted(r['tools']) != sorted(expected):
            out.append(f'{name}: tool list {r["tools"]}, expected {expected}')
    if out:
        return out
    if min(total(r) for r in steps['round1']) < 4096:
        out.append('round 1 below 4,096 tokens, nothing to cache')
    for k in ('a', 'a2'):
        for r in steps[k]:
            if 100 * fresh(r) > KEPT * total(r):
                out.append(f'{k}-{r["i"]}: unchanged round 2 read too little from the cache ({fresh(r)} of {total(r)} fresh)')
    a, b = (st.median(total(r) for r in steps[k]) for k in 'ab')
    if abs(a - b) > 0.01 * a:
        out.append(f'control differs between arms: prompt tokens median A {a:g} B {b:g}')
    return out


def main():
    p = argparse.ArgumentParser()
    for key in ('runs', 'scenario', 'date', 'out'):
        p.add_argument('--' + key, required=True)
    o = p.parse_args()
    try:
        with open(o.runs, encoding='utf-8') as f:
            runs = [json.loads(line) for line in f]
        bad = [f'no such scenario: {o.scenario}'] if o.scenario not in SCENARIOS else problems(runs, o.scenario)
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
    entry, shared, _, label = SCENARIOS[o.scenario]
    arm = {k: sorted((r for r in runs if r['step'] == k), key=lambda r: r['i']) for k in ('a', 'a2', 'b')}
    value = {k: [fresh(r) for r in v] for k, v in arm.items()}
    delta = st.median(value['b']) - st.median(value['a'])
    noise = value['a'] + value['a2']
    share = [round(100 * fresh(r) / total(r), 1) for r in arm['b']]
    kept = [s < KEPT for s in share]
    if len(set(kept)) > 1:
        print(f'WARN B kept the cache in {sum(kept)} of {len(kept)} runs: rerun with n=6', file=sys.stderr)
    elif not kept[0] and delta <= 2 * (max(noise) - min(noise)):
        print(f'WARN delta {delta:+g} not larger than twice the spread of the unchanged runs: rerun with n=6', file=sys.stderr)
    text = f"""supports: {entry}
protocol: {PROTOCOL}
protocol_rev: {rev}
date: {o.date}
tool_version: claude-code {runs[0]['version']}
model: {arm['a'][0]['settings']['model']}
metric: fresh_prompt_tokens_round2
pattern: {o.scenario}
setup: synthetic two-round session, no user settings, no MCP servers except the one of the scenario, 3 built-in tools in round 1
kind: ab
a_label: A round 2 without a change{A_NOTE.get(entry, '')}
b_label: B {label}
a_runs: {value['a']}
a2_runs: {value['a2']}
b_runs: {value['b']}
b_fresh_share_pct: {share}
b_kept_cache_runs: {sum(kept)} of {len(kept)}
control_metric: prompt_tokens_round2
a_control: {[total(r) for r in arm['a']]}
b_control: {[total(r) for r in arm['b']]}
list_price_usd_all_calls: {sum(r['cost'] for r in runs):.2f}
note: fresh = cache writes plus uncached input of one request; A, A2 and B fork the same round 1; A2 repeats A and shows the noise
"""
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    with open(o.out, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'{o.scenario}: fresh tokens median A {st.median(value["a"]):g}, B {st.median(value["b"]):g}, B-A {delta:+g}, '
          f'B kept the cache in {sum(kept)} of {len(kept)} runs\n'
          f'written {o.out}', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
