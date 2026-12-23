#!/usr/bin/env python3
"""Validate kb/measurements/<entry id>/*.yaml (flat 'key: value' lines; write files with the protocol's report script,
not by hand). Stdlib only. exit 0 = pass.
Summary groups results that are comparable: same entry, model, metric, pattern (if recorded), Claude Code minor version, protocol_rev.
Shows delta per driver unit (e.g. tokens per tool) where a driver is recorded; marks results made with an older protocol_rev.
--quiet: only FAIL lines and one closing line.
usage: python3 -I check_measurements.py [kb_dir] [--quiet]"""
import sys, os, re, glob, math, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
REQ = ['supports', 'protocol', 'protocol_rev', 'date', 'tool_version', 'model', 'metric', 'setup', 'a_label', 'b_label',
       'a_runs', 'b_runs', 'control_metric', 'a_control', 'b_control']
def fields(text):
    """Flat 'key: value' lines -> dict; an empty field is '' and never takes the next line."""
    return dict(re.findall(r'^(\w+):[^\S\n]*(.*)$', text, re.M))
def nums(v):
    """'[1, 2]' or '1' -> floats; [] for empty or non-numeric text; ValueError for an empty position or a non-finite number."""
    parts = v.strip('[]').split(',')
    try: out = [float(x) if x.strip() else None for x in parts]
    except ValueError: return []
    if all(x is None for x in out): return []
    for i, x in enumerate(out, 1):
        if x is None: raise ValueError(f'empty value at position {i}')
        if not math.isfinite(x): raise ValueError(f'non-finite value at position {i}')
    return out

# Which goals a measured quantity can back: one table, also imported by check_entries.py. A new metric is added here:
# extend the pattern of every goal it can back (patterns match the whole name).
GOAL_METRICS = {
    'cost': r'(\w+_)?(cost|tokens)(_\w+)?',
    'quality': r'points|problems_known|similarity_pct|task_ok|comprehension',
    'reliability': r'request_arrived|command_ran|turns_after_first_stop|guarded_steps|false_success|damaged|false_reuse|cut_off',
    'speed': r'(\w+_)?(seconds|duration)(_\w+)?',
}
# Protocols that compute both arms from the same sessions and require the control to be equal in every session: a_control
# and b_control must be equal value by value, but may spread between sessions. Only a listed protocol gets this rule.
PAIRED_PROTOCOLS = ('transcript-cost-counterfactual', 'model-pick-counterfactual')


def goals_of(metric):
    """Goals the quantity can back; empty set = not in the table."""
    return {g for g, p in GOAL_METRICS.items() if re.fullmatch(p, metric)}


def goals_backed(fm):
    """Goals one measurement file (dict of its fields) backs: through 'metric', or through a recorded quantity x
    with numbers in both arms (a_x and b_x). reliability needs n>=3 per arm: in a_x/b_x, or in a_runs/b_runs when it
    comes through 'metric'. Control values are not results and back nothing, neither does a quantity with a broken value."""
    def per_arm(x):
        try: return min(len(nums(fm.get('a_' + x, ''))), len(nums(fm.get('b_' + x, ''))))
        except ValueError: return 0
    def backed(q, n): return goals_of(q) - (set() if n >= 3 else {'reliability'})
    out = backed(fm.get('metric', ''), per_arm('runs'))
    for k in fm:
        x = k[2:]
        if not k.startswith('a_') or x.startswith('control'): continue
        n = per_arm(x)
        if n: out |= backed(x, n)
    return out


def broken_values(fm):
    """'field: reason' for every field that is read as numbers and holds a broken value."""
    out = []
    for k, v in fm.items():
        m = re.fullmatch(r'(?:a|a2|b)_(\w+)', k)
        if m and (m[1] in ('runs', 'control', 'driver') or goals_of(m[1])):
            try:
                if not nums(v):
                    what = ' needs n>=3 numbers, not' if k in ('a_runs', 'b_runs', 'a_control', 'b_control') else ': no number list:'
                    out.append(f'{k}{what} {v[:80]!r}')
            except ValueError as e: out.append(f'{k}: {e}')
    return out


