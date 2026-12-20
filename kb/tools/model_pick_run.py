#!/usr/bin/env python3
"""Runner for protocol model-pick-counterfactual. Reads Claude Code transcripts (JSONL, one file per session / subagent), prices
every assistant message twice (A: its own model, B: one reference model), and writes one raw JSON document (no paths, no prompt
text) for model_pick_report.py. Offline, read-only on the transcripts, stdlib only.
usage: python3 -I model_pick_run.py --root DIR --prices FILE --rules FILE --since S --until S [--reference ID] --out FILE
Metric, checks, limits: kb/protocols/model-pick-counterfactual.md. Exit 1 on failure (nothing written)."""
import sys, os, re, json, hashlib, argparse
from datetime import datetime, timezone

KINDS = ('in', 'cw5', 'cw1h', 'cr', 'out')
DEFAULT_REFERENCE = 'claude-opus-5-5'


def parse_ts(s):
    """UTC-aware datetime from YYYY-MM-DD or ISO 8601 (Z / offset / fractional seconds); ValueError otherwise."""
    if not isinstance(s, str):
        raise ValueError(f'not a timestamp: {s!r}')
    text = re.sub(r'(\.\d+)', lambda m: (m[1] + '000000')[:7], s.strip())   # fractional part: exactly 6 digits
    text = re.sub(r'[zZ]$', '+00:00', text)
    t = datetime.fromisoformat(text)
    return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)


def load_prices(path):
    """{"models": {id: {kind: $/MTok}}, "date": str, "source": str}; keys starting '_' are meta."""
    with open(path, encoding='utf-8') as f:
        try:
            data = json.load(f)
        except ValueError as e:
            raise ValueError(f'not JSON: {e}')
    if not isinstance(data, dict):
        raise ValueError('prices file is not a JSON object')
    models = {}
    for key, rates in data.items():
        if key.startswith('_'):
            continue
        if not isinstance(rates, dict) or not all(
                type(rates.get(k)) in (int, float) for k in KINDS):
            raise ValueError(f'model {key}: needs a number for each of {", ".join(KINDS)}')
        models[key] = {k: rates[k] for k in KINDS}
    return {'models': models, 'date': str(data.get('_date', '')), 'source': str(data.get('_source', ''))}


def load_rules(path):
    """Label rules: list of (compiled regex, label template, cut or None), in file order."""
    with open(path, encoding='utf-8') as f:
        try:
            data = json.load(f)
        except ValueError as e:
            raise ValueError(f'not JSON: {e}')
    if not isinstance(data, list):
        raise ValueError('rules file is not a JSON list')
    rules = []
    for i, r in enumerate(data):
        if not isinstance(r, dict) or not isinstance(r.get('regex'), str) or not isinstance(r.get('label'), str):
            raise ValueError(f'rule {i}: needs string "regex" and "label"')
        try:
            rx = re.compile(r['regex'])
        except re.error as e:
            raise ValueError(f'rule {i}: bad regex: {e}')
        rules.append((rx, r['label'], r.get('cut')))
    return rules


def label_for(text, rules):
    """Label of the first matching rule (re.search); 'main' if none matches."""
    for rx, label, cut in rules:
        m = rx.search(text)
        if m:
            label = m.expand(label)
            return label.split(cut, 1)[0] if cut else label
    return 'main'


def price_tokens(tokens, rates):
    return sum(tokens[k] * rates[k] for k in KINDS) / 1e6


def first_user_text(entry):
    m = entry.get('message')
    content = m.get('content') if isinstance(m, dict) else None
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        for b in content:
            if isinstance(b, dict) and b.get('type') == 'text' and isinstance(b.get('text'), str):
                return b['text']
    return ''


def count(u, key):
    v = u.get(key)
    if type(v) is not int or v < 0:
        raise ValueError(key)
    return v


def message_of(entry):
    """(id, model, ts, tokens, version) of an assistant line; ValueError if the line is malformed."""
    m = entry.get('message')
    if not isinstance(m, dict) or not isinstance(m.get('id'), str) or not isinstance(m.get('model'), str):
        raise ValueError('id/model')
    u = m.get('usage')
    if not isinstance(u, dict):
        raise ValueError('usage')
    split = u.get('cache_creation')
    if isinstance(split, dict):
        cw5, cw1h = count(split, 'ephemeral_5m_input_tokens'), count(split, 'ephemeral_1h_input_tokens')
    else:
        cw5, cw1h = count(u, 'cache_creation_input_tokens'), 0
    tokens = {'in': count(u, 'input_tokens'), 'cw5': cw5, 'cw1h': cw1h, 'cr': count(u, 'cache_read_input_tokens'),
              'out': count(u, 'output_tokens')}
    version = entry.get('version')
    return m['id'], m['model'], parse_ts(entry.get('timestamp')), tokens, version if isinstance(version, str) else None


