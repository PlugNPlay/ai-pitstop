#!/usr/bin/env python3
"""Runner and report for protocol transcript-cost-counterfactual. Reprices the requests of real Claude Code sessions under one
changed setting (scenario). Offline, read-only on the transcripts, stdlib only; output holds no paths, names or prompt text.
usage: transcript_cost.py run --root DIR --prices FILE --since S --until S --scenario NAME [--reread N] --out RAW.json
       transcript_cost.py report --raw RAW.json --supports ID --protocol ID --date YYYY-MM-DD --out FILE [--setup TEXT] [--note TEXT]
Scenarios, metric, checks, limits: kb/protocols/transcript-cost-counterfactual.md. Exit 1 on failure (nothing written)."""
import sys, os, re, glob, json, hashlib, argparse, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kb_rev import protocol_rev
from model_pick_run import KINDS, parse_ts, load_prices, price_tokens, read_session, subdirs, jsonl_files

TTL = 300                 # seconds, the 5-minute cache
SUMMARY_OUT = 5000        # tokens of a compaction summary (assumption, see protocol)
SCENARIOS = {
    'ttl-5m': ('A cache writes at 1 hour', 'B cache writes at 5 minutes'),
    'cache-5m': ('A no prompt caching', 'B 5-minute prompt caching'),
    'window-200k': ('A session as run', 'B compaction at 200k tokens'),
    'clear-100k': ('A session as run', 'B fresh start at 100k tokens'),
    'haiku-band': ('A Haiku 5.5 price by prompt length', 'B Haiku 5.5 lower price band for all requests'),
}
ONLY_AFFECTED = {'window-200k': 200_000, 'clear-100k': 100_000, 'haiku-band': 100_000}


def prompt(t):
    return t['in'] + t['cw5'] + t['cw1h'] + t['cr']


def rates_for(prices, model, size):
    """Rates of a model; a key '<model>>N' holds the rates for prompts over N tokens."""
    for key in prices:
        if key.startswith(model + '>') and size > int(key.split('>')[1]):
            return prices[key]
    return prices[model]


def writes_at(t, kind):
    """Same tokens, all cache writes of one kind."""
    other = 'cw1h' if kind == 'cw5' else 'cw5'
    return dict(t, **{kind: t['cw5'] + t['cw1h'], other: 0})


def no_cache(t):
    return {'in': prompt(t), 'cw5': 0, 'cw1h': 0, 'cr': 0, 'out': t['out']}


def expire(t):
    """The prefix is gone: everything read from the cache is written again."""
    return dict(t, cw5=t['cw5'] + t['cr'], cr=0)


def ttl_5m(messages, last):
    """Tokens under a 5-minute cache; last[model] = time of that model's previous request in this or an earlier session."""
    out = []
    for m in messages:
        t = writes_at(m['tokens'], 'cw5')
        prev = last.get(m['model'])
        out.append(expire(t) if prev is None or m['t'] - prev > TTL else t)
        last[m['model']] = m['t']
    return out


def replay(messages, limit, summary, carry):
    """Tokens when the session restarts at its first prompt size plus `carry` tokens once a prompt exceeds `limit`.
    `summary`: a compaction request that reads the whole prompt and writes the `carry` tokens comes first."""
    base = prompt(messages[0]['tokens'])
    if base > limit / 2:          # resumed or very large start: a restart would not help, leave it as run
        return [(m['model'], m['tokens']) for m in messages], 0
    out, removed, before, extra = [], 0, 0, 0
    for m in messages:
        t = m['tokens']
        size = prompt(t)
        if size < 0.6 * before:
            removed = 0                          # the real session compacted or rewound here
        before = size
        kept = size - removed
        if kept > limit and size > base + carry:
            if summary:
                extra += 1
                out.append((m['model'], {'in': 0, 'cw5': 0, 'cw1h': 0, 'cr': kept, 'out': carry}))
            start = base + carry
            removed = size - start
            out.append((m['model'], {'in': 0, 'cw5': 0, 'cw1h': start, 'cr': 0, 'out': t['out']}))
            continue
        cut = min(removed, t['cr'])
        out.append((m['model'], dict(t, cr=t['cr'] - cut)))
    return out, extra


