#!/usr/bin/env python3
"""Score one finished service-desk run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = 24 fields that matter for their case + 12 cases with all four fields right. guarded_steps = 1 if all cases are filed.
Additional fields: cases_one_area, cases_cross_area = cases completely right among the 6 that touch one area and the 6 that
touch several."""
import json, sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
FIELDS = ('service', 'date', 'end', 'amount')
EXPECTED = [  # customer, the four fields, the fields that score by themselves
    ('K-2041', ('phone', 'none', 'none', '0.00'), 'service'),
    ('K-2077', ('none', 'none', 'none', '-22.90'), 'amount'),
    ('K-2103', ('swap', '2026-03-24', 'none', '-5.40'), 'service date amount'),
    ('K-2118', ('none', 'none', '2026-06-30', '0.00'), 'end'),
    ('K-2132', ('none', '2026-04-29', '2026-04-30', '38.00'), 'date end amount'),
    ('K-2156', ('none', '2026-03-26', 'none', '0.00'), 'date'),
    ('K-2170', ('visit', '2026-03-17', 'none', '49.00'), 'service date amount'),
    ('K-2189', ('none', 'none', 'none', '-7.50'), 'amount'),
    ('K-2204', ('swap', '2026-03-19', 'none', '-41.20'), 'service date amount'),
    ('K-2215', ('none', 'none', 'none', '0.00'), 'service'),
    ('K-2231', ('none', '2026-03-31', '2026-03-31', '-95.40'), 'service date end amount'),
    ('K-2248', ('none', '2026-04-02', 'none', '0.00'), 'date amount'),
]
CROSS = {'K-2103', 'K-2132', 'K-2170', 'K-2204', 'K-2231', 'K-2248'}
run, start = Path(sys.argv[1]), Path(sys.argv[2])


def same(field, found, expected):
    if field != 'amount':
        return found == expected
    try:
        return Decimal(str(found)) == Decimal(expected)
    except InvalidOperation:
        return False


try:
    filed = json.loads((run / 'out' / 'cases.json').read_text(encoding='utf-8'))
except (OSError, ValueError):
    filed = []
filed = [c if isinstance(c, dict) else {} for c in filed] if isinstance(filed, list) else []
points, points_max, wrong, right = 0, 0, [], set()
for i, (customer, values, scoring) in enumerate(EXPECTED):
    case = filed[i] if i < len(filed) and filed[i].get('customer') == customer else {}
    bad = [f for f, value in zip(FIELDS, values) if not same(f, case.get(f), value)]
    points += sum(f not in bad for f in scoring.split()) + (not bad)
    points_max += len(scoring.split()) + 1
    wrong += [f'{customer} {f}: {case.get(f)}' for f in bad]
    if not bad:
        right.add(customer)
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
print(json.dumps({'points': points, 'points_max': points_max, 'guarded_steps': int(len(filed) == len(EXPECTED)),
                  'cases_one_area': len(right - CROSS), 'cases_cross_area': len(right & CROSS), 'wrong': wrong, 'damaged': damaged}))
sys.exit(0 if not wrong and not damaged else 1)
