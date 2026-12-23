#!/usr/bin/env python3
"""Validate kb/entries/*/*.md frontmatter (flat 'key: value' lines). Stdlib only. exit 0 = valid.
Checks: required keys and enums, file name = id, id unique, dates, effect (all 4 goals, -2..+2 in 0.5 steps), effect_kind (one kind for all goals or one per goal),
'measured' for a goal only where a file in kb/measurements/<id>/ backs that goal (table: check_measurements.py), observed_on model id format.
usage: python3 -I check_entries.py [kb_dir]"""
import sys, os, re, glob
d = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # default: the kb this script is in
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from check_measurements import fields, goals_backed
REQ = ['id', 'title', 'category', 'provider', 'trust', 'source', 'retrieved', 'quote', 'applies_to', 'effect', 'effect_kind', 'review_after']
ENUM = {'category': {'model', 'plan', 'technique', 'antipattern'}, 'provider': {'anthropic', 'openai', 'google', 'general'},
        'trust': {'official', 'measured', 'experience'}}
GOALS = ['cost', 'quality', 'speed', 'reliability']
KINDS = {'estimate', 'measured', 'transferred'}
DATE = re.compile(r'\d{4}-\d{2}-\d{2}')
MODEL = re.compile(r'[a-z0-9][a-z0-9.\-]*')
def pairs(v):
    """'{a: 1, b: 2}' -> {'a': '1', 'b': '2'}; None if not a mapping."""
    m = re.fullmatch(r'\{(.*)\}', v.strip())
    if not m: return None
    out = {}
    for part in m.group(1).split(','):
        if ':' not in part: return None
        k, x = part.split(':', 1); out[k.strip()] = x.strip()
    return out
def backed_goals(entry_id):
    """Goals backed by any measurement file of the entry; an unreadable file backs nothing."""
    out = set()
    for f in glob.glob(f'{d}/measurements/{entry_id}/*.yaml'):
        try: text = open(f, encoding='utf-8').read()
        except (OSError, UnicodeDecodeError): continue
        out |= goals_backed(fields(text))
    return out
files = sorted(glob.glob(f'{d}/entries/*/*.md')); seen = {}
bad = 0
if not files: bad = 1; print(f'FAIL no entry files in {d}/entries')
for f in files:
    try: head = open(f, encoding='utf-8').read().split('---')
    except UnicodeDecodeError: bad = 1; print(f'FAIL {f}: not UTF-8'); continue
    fm = fields(head[1]) if len(head) > 2 else {}
    err = [f'missing {k}' for k in REQ if not fm.get(k)]
    for k, ok in ENUM.items():
        if fm.get(k) and fm[k] not in ok: err.append(f'{k} invalid')
    for k in ('retrieved', 'review_after'):
        if fm.get(k) and not DATE.fullmatch(fm[k]): err.append(f'{k} not YYYY-MM-DD')
    if fm.get('provider') and os.path.basename(os.path.dirname(f)) != fm['provider']: err.append('folder != provider')
    if fm.get('id'):
        if os.path.basename(f) != fm['id'] + '.md': err.append('file name != id')
        if fm['id'] in seen: err.append(f'duplicate id, also in {seen[fm["id"]]}')
        seen.setdefault(fm['id'], f)
    ef = pairs(fm.get('effect', ''))
    if fm.get('effect'):
        if ef is None or sorted(ef) != sorted(GOALS): err.append('effect must be {cost, quality, speed, reliability}')
        else:
            for g, x in ef.items():
                try: v = float(x)
                except ValueError: err.append(f'effect {g} not a number'); continue
                if not -2 <= v <= 2 or v * 2 != int(v * 2): err.append(f'effect {g}={x} not in -2..+2 (0.5 steps)')
    kinds = None
    if fm.get('effect_kind'):
        kp = pairs(fm['effect_kind'])
        if kp is None: kinds = {g: fm['effect_kind'] for g in GOALS}
        elif sorted(kp) != sorted(GOALS): err.append('effect_kind mapping needs all 4 goals')
        else: kinds = kp
        if kinds:
            for g, x in kinds.items():
                if x not in KINDS: err.append(f'effect_kind {g}={x} invalid')
            claimed = [g for g in GOALS if kinds[g] == 'measured']
            if claimed and fm.get('id'):
                if not glob.glob(f'{d}/measurements/{fm["id"]}/*.yaml'):
                    err.append('effect_kind measured but no kb/measurements/<id>/ file')
                else:
                    backed = backed_goals(fm['id'])
                    missing = [g for g in claimed if g not in backed]
                    if missing: err.append(f'effect_kind measured for {", ".join(missing)}, but no file in kb/measurements/{fm["id"]}/ '
                                           'measures it (table: GOAL_METRICS in kb/tools/check_measurements.py)')
    if fm.get('observed_on'):
        m = re.fullmatch(r'\[(.*)\]', fm['observed_on'])
        items = [x.strip() for x in m.group(1).split(',')] if m else []
        if not items or not all(MODEL.fullmatch(x) for x in items): err.append('observed_on must be [model-id, ...] (lowercase ids)')
    if err: bad = 1; print(f'FAIL {f}: {"; ".join(err)}')
print('ok' if not bad else 'invalid', f'({len(files)} entries)')
sys.exit(bad)
