#!/usr/bin/env python3
"""A/B context report from Claude Code transcripts (JSONL). Stdlib only, metadata only (usage, model, version).
Writes a measurement YAML to stdout and checks to stderr; exit 1 if a check fails.
usage: python3 -I ab_ctx_report.py --a A1.jsonl A2.jsonl A3.jsonl --b B1.jsonl ... [--turn 2] [--control-turn 1]
         --supports ID --protocol ID --date YYYY-MM-DD --setup TEXT --a-label TEXT --b-label TEXT --out FILE [--mcp-connected N] [--note TEXT]
Turn = assistant reply with stop_reason end_turn. --out is written only if no check fails.
Records protocol_rev (hash of protocol file + its listed scripts) and the driver (tools loaded by the measured turn).
Checks: n>=3 per arm; same model + Claude Code version in all runs; control turn equal across arms
(else the arms differ in more than the setting); spread within an arm small vs. the A/B delta."""
import sys, os, re, json, argparse, statistics as st
p = argparse.ArgumentParser(); A = p.add_argument
A('--a', nargs='+', required=True); A('--b', nargs='+', required=True); A('--turn', type=int, default=2); A('--control-turn', type=int, default=1)
for k in ('supports', 'protocol', 'date', 'setup', 'a-label', 'b-label'): A('--' + k, required=True)
A('--note', default=''); A('--out', required=True); A('--mcp-connected', default='unknown')
o = p.parse_args()
KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kb_rev import protocol_rev as _rev
def protocol_rev(pid): return _rev(KB, pid)
def read(f, upto):
    ctx, seen, models, vers, tools, ntools, nblocks = [], set(), set(), set(), 0, 0, 0
    for line in open(f):
        try: r = json.loads(line)
        except ValueError: continue
        if r.get('version'): vers.add(r['version'])
        a = r.get('attachment') if r.get('type') == 'attachment' else None
        if isinstance(a, dict) and len(ctx) < upto:  # driver: count what is loaded before the measured reply
            if a.get('type') == 'deferred_tools_delta': ntools += len(a.get('addedNames') or []) + len(a.get('readdedNames') or []) - len(a.get('removedNames') or [])
            if a.get('type') == 'mcp_instructions_delta': nblocks += len(a.get('addedNames') or []) - len(a.get('removedNames') or [])
        m = r.get('message')
        if r.get('type') != 'assistant' or not isinstance(m, dict) or 'usage' not in m or m.get('id') in seen: continue
        if m.get('stop_reason') == 'tool_use': tools += 1
        if m.get('stop_reason') != 'end_turn': continue
        seen.add(m.get('id')); u = m['usage']; models.add(m.get('model', '?'))
        ctx.append(u.get('input_tokens', 0) + u.get('cache_read_input_tokens', 0) + u.get('cache_creation_input_tokens', 0))
    return ctx, models, vers, tools, ntools, nblocks
runs = {k: [read(f, o.turn) for f in getattr(o, k)] for k in ('a', 'b')}
rev = protocol_rev(o.protocol)
fail, warn = [], []
for k, rs in runs.items():
    if len(rs) < 3: fail.append(f'arm {k}: n={len(rs)} < 3')
    for i, (c, _, _, tl, _, _) in enumerate(rs):
        if tl: fail.append(f'arm {k} run {i+1}: {tl} tool call(s), turns not comparable')
        if len(c) < max(o.turn, o.control_turn): fail.append(f'arm {k} run {i+1}: only {len(c)} turns')
if not rev: fail.append(f'protocol {o.protocol}: file or one of its listed scripts missing')
if all(r[4] == 0 for r in runs['a'] + runs['b']): fail.append('driver is 0 in all runs: transcript format may have changed (Claude Code update); fix the driver count in ab_ctx_report.py')
if fail: print('\n'.join('FAIL ' + x for x in fail), file=sys.stderr); sys.exit(1)
allr = runs['a'] + runs['b']; models = set().union(*(r[1] for r in allr)); vers = set().union(*(r[2] for r in allr))
if len(models) != 1: fail.append(f'models differ: {sorted(models)}')
if len(vers) != 1: fail.append(f'Claude Code versions differ: {sorted(vers)}')
val = {k: [r[0][o.turn - 1] for r in rs] for k, rs in runs.items()}
ctl = {k: [r[0][o.control_turn - 1] for r in rs] for k, rs in runs.items()}
drv = {k: ([r[4] for r in rs], [r[5] for r in rs]) for k, rs in runs.items()}
for k in drv:
    if len(set(drv[k][0])) > 1: warn.append(f'arm {k}: tool count varies between runs {drv[k][0]}')
cdiff = abs(st.median(ctl['a']) - st.median(ctl['b']))
delta = st.median(val['b']) - st.median(val['a'])
spread = max(max(v) - min(v) for v in val.values())
if cdiff > 0.01 * st.median(ctl['a']): fail.append(f'control turn {o.control_turn} differs by {cdiff:.0f} tokens: arms differ in more than the setting')
elif cdiff: warn.append(f'control turn differs by {cdiff:.0f} tokens (<1 %)')
if delta == 0: warn.append('delta is exactly 0: check the setting took effect (MEASURE.md step 2)')
elif abs(delta) <= 2 * spread: warn.append(f'delta {delta:+.0f} is not clearly larger than within-arm spread {spread:.0f}: add runs')
for x in fail: print('FAIL ' + x, file=sys.stderr)
for x in warn: print('WARN ' + x, file=sys.stderr)
print(f'delta b-a (median) {delta:+.0f} tokens at turn {o.turn} ({100*delta/st.median(val["a"]):+.1f} %), spread {spread:.0f}', file=sys.stderr)
L = lambda v: '[' + ', '.join(str(int(x)) for x in v) + ']'
out = (f"""supports: {o.supports}
protocol: {o.protocol}
protocol_rev: {rev}
date: {o.date}
tool_version: claude-code {next(iter(vers)) if vers else '?'}
model: {next(iter(models)) if models else '?'}
metric: context_tokens_turn{o.turn}
setup: {o.setup}
mcp_connected: {o.mcp_connected}
driver_metric: deferred_tools_loaded
driver_unit: tool
a_driver: {L(drv['a'][0])}
b_driver: {L(drv['b'][0])}
a_mcp_blocks: {L(drv['a'][1])}
b_mcp_blocks: {L(drv['b'][1])}
a_label: {o.a_label}
b_label: {o.b_label}
a_runs: {L(val['a'])}
b_runs: {L(val['b'])}
control_metric: context_tokens_turn{o.control_turn}
a_control: {L(ctl['a'])}
b_control: {L(ctl['b'])}""" + (f"\nnote: {o.note}" if o.note else '') + "\n")
if fail: print('nothing written', file=sys.stderr); sys.exit(1)
open(o.out, 'w').write(out); print(f'written {o.out}', file=sys.stderr)