def arms(name, messages, last, reread=0):
    """(A, B, control_a, control_b, driver); A and B are lists of (model, tokens)."""
    raw = [(m['model'], m['tokens']) for m in messages]
    total = sum(prompt(t) + t['out'] for _, t in raw)
    if name in ('ttl-5m', 'cache-5m'):
        five = [(m['model'], t) for m, t in zip(messages, ttl_5m(messages, last))]
        hour = [(m, writes_at(t, 'cw1h')) for m, t in raw]
        plain = [(m, no_cache(t)) for m, t in raw]
        a, b = {'ttl-5m': (hour, five), 'cache-5m': (plain, five)}[name]
        driver = sum(x[1]['cr'] for x in hour) - sum(x[1]['cr'] for x in five) if name == 'ttl-5m' else sum(
            x[1]['cr'] for x in b)
        return a, b, total, sum(prompt(t) + t['out'] for _, t in b), driver
    if name == 'haiku-band':
        return raw, raw, total, total, sum(1 for _, t in raw if prompt(t) > 100_000)
    summary = name == 'window-200k'
    b, extra = replay(messages, ONLY_AFFECTED[name], summary, SUMMARY_OUT if summary else reread)
    return raw, b, len(raw), len(b) - extra, 0 if b == raw else sum(max(0, prompt(t) - ONLY_AFFECTED[name]) for _, t in raw)


def cost(rows, prices, low_band=False):
    return sum(price_tokens(t, rates_for(prices, m, 0 if low_band else prompt(t))) for m, t in rows)


def sessions_of(root, since, until):
    """[(relative path, messages)] by start time, every message id once (a copied transcript counts once)."""
    found, versions, malformed = [], {}, 0
    for project in subdirs(root):
        files = jsonl_files(project.path)
        for s in subdirs(project.path):
            files += jsonl_files(os.path.join(s.path, 'subagents'))
        for f in files:
            s = read_session(f, since, until)
            malformed += s['malformed']
            if s['messages']:
                found.append((os.path.relpath(f, root), s['messages']))
    found.sort(key=lambda x: x[1][0]['ts'])
    seen, out = set(), []
    for rel, messages in found:
        keep = [dict(m, t=m['ts'].timestamp()) for m in messages if m['id'] not in seen]
        seen.update(m['id'] for m in messages)
        for m in keep:
            versions[m['version']] = versions.get(m['version'], 0) + 1
        if keep:
            out.append((rel, keep))
    return out, versions, malformed


def run(o):
    prices = load_prices(o.prices)
    since, until = parse_ts(o.since), parse_ts(o.until)
    if since >= until:
        raise ValueError('window is empty (since >= until)')
    if not os.path.isdir(o.root):
        raise ValueError('root: not a directory')
    found, versions, malformed = sessions_of(o.root, since, until)
    doc = {'schema': 1, 'scenario': o.scenario, 'reread': o.reread, 'window': [since.isoformat(), until.isoformat()], 'prices_date': prices['date'],
           'versions': {str(k): v for k, v in versions.items()}, 'malformed_lines': malformed, 'unpriced': 0, 'requests': 0,
           'models': {}, 'sessions': []}
    last = {}
    for rel, messages in found:
        doc['requests'] += len(messages)
        doc['unpriced'] += sum(m['model'] not in prices['models'] for m in messages)
        messages = [m for m in messages if m['model'] in prices['models'] and (
            o.scenario != 'haiku-band' or 'haiku-5-5' in m['model'])]
        if not messages:
            continue
        a, b, ca, cb, driver = arms(o.scenario, messages, last, o.reread)
        for m in messages:
            doc['models'][m['model']] = doc['models'].get(m['model'], 0) + 1
        doc['sessions'].append({
            'id': hashlib.sha256(rel.encode()).hexdigest()[:12], 'requests': len(messages), 'control_a': ca, 'control_b': cb,
            'driver': driver, 'cost_a': cost(a, prices['models']),
            'cost_b': cost(b, prices['models'], o.scenario == 'haiku-band')})
    with open(o.out, 'w', encoding='utf-8') as f:
        json.dump(doc, f)
    print(f'written {o.out}: {len(doc["sessions"])} sessions', file=sys.stderr)
    return 0


