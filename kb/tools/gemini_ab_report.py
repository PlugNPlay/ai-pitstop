#!/usr/bin/env python3
"""Report for protocol gemini-api-ab. Reads raw JSON from gemini_ab_run.py (never typed numbers) and writes one result file
ONLY if all checks pass; checks go to stderr. Stdlib only. Exit 1 if a check fails.
usage: python3 -I kb/tools/gemini_ab_report.py --raw RAW.json --out OUT.yaml
Checks: n >= 3 per arm; one model version in all runs; control (prompt tokens) equal across arms within 1 %;
scenario-specific validity (cache scenarios: prompt above the 4,096-token minimum; sampling: every run returned text;
thinking: thought tokens > 0). Warns: delta exactly 0; delta not clearly larger than within-arm spread."""
import argparse, difflib, json, os, sys, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kb_rev import protocol_rev
from gemini_ab_run import FITS, entry_ids

METRIC = {'system-input': 'cached_tokens', 'implicit-cache': 'cached_tokens', 'order-cache': 'cached_tokens', 'sampling': 'similarity_pct', 'thinking': 'thought_tokens'}
LABELS = {'system-input': ('A new rule as a system_input step before the new user turn', 'B same rule appended to system_instruction'),
          'implicit-cache': ('A unique tag at the start of the user turn', 'B unique tag at the end of the user turn (same prefix sent once before)'),
          'order-cache': ('A tool list identical in every request', 'B one tool description changed per request (same length)'),
          'sampling': ('A temperature 0, topK 1', 'B temperature 2'),
          'thinking': ('A includeThoughts false', 'B includeThoughts true (thought summary returned)')}
NOTES = {'system-input': 'Interactions API v1beta, store false, about 12k-token first turn plus reply reused unchanged, thinking low; metric usage.total_cached_tokens; free tier',
         'implicit-cache': 'about 8k-token shared text, no cache setup, thinking low; metric usageMetadata.cachedContentTokenCount; free tier',
         'order-cache': 'about 8k-token system instruction plus one function declaration, thinking low; metric usageMetadata.cachedContentTokenCount; free tier',
         'sampling': 'one request per run, 3-sentence story; metric per run = mean difflib word-sequence ratio x 100 to the other runs of the same arm; free tier',
         'thinking': 'thinking level high, one arithmetic task; metric usageMetadata.thoughtsTokenCount; free tier, so counts not billed amounts'}


def main():
    p = argparse.ArgumentParser(); p.add_argument('--raw', required=True); p.add_argument('--out', required=True); o = p.parse_args()
    try: R = json.load(open(o.raw))
    except (OSError, ValueError) as e: print(f'FAIL raw data unreadable: {e}', file=sys.stderr); sys.exit(1)
    fail, warn = [], []
    sc = R.get('scenario')
    if sc not in METRIC: print(f'FAIL unknown scenario {sc}', file=sys.stderr); sys.exit(1)
    rev = protocol_rev(KB, R.get('protocol', ''))
    if not rev: fail.append(f'protocol {R.get("protocol")}: file or one of its listed scripts missing')
    if R.get('supports') not in entry_ids(): fail.append(f'no such entry: {R.get("supports")}')
    if FITS[sc] != R.get('supports'): fail.append(f'scenario {sc} fits {FITS[sc]}, not {R.get("supports")}')
    runs = [r for r in R.get('runs', []) if r.get('kind') in ('A', 'B')]
    if sc == 'sampling':
        for r in runs:
            others = [q['text'].split() for q in runs if q['arm'] == r.get('arm') and q is not r]
            r['similarity_pct'] = round(100 * st.mean(difflib.SequenceMatcher(None, r.get('text', '').split(), w).ratio() for w in others), 1) if others else 0
    try:
        m = METRIC[sc]
        v = {k: [r[m] for r in runs if r['arm'] == k] for k in 'AB'}
        c = {k: [r['prompt_tokens'] for r in runs if r['arm'] == k] for k in 'AB'}
        versions = {r['model_version'] for r in R['runs']}
    except (KeyError, TypeError): print('FAIL raw data incomplete or malformed', file=sys.stderr); sys.exit(1)
    for k in 'AB':
        if len(v[k]) < 3: fail.append(f'arm {k}: n={len(v[k])} < 3')
    if len(versions) != 1: fail.append(f'model versions differ or unknown: {sorted(versions)}')
    if not fail and abs(st.median(c['A']) - st.median(c['B'])) > 0.01 * st.median(c['A']):
        fail.append(f'control differs between arms: prompt tokens median A {st.median(c["A"])} B {st.median(c["B"])}')
    if not fail:
        if sc in ('implicit-cache', 'order-cache', 'system-input') and min(c['A'] + c['B']) < 4096: fail.append('prompt below the 4,096-token cache minimum')
        if sc == 'sampling' and any(len(r.get('text', '').split()) < 10 for r in runs): fail.append('a run returned less than 10 words')
        if sc == 'thinking' and any(x <= 0 for x in v['A'] + v['B']): fail.append('a run reported no thought tokens: thinking was off')
    for x in fail: print('FAIL ' + x, file=sys.stderr)
    if fail: print('nothing written', file=sys.stderr); sys.exit(1)
    delta = st.median(v['B']) - st.median(v['A']); spread = max(max(v[k]) - min(v[k]) for k in 'AB')
    if delta == 0: warn.append('delta is exactly 0: did the variable take effect? (for sampling on models that ignore it, 0 is the expected result)')
    elif abs(delta) <= 2 * spread: warn.append(f'delta {delta:+g} not clearly larger than within-arm spread {spread:g}: rerun with n=6')
    L = lambda xs: '[' + ', '.join(str(x) for x in xs) + ']'
    extra = ''
    if sc == 'thinking':
        b = [r for r in runs if r['arm'] == 'B']
        extra = f"b_summary_chars: {L([r['summary_chars'] for r in b])}\nb_output_tokens: {L([r['output_tokens'] for r in b])}\n"
        if any(r['total_tokens'] != r['prompt_tokens'] + r['output_tokens'] + r['thought_tokens'] for r in runs):
            warn.append('totalTokenCount != prompt + output + thoughts in some run')
        else:
            extra += 'total_includes_thoughts: yes (totalTokenCount = prompt + output + thoughts in every run)\n'
    if sc in ('implicit-cache', 'order-cache', 'system-input'):
        extra = f"a_cached_share_pct: {L([round(100 * x / y, 1) for x, y in zip(v['A'], c['A'])])}\nb_cached_share_pct: {L([round(100 * x / y, 1) for x, y in zip(v['B'], c['B'])])}\n"
    txt = f"""supports: {R['supports']}
protocol: {R['protocol']}
protocol_rev: {rev}
date: {R['date']}
tool_version: gemini-api v1beta
model: {versions.pop()}
metric: {m}
setup: gemini api {'interactions' if sc == 'system-input' else 'generateContent'}, scenario {sc}, free tier
kind: ab
scenario: {sc}
a_label: {LABELS[sc][0]}
b_label: {LABELS[sc][1]}
a_runs: {L(v['A'])}
b_runs: {L(v['B'])}
control_metric: prompt_tokens
a_control: {L(c['A'])}
b_control: {L(c['B'])}
{extra}note: {NOTES[sc]}
"""
    print(f'{sc}: {m} median A {st.median(v["A"]):g}, B {st.median(v["B"]):g}, B-A {delta:+g}', file=sys.stderr)
    for x in warn: print('WARN ' + x, file=sys.stderr)
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    open(o.out, 'w').write(txt); print(f'written {o.out}', file=sys.stderr)


if __name__ == '__main__': main()