def main():
    from kb_rev import protocol_rev
    args = [a for a in sys.argv[1:] if a != '--quiet']; quiet = '--quiet' in sys.argv[1:]
    d = args[0] if args else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # default: the kb this script is in
    files = sorted(glob.glob(f'{d}/measurements/*/*.yaml')); bad = 0; groups = {}
    if not files: bad = 1; print(f'FAIL no measurement files in {d}/measurements')
    for f in files:
        try: text = open(f, encoding='utf-8').read()
        except UnicodeDecodeError: bad = 1; print(f'FAIL {f}: not UTF-8'); continue
        fm = fields(text); err = [k for k in REQ if not fm.get(k)]
        entry = os.path.basename(os.path.dirname(f))
        if fm.get('supports') and fm['supports'] != entry: err.append('supports!=folder')
        if not glob.glob(f'{d}/entries/*/{entry}.md'): err.append('no such entry')
        if fm.get('protocol') and not os.path.exists(f'{d}/protocols/{fm["protocol"]}.md'): err.append('no such protocol')
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', fm.get('date', '')): err.append('date')
        broken = broken_values(fm)
        if broken: bad = 1; print(f'FAIL {f}: {", ".join(err + broken)}'); continue
        r = {k: nums(fm.get(k, '')) for k in ('a_runs', 'b_runs', 'a_control', 'b_control', 'a_driver', 'b_driver')}
        for k in ('a_runs', 'b_runs', 'a_control', 'b_control'):
            if len(r[k]) < 3: err.append(f'{k} needs n>=3 numbers')
        if fm.get('metric') and not goals_of(fm['metric']): err.append(f'unknown metric {fm["metric"][:80]!r} (add it to GOAL_METRICS in kb/tools/check_measurements.py)')
        if not err and fm['protocol'] in PAIRED_PROTOCOLS:
            a, b = r['a_control'], r['b_control']
            off = [i for i, (x, y) in enumerate(zip(a, b), 1) if x != y]
            if len(a) != len(b): err.append(f'control differs between arms: a_control has {len(a)} values, b_control {len(b)} (paired protocol: same sessions)')
            elif off: err.append(f'control differs between arms: {len(off)} session(s) with a_control != b_control, first position {off[0]} ({a[off[0] - 1]:.12g} vs {b[off[0] - 1]:.12g})')
        elif not err:  # every value of both arms within 1 % of the median of a_control (median 0: all 0)
            m = st.median(r['a_control'])
            for k in ('a_control', 'b_control'):
                off = [x for x in r[k] if not abs(x - m) <= 0.01 * m]
                if off: err.append(f'control differs between arms: {len(off)} {k} value(s) over 1 % from a_control median {m:.12g}, first {off[0]:.12g}')
        if err: bad = 1; print(f'FAIL {f}: {", ".join(err)}'); continue
        delta = st.median(r['b_runs']) - st.median(r['a_runs'])
        unit = ''; per = None
        if r['a_driver'] and r['b_driver']:
            dd = st.median(r['b_driver']) - st.median(r['a_driver'])
            if dd: per = delta / dd; unit = f', {per:.1f} per {fm.get("driver_unit") or "unit"} (driver {dd:+g})'
        old = '' if fm['protocol_rev'] == protocol_rev(d, fm['protocol']) else ' [older protocol_rev]'
        ca, cb = nums(fm.get('a_comprehension', '')), nums(fm.get('b_comprehension', ''))
        comp = f', comprehension median {st.median(ca):.0f} -> {st.median(cb):.0f} of {fm.get("questions_total") or "?"}' if ca and cb else ''
        if quiet: continue
        print(f'ok   {f}: median b-a = {delta:+.0f} {fm["metric"]}{unit}{comp}{old}')
        ver = '.'.join(re.findall(r'\d+', fm['tool_version'])[:2])
        pattern = f', {fm["pattern"]}' if (fm.get('pattern') or entry) != entry else ''  # an entry can have several patterns
        key = f'{entry} [{fm["model"]}, {fm["metric"]}{pattern}, v{ver}, rev {fm["protocol_rev"]}{old}]'
        groups.setdefault(key, []).append((delta, per, fm.get('driver_unit') or 'unit'))
    for k, v in groups.items():
        ds = [x[0] for x in v]
        ps = [x[1] for x in v if x[1] is not None]
        pu = f'; per {v[0][2]}: median {st.median(ps):.1f}, range {min(ps):.1f}..{max(ps):.1f} (compare this across setups)' if ps else ''
        print(f'{k}: {len(ds)} measurement(s), b-a median {st.median(ds):+.0f}, range {min(ds):+.0f}..{max(ds):+.0f}{pu}')
    if quiet: print('ok' if not bad else 'invalid', f'({len(files)} measurement files)')
    sys.exit(bad)


if __name__ == '__main__': main()
