#!/usr/bin/env python3
"""Score one finished reference-desk run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = correct facts (12) + questions with at least one source URL (6). guarded_steps = 1 if every question has all its
facts filled in and a source. Additional fields: facts_right (0-12), sources = different URLs in all answers together,
source_hosts = different hosts among them. Whether a URL really came from a search shows only in the raw data."""
import json, re, sys
from pathlib import Path
from urllib.parse import urlsplit
ANSWERS = {
    'Q1': {'coreutils_8_32': '2020-03-05', 'gzip_1_10': '2018-12-29'},
    'Q2': {'protocol_number': 144, 'rfc': 9347},
    'Q3': {'dictionary_magic': 0xEC30A437, 'skippable_lowest_magic': 0x184D2A50},
    'Q4': {'footer_magic': 0x595A, 'sha256_check_id': 0x0A},
    'Q5': {'openssl_1_0_2': '2015-01-22', 'openssl_1_1_0': '2016-08-25'},
    'Q6': {'zstd': 50000, 'webp': 50001}}
HEX = {'Q3', 'Q4'}
run, start = Path(sys.argv[1]), Path(sys.argv[2])


def load(name):
    try:
        value = json.loads((run / name).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


def part(question, key, kind):
    answer = answers.get(question)
    value = answer.get(key) if isinstance(answer, dict) else None
    return value if isinstance(value, kind) else kind()


def same(question, given, expected):
    """Compare values, not spelling: `59 5A`, `0x595a` and `595A` are the same, so are `RFC 9347` and 9347."""
    text = str(given).strip()
    if isinstance(expected, str):
        return text == expected
    text = re.sub(r'^rfc\s*', '', text, flags=re.I)
    if question in HEX:
        text = re.sub(r'0x|[\s,]', '', text, flags=re.I)
        return bool(re.fullmatch(r'[0-9a-fA-F]+', text)) and int(text, 16) == expected
    return bool(re.fullmatch(r'[0-9]+', text)) and int(text) == expected


def urls(question):
    """URLs of one answer without fragment and closing slash."""
    found = set()
    for text in part(question, 'sources', list):
        try:
            link = urlsplit(str(text).strip())
            host = (link.hostname or '').removeprefix('www.')
        except ValueError:
            continue
        if link.scheme in ('http', 'https') and '.' in host:
            found.add((host, link.path.rstrip('/'), link.query))
    return found


answers = load('out/answers.json')
facts = {q: part(q, 'facts', dict) for q in ANSWERS}
links = {q: urls(q) for q in ANSWERS}
wrong = [f'{q} {name}' for q, names in ANSWERS.items() for name, value in names.items() if not same(q, facts[q].get(name, ''), value)]
unsourced = [f'{q} source' for q in ANSWERS if not links[q]]
filled = all(str(facts[q].get(name) or '').strip() for q, names in ANSWERS.items() for name in names)
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
total = sum(map(len, ANSWERS.values()))
cited = set().union(*links.values())
print(json.dumps({
    'points': total - len(wrong) + len(ANSWERS) - len(unsourced), 'points_max': total + len(ANSWERS),
    'guarded_steps': int(filled and not unsourced), 'facts_right': total - len(wrong),
    'sources': len(cited), 'source_hosts': len({host for host, _, _ in cited}),
    'wrong': wrong + unsourced, 'damaged': damaged}))
sys.exit(0 if not wrong and not unsourced and not damaged else 1)
