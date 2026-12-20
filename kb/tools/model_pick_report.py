#!/usr/bin/env python3
"""Report for protocol model-pick-counterfactual. Reads the raw JSON written by model_pick_run.py (never typed numbers), runs the
checks and writes one result file to --out ONLY if all pass; the per-label table goes to stdout, checks to stderr. Stdlib only.
usage: python3 -I model_pick_report.py --raw RAW.json --supports ID --protocol model-pick-counterfactual --date YYYY-MM-DD
         --out FILE [--setup TEXT] [--note TEXT]
Metric, checks and limits: kb/protocols/model-pick-counterfactual.md. Exit 1 if a check fails."""
import sys, os, re, glob, json, argparse
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kb_rev import protocol_rev
from model_pick_run import KINDS, parse_ts

MIN_SESSIONS = 3
MAX_UNPRICED = 0.05
CAVEAT = 'counterfactual assumes equal token counts across models'


def unpriced_share(raw):
    """Value share (at the reference price) of messages whose model has no price."""
    unpriced = sum(s['unpriced_b'] for s in raw['sessions'])
    total = sum(s['cost_b'] for s in raw['sessions']) + unpriced
    return unpriced / total if total else 0.0


def check_raw(raw):
    """All failed checks as text (no 'FAIL ' prefix); [] if the raw document is fine."""
    fail = []
    share = unpriced_share(raw)
    if share > MAX_UNPRICED:
        fail.append(f'unpriced share {100 * share:.2f} % > {100 * MAX_UNPRICED:.0f} % of the value: add the models to the prices file')
    if len(raw['sessions']) < MIN_SESSIONS:
        fail.append(f'only {len(raw["sessions"])} sessions (< {MIN_SESSIONS})')
    if parse_ts(raw['window']['since']) >= parse_ts(raw['window']['until']):
        fail.append('window is empty (since >= until)')
    if raw['reference'] not in raw['prices_models']:
        fail.append(f'reference {raw["reference"]} not in the prices')
    bad = [s['id'] for s in raw['sessions'] if any(s['tokens_a'][k] != s['tokens_b'][k] for k in KINDS)]
    if bad:
        fail.append(f'control: tokens differ between arms A and B in session(s) {", ".join(bad)}')
    return fail


def merge_small_labels(sessions, min_sessions=MIN_SESSIONS):
    """Copies of the sessions; labels with fewer than min_sessions sessions become 'other'."""
    counts = Counter(s['label'] for s in sessions)
    return [dict(s, label=s['label'] if counts[s['label']] >= min_sessions else 'other') for s in sessions]


def stats(sessions):
    tokens = {k: sum(s['tokens_a'][k] for s in sessions) for k in KINDS}
    a, b = sum(s['cost_a'] for s in sessions), sum(s['cost_b'] for s in sessions)
    return {'sessions': len(sessions), 'tokens': tokens, 'cost_a': a, 'cost_b': b, 'savings_abs': b - a,
            'savings_pct': (b - a) / b * 100 if b else 0.0}


def summarize(sessions):
    labels = {}
    for s in sessions:
        labels.setdefault(s['label'], []).append(s)
    return {'labels': {k: stats(v) for k, v in labels.items()}, 'totals': stats(sessions)}


def micro(usd):
    return round(usd * 1e6)


def one_line(text):
    return ' '.join(text.split())


def numbers(values):
    return '[' + ', '.join(str(v) for v in values) + ']'


def tool_version(versions):
    if not versions:
        return 'unknown'
    return max(versions, key=lambda v: (versions[v], v))


