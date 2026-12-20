#!/usr/bin/env python3
"""Validate kb/measurements/<entry id>/*.yaml (flat 'key: value' lines; write files with the protocol's report script,
not by hand). Stdlib only. exit 0 = pass.
Summary groups results that are comparable: same entry, model, metric, pattern (if recorded), Claude Code minor version, protocol_rev.
Shows delta per driver unit (e.g. tokens per tool) where a driver is recorded; marks results made with an older protocol_rev.
usage: python3 -I check_measurements.py [kb_dir]"""
import sys, os, re, glob, statistics as st
d = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # default: the kb this script is in
REQ = ['supports', 'protocol', 'protocol_rev', 'date', 'tool_version', 'model', 'metric', 'setup', 'a_label', 'b_label',
       'a_runs', 'b_runs', 'control_metric', 'a_control', 'b_control']
def nums(v):
    try: return [float(x) for x in v.strip('[]').split(',') if x.strip()]
    except ValueError: return []
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kb_rev import protocol_rev
def current_rev(pid): return protocol_rev(d, pid)
IDS = {m.group(1) for f in glob.glob(f'{d}/entries/*/*.md') for m in [re.search(r'^id:\s*(\S+)', open(f).read(), re.M)] if m}  # entry id from frontmatter; file name may differ
bad = 0; groups = {}
if not glob.glob(f'{d}/measurements/*/*.yaml'): bad = 1; print(f'FAIL no measurement files in {d}/measurements')
for f in sorted(glob.glob(f'{d}/measurements/*/*.yaml')):
    fm = dict(re.findall(r'^(\w+):\s*(.*)$', open(f).read(), re.M)); err = [k for k in REQ if not fm.get(k)]
    entry = os.path.basename(os.path.dirname(f))
    if fm.get('supports') and fm['supports'] != entry: err.append('supports!=folder')
    if not glob.glob(f'{d}/entries/*/{entry}.md') and entry not in IDS: err.append('no such entry')
    if fm.get('protocol') and not os.path.exists(f'{d}/protocols/{fm["protocol"]}.md'): err.append('no such protocol')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', fm.get('date', '')): err.append('date')
    r = {k: nums(fm.get(k, '')) for k in ('a_runs', 'b_runs', 'a_control', 'b_control', 'a_driver', 'b_driver')}
    for k in ('a_runs', 'b_runs', 'a_control', 'b_control'):
        if len(r[k]) < 3: err.append(f'{k} needs n>=3 numbers')
    if not err and abs(st.median(r['a_control']) - st.median(r['b_control'])) > 0.01 * st.median(r['a_control']): err.append('control differs between arms')
    if err: bad = 1; print(f'FAIL {f}: {", ".join(err)}'); continue
    delta = st.median(r['b_runs']) - st.median(r['a_runs'])
    unit = ''; per = None
    if r['a_driver'] and r['b_driver']:
        dd = st.median(r['b_driver']) - st.median(r['a_driver'])
        if dd: per = delta / dd; unit = f', {per:.1f} per {fm.get("driver_unit", "unit")} (driver {dd:+g})'
    old = '' if fm['protocol_rev'] == current_rev(fm['protocol']) else ' [older protocol_rev]'
    ca, cb = nums(fm.get('a_comprehension', '')), nums(fm.get('b_comprehension', ''))
    comp = f', comprehension median {st.median(ca):.0f} -> {st.median(cb):.0f} of {fm.get("questions_total", "?")}' if ca and cb else ''
    print(f'ok   {f}: median b-a = {delta:+.0f} {fm["metric"]}{unit}{comp}{old}')
    ver = '.'.join(re.findall(r'\d+', fm['tool_version'])[:2])
    pattern = f', {fm["pattern"]}' if fm.get('pattern', entry) != entry else ''  # an entry can have several patterns
    key = f'{entry} [{fm["model"]}, {fm["metric"]}{pattern}, v{ver}, rev {fm["protocol_rev"]}{old}]'
    groups.setdefault(key, []).append((delta, per, fm.get('driver_unit', 'unit')))
for k, v in groups.items():
    ds = [x[0] for x in v]
    ps = [x[1] for x in v if x[1] is not None]
    pu = f'; per {v[0][2]}: median {st.median(ps):.1f}, range {min(ps):.1f}..{max(ps):.1f} (compare this across setups)' if ps else ''
    print(f'{k}: {len(ds)} measurement(s), b-a median {st.median(ds):+.0f}, range {min(ds):+.0f}..{max(ds):+.0f}{pu}')
sys.exit(bad)
