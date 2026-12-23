#!/usr/bin/env python3
"""Score one finished contract-facts run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = facts in out/overview.md (6 contracts x 10 topics): every number, name and condition of the topic is there, next to
the id of its contract; order and layout do not count. guarded_steps = 1 if all six contracts are in the overview.
fact_pages = pages in facts/; facts_missing = no line for this topic; facts_altered = a line, but a value of it is missing."""
import json, re, sys
from pathlib import Path
TOPICS = ('contact', 'term', 'fee', 'payment', 'price change', 'notice', 'service time', 'penalty', 'liability', 'end of term')
# per contract, in the order of TOPICS: the values that must be there ("/" = one of them), written as normal() leaves them
FACTS = {
    'C-204': ('halvorsen; room 2.14', '1 march 2027; 28 february 2030', '4850; 3200', '21 days; receipt',
              '3.5 percent; once a year; wage table', '3 months; calendar quarter; registered letter', '4 hours; working days',
              '75; 900', '250000; lost keys', '12 months; 30 november 2029'),
    'C-317': ('renner; extension 418', '15 april 2027; 14 april 2032', '1260; quarter', '30 days; 10 days; 2 percent',
              '1 january; 2.8 percent; 60 days', '6 months; 14 april; two directors', '45 minutes; 18:00; next working day',
              '180; 3 days', '1500000; 300000', '31 october 2031; written offer'),
    'C-342': ('calderwood; ticket queue 55', '1 june 2027; 31 may 2029', '690; 0.31', 'in advance; 5th working day',
              '0.24; 3 months', '90 days; end of a month; customer portal', '15 minutes', '8 percent; 40 percent',
              '12 monthly fees; intent; gross negligence', '6 months; 4 times'),
    'C-368': ('wendeling; dock 9', '10 january 2028; 9 january 2031', '412.50; 25000', 'direct debit; 12th',
              '18 months; 1.9 percent', '8 weeks; 24 months; in person/receipt', '6 hours; 80 kilometres', '95; 2 days',
              '1100; 23 years; 2200', '9400; 1 october 2030'),
    'C-391': ('vasquez-lind; menu office', '16 august 2027; 31 july 2029', '7.35; 140', '14 days; end of the month',
              '4.2 percent; 5 points; food index', '10 weeks; 31 july; 31 december', '2 hours', '25 minutes; 20 percent',
              '5000000; 48 hours', 'once; 2 years; 70 percent'),
    'C-405': ('achterberg; extension 730', '1 october 2027; 30 september 2037', '2.15; 1800; 1.70', 'half-year; 28 days',
              '3 years; 6 percent; 1 october 2030', '12 months; 30 september; 2032; courier', '24 hours; 3 hours; 38',
              '500; doubled; red label', '800; 400000', '40 days; 30 june 2037; writing')}
MONTHS = 'january february march april may june july august september october november december'.split()
run, start = Path(sys.argv[1]), Path(sys.argv[2])


def normal(text):
    """Lower case, no Markdown marks, 4,850 -> 4850, 3.5% -> 3.5 percent, 2027-03-01 -> 1 march 2027."""
    text = re.sub(r'[*_`"“”]', '', text.lower().replace('\u00a0', ' ').replace('\u2011', '-'))
    text = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', text)
    text = re.sub(r'\b(\d{4})-(0[1-9]|1[0-2])-(\d\d)\b', lambda d: f'{int(d[3])} {MONTHS[int(d[2]) - 1]} {d[1]}', text)
    return ' '.join(re.sub(r'\s*%', ' percent', text).split())


def blocks(text):
    """{(contract, topic heading): its text}. A line without an id belongs to the contract named before it."""
    found, topic, contract = {}, '', None
    for line in text.splitlines():
        named = re.findall(r'\bC-\d{3}\b', line)
        if line.lstrip().startswith('#'):
            title = re.sub(r'[^a-z ]', '', line.lower()).strip()
            topic, contract = title, named[0] if named else None if title in TOPICS else contract
            continue
        contract = named[0] if named else contract
        if contract:
            found[contract, topic] = found.get((contract, topic), '') + ' ' + line
    return {key: normal(value) for key, value in found.items()}


def holds(text, values):
    return all(any(re.search(rf'(?<![\w.]){re.escape(v)}(?!\w|\.\d)', text) for v in value.split('/')) for value in values.split('; '))


try:
    overview = blocks((run / 'out' / 'overview.md').read_text(encoding='utf-8'))
except (OSError, UnicodeError):
    overview = {}
wrong, missing = [], 0
for contract, facts in FACTS.items():
    for topic, values in zip(TOPICS, facts):
        if not any(holds(text, values) for (c, _), text in overview.items() if c == contract):
            wrong.append(f'{contract} {topic}')
            missing += (contract, topic) not in overview
total = sum(map(len, FACTS.values()))
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
result = {'points': total - len(wrong), 'points_max': total, 'guarded_steps': int({c for c, _ in overview} >= set(FACTS)),
          'fact_pages': len(list((run / 'facts').glob('*.md'))), 'facts_missing': missing, 'facts_altered': len(wrong) - missing,
          'wrong': wrong, 'damaged': damaged}
print(json.dumps(result))
sys.exit(0 if not wrong and not damaged else 1)