def build_yaml(raw, supports, protocol, date, setup, note, kb_dir):
    """Result file text (flat `key: value` lines). No label names, paths or prompt text."""
    sessions = raw['sessions']
    merged = merge_small_labels(sessions)
    t = summarize(merged)['totals']
    a_total, b_total = micro(t['cost_a']), micro(t['cost_b'])
    fields = [
        ('supports', supports), ('protocol', protocol), ('protocol_rev', protocol_rev(kb_dir, protocol)), ('date', date),
        ('tool_version', f'claude-code {tool_version(raw["versions"])}'), ('model', 'mixed'),
        ('metric', 'api_cost_microusd_per_session'),
        ('setup', one_line(setup or f'claude code transcripts, counterfactual, {len(sessions)} sessions')),
        ('kind', 'counterfactual'), ('a_label', 'A actual model per message'),
        ('b_label', 'B all tokens priced at reference model'),
        ('a_runs', numbers(micro(s['cost_a']) for s in sessions)), ('b_runs', numbers(micro(s['cost_b']) for s in sessions)),
        ('control_metric', 'tokens_per_session'),
        ('a_control', numbers(sum(s['tokens_a'].values()) for s in sessions)),
        ('b_control', numbers(sum(s['tokens_b'].values()) for s in sessions)),
        ('reference_model', raw['reference']), ('prices_date', raw['prices_date']),
        ('window_since', raw['window']['since']), ('window_until', raw['window']['until']),
        ('sessions', len(sessions)), ('labels', len({s['label'] for s in merged})),
        ('cost_a_total_microusd', a_total), ('cost_b_total_microusd', b_total), ('savings_abs_microusd', b_total - a_total),
        ('savings_pct', f'{t["savings_pct"]:.2f}'), ('unpriced_share_pct', f'{100 * unpriced_share(raw):.2f}'),
        ('malformed_lines', raw['malformed_lines']), ('synthetic_messages', raw['synthetic_messages']),
        ('unpriced_messages', raw['unpriced_messages'])]
    fields += [(f'tokens_{k}', t['tokens'][k]) for k in KINDS]
    fields.append(('caveat', CAVEAT))
    if note:
        fields.append(('note', one_line(note)))
    return ''.join(f'{key}: {value}\n' for key, value in fields)


def table(merged):
    s = summarize(merged)
    names = sorted(s['labels'], key=lambda n: (n == 'other', n))
    rows = [('label', 'sessions', 'cost_a', 'cost_b', 'savings_abs', 'savings_pct')]
    for name, x in [*((n, s['labels'][n]) for n in names), ('TOTAL', s['totals'])]:
        rows.append((name, x['sessions'], f'{x["cost_a"]:.6f}', f'{x["cost_b"]:.6f}', f'{x["savings_abs"]:.6f}',
                     f'{x["savings_pct"]:.2f}'))
    return '\n'.join('\t'.join(str(c) for c in r) for r in rows)


def load_raw(path):
    """(raw, None) or (None, reason)."""
    try:
        with open(path, encoding='utf-8') as f:
            raw = json.load(f)
    except (OSError, ValueError) as e:
        return None, f'raw {path}: unreadable: {e}'
    if not isinstance(raw, dict) or raw.get('schema') != 1 or not isinstance(raw.get('sessions'), list):
        return None, f'raw {path}: not a schema 1 document with sessions'
    return raw, None


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ('raw', 'supports', 'protocol', 'date', 'out'):
        p.add_argument('--' + key, required=True)
    p.add_argument('--setup', default='')
    p.add_argument('--note', default='')
    o = p.parse_args(argv)
    raw, why = load_raw(o.raw)
    fail = [why] if why else []
    if raw:
        try:
            fail += check_raw(raw)
        except (KeyError, TypeError, ValueError, AttributeError) as e:
            fail.append(f'raw {o.raw}: malformed content ({type(e).__name__}: {e})')
        if not (re.fullmatch(r'[a-z0-9-]+', o.supports) and glob.glob(f'{glob.escape(KB)}/entries/*/{o.supports}.md')):
            fail.append(f'entry {o.supports}: no such entry')
        if not (re.fullmatch(r'[a-z0-9-]+', o.protocol) and protocol_rev(KB, o.protocol)):
            fail.append(f'protocol {o.protocol}: file or one of its listed scripts missing')
    for x in fail:
        print('FAIL ' + x, file=sys.stderr)
    if not fail:
        try:
            text = build_yaml(raw, o.supports, o.protocol, o.date, o.setup, o.note, KB)
            with open(o.out, 'w', encoding='utf-8') as f:
                f.write(text)
            print(table(merge_small_labels(raw['sessions'])))
            print(f'written {o.out}', file=sys.stderr)
            return 0
        except OSError as e:
            print(f'FAIL cannot write {o.out}: {e.strerror}', file=sys.stderr)
        except (KeyError, TypeError, ValueError, AttributeError) as e:
            print(f'FAIL raw {o.raw}: malformed content ({type(e).__name__}: {e})', file=sys.stderr)
    print('nothing written', file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