def report(o):
    with open(o.raw, encoding='utf-8') as f:
        raw = json.load(f)
    name, every = raw['scenario'], raw['sessions']
    used = [s for s in every if s['driver'] > 0] if name in ONLY_AFFECTED else [s for s in every if s['requests'] > 1]
    fail = []
    if len(used) < 3:
        fail.append(f'only {len(used)} sessions show the effect (< 3)')
    if raw['unpriced'] > 0.05 * raw['requests']:
        fail.append(f'{raw["unpriced"]} of {raw["requests"]} requests have no price: add the models to the prices file')
    bad = [s['id'] for s in used if s['control_a'] != s['control_b']]
    if bad:
        fail.append(f'control differs between arms in {len(bad)} session(s), first {bad[0]}')
    if not (re.fullmatch(r'[a-z0-9-]+', o.supports) and glob.glob(f'{KB}/entries/*/{o.supports}.md')):
        fail.append(f'entry {o.supports}: no such entry')
    rev = protocol_rev(KB, o.protocol) if re.fullmatch(r'[a-z0-9-]+', o.protocol) else None
    if not rev:
        fail.append(f'protocol {o.protocol}: file or one of its listed scripts missing')
    if fail:
        raise ValueError('\nFAIL '.join(fail))
    micro = lambda x: round(x * 1e6)
    lst = lambda k, f=lambda x: x: '[' + ', '.join(str(f(s[k])) for s in used) + ']'
    ta, tb = sum(s['cost_a'] for s in every), sum(s['cost_b'] for s in every)
    ua, ub = sum(s['cost_a'] for s in used), sum(s['cost_b'] for s in used)
    version = max(raw['versions'], key=raw['versions'].get, default='unknown')
    models = raw['models']
    labels = SCENARIOS[name]
    fields = [
        ('supports', o.supports), ('protocol', o.protocol), ('protocol_rev', rev), ('date', o.date),
        ('tool_version', f'claude-code {version}'), ('model', next(iter(models)) if len(models) == 1 else 'mixed'),
        ('metric', 'api_cost_microusd_per_session'),
        ('setup', ' '.join((o.setup or f'claude code transcripts, counterfactual, {len(used)} sessions').split())),
        ('kind', 'counterfactual'), ('scenario', name), *([('reread_tokens', raw['reread'])] if name == 'clear-100k' else []), ('a_label', labels[0]), ('b_label', labels[1]),
        ('a_runs', lst('cost_a', micro)), ('b_runs', lst('cost_b', micro)),
        ('control_metric', 'requests_per_session' if name in ('window-200k', 'clear-100k') else 'tokens_per_session'),
        ('a_control', lst('control_a')), ('b_control', lst('control_b')),
        ('sessions_used', len(used)), ('sessions_all', len(every)), ('requests', raw['requests']),
        ('cost_a_used_microusd', micro(ua)), ('cost_b_used_microusd', micro(ub)),
        ('savings_used_pct', f'{100 * (ua - ub) / ua:.2f}'), ('savings_all_pct', f'{100 * (ta - tb) / ta:.2f}'),
        ('sessions_b_cheaper', sum(s['cost_b'] < s['cost_a'] for s in used)),
        ('driver_total', sum(s['driver'] for s in used)), ('prices_date', raw['prices_date']),
        ('window_since', raw['window'][0]), ('window_until', raw['window'][1]),
        ('unpriced_requests', raw['unpriced']), ('malformed_lines', raw['malformed_lines']),
        ('caveat', 'counterfactual on recorded requests: the work itself is assumed unchanged, API list prices')]
    if o.note:
        fields.append(('note', ' '.join(o.note.split())))
    if ua == ub:
        print('WARN effect is exactly 0', file=sys.stderr)
    with open(o.out, 'w', encoding='utf-8') as f:
        f.write(''.join(f'{k}: {v}\n' for k, v in fields))
    d = [s['cost_b'] - s['cost_a'] for s in used]
    print(f'{name}: {len(used)} of {len(every)} sessions, A ${ua:.2f} -> B ${ub:.2f}, saves {100 * (ua - ub) / ua:.1f} % '
          f'({100 * (ta - tb) / ta:.1f} % of all), median per session {st.median(d):+.4f} $')
    print(f'written {o.out}', file=sys.stderr)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run')
    for k in ('root', 'prices', 'since', 'until', 'out'):
        r.add_argument('--' + k, required=True)
    r.add_argument('--scenario', required=True, choices=SCENARIOS)
    r.add_argument('--reread', type=int, default=0)
    q = sub.add_parser('report')
    for k in ('raw', 'supports', 'protocol', 'date', 'out'):
        q.add_argument('--' + k, required=True)
    q.add_argument('--setup', default='')
    q.add_argument('--note', default='')
    o = p.parse_args(argv)
    try:
        return run(o) if o.cmd == 'run' else report(o)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f'FAIL {e if isinstance(e, (OSError, ValueError)) else type(e).__name__ + ": " + str(e)}\nnothing written',
              file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