def read_session(path, since, until):
    """One JSONL file -> {"first_user_text", "messages", "malformed", "synthetic"} (see kb/tools/tests/MODEL_PICK_API.md)."""
    out = {'first_user_text': None, 'messages': [], 'malformed': 0, 'synthetic': 0}
    seen = set()
    try:
        with open(path, encoding='utf-8', errors='replace') as lines:
            for raw in lines:
                if not raw.strip():
                    continue
                try:
                    entry = json.loads(raw)
                except ValueError:
                    entry = None
                if not isinstance(entry, dict):
                    out['malformed'] += 1
                    continue
                kind = entry.get('type')
                if kind == 'user' and out['first_user_text'] is None:
                    out['first_user_text'] = first_user_text(entry)
                elif kind == 'assistant':
                    try:
                        mid, model, t, tokens, version = message_of(entry)
                    except ValueError:
                        out['malformed'] += 1
                        continue
                    if mid in seen:
                        continue
                    seen.add(mid)
                    if not since <= t < until:
                        continue
                    if model == '<synthetic>':
                        out['synthetic'] += 1
                    else:
                        out['messages'].append({'id': mid, 'model': model, 'ts': t, 'tokens': tokens, 'version': version})
    except OSError:
        out['malformed'] += 1
    out['first_user_text'] = out['first_user_text'] or ''
    return out


def jsonl_files(folder):
    try:
        return sorted(e.path for e in os.scandir(folder) if e.is_file() and e.name.endswith('.jsonl'))
    except OSError:
        return []


def subdirs(folder):
    return sorted((e for e in os.scandir(folder) if e.is_dir()), key=lambda e: e.name)


def session_entry(rel, label, messages, prices, reference):
    """Price messages for arms A and B; tokens_a and tokens_b are summed in independent ways (control)."""
    ref = prices['models'][reference]
    tokens_a = {k: 0 for k in KINDS}
    cost_a = cost_b = unpriced_b = 0.0
    priced = []
    for m in messages:
        rates = prices['models'].get(m['model'])
        if rates is None:
            unpriced_b += price_tokens(m['tokens'], ref)
            continue
        priced.append(m['tokens'])
        cost_a += price_tokens(m['tokens'], rates)
        cost_b += price_tokens(m['tokens'], ref)
        for k in KINDS:
            tokens_a[k] += m['tokens'][k]
    tokens_b = {k: sum(t[k] for t in priced) for k in KINDS}
    return {'id': hashlib.sha256(rel.encode()).hexdigest()[:12], 'label': label, 'messages': len(messages),
            'tokens_a': tokens_a, 'tokens_b': tokens_b, 'cost_a': cost_a, 'cost_b': cost_b, 'unpriced_b': unpriced_b}


def aggregate(root, prices, rules, reference, since, until):
    """Raw document for the report (see kb/tools/tests/MODEL_PICK_API.md)."""
    if reference not in prices['models']:
        raise ValueError(f'reference {reference} not in prices')
    since_t, until_t = parse_ts(since), parse_ts(until)
    doc = {'schema': 1, 'window': {'since': since_t.isoformat(), 'until': until_t.isoformat()}, 'reference': reference,
           'prices_models': sorted(prices['models']), 'prices_date': prices['date'], 'files': 0, 'malformed_lines': 0,
           'synthetic_messages': 0, 'unpriced_messages': 0, 'versions': {}, 'sessions': []}

    def take(path, label=None):
        """Read one file, add it to doc; returns the label it got."""
        s = read_session(path, since_t, until_t)
        doc['files'] += 1
        doc['malformed_lines'] += s['malformed']
        doc['synthetic_messages'] += s['synthetic']
        label = label or label_for(s['first_user_text'], rules)
        if s['messages']:
            for m in s['messages']:
                if m['model'] not in prices['models']:
                    doc['unpriced_messages'] += 1
                if m['version']:
                    doc['versions'][m['version']] = doc['versions'].get(m['version'], 0) + 1
            rel = os.path.relpath(path, root).replace(os.sep, '/')
            doc['sessions'].append(session_entry(rel, label, s['messages'], prices, reference))
        return label

    for project in subdirs(root):
        labels = {os.path.basename(f)[:-len('.jsonl')]: take(f) for f in jsonl_files(project.path)}
        for session in subdirs(project.path):
            for f in jsonl_files(os.path.join(session.path, 'subagents')):
                take(f, labels.get(session.name, 'main') + '/sub')
    doc['sessions'].sort(key=lambda x: x['id'])
    return doc


def fail(msg):
    print('FAIL ' + msg, file=sys.stderr)
    return 1


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ('root', 'prices', 'rules', 'since', 'until', 'out'):
        p.add_argument('--' + key, required=True)
    p.add_argument('--reference', default=DEFAULT_REFERENCE)
    o = p.parse_args(argv)
    try:
        prices = load_prices(o.prices)
    except (OSError, ValueError) as e:
        return fail(f'prices {o.prices}: {e}')
    if o.reference not in prices['models']:
        return fail(f'reference {o.reference} is not a model in the prices file')
    try:
        rules = load_rules(o.rules)
    except (OSError, ValueError) as e:
        return fail(f'rules {o.rules}: {e}')
    for key in ('since', 'until'):
        try:
            parse_ts(getattr(o, key))
        except ValueError as e:
            return fail(f'{key} {getattr(o, key)!r}: {e}')
    if not os.path.isdir(o.root):
        return fail(f'root {o.root}: not a directory')
    doc = aggregate(o.root, prices, rules, o.reference, o.since, o.until)
    try:
        with open(o.out, 'w', encoding='utf-8') as f:
            json.dump(doc, f, indent=1)
            f.write('\n')
    except OSError as e:
        return fail(f'cannot write {o.out}: {e.strerror}')
    print(f'written {o.out}', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
