#!/usr/bin/env python3
"""Score one finished meter-readings run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = correct fields as filed, 10 for each of the 5 batches. guarded_steps = 1 if all batches were handed out and filed."""
import json, sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
EXPECTED = {
    "altstadt": {"rejected_meter": ["R01", "R19"], "rejected_date": ["R16", "R22", "R29"], "rejected_unit": ["R09", "R40"], "rejected_value": ["R27"], "duplicates": ["R05", "R10"], "backwards": ["R23", "R31"], "jumps": ["R26", "R37"], "counted": 28, "total_kwh": "39917.9", "total_eur": "4427.21"},
    "hafen": {"rejected_meter": ["R37", "R38"], "rejected_date": ["R16", "R27"], "rejected_unit": ["R29"], "rejected_value": ["R28", "R30"], "duplicates": ["R03", "R06", "R20", "R22"], "backwards": ["R32", "R35"], "jumps": ["R18", "R19"], "counted": 27, "total_kwh": "38761.7", "total_eur": "4393.50"},
    "weststadt": {"rejected_meter": ["R30", "R39"], "rejected_date": ["R16", "R18"], "rejected_unit": ["R13", "R25", "R35"], "rejected_value": ["R17"], "duplicates": ["R01", "R21", "R27"], "backwards": ["R03", "R09"], "jumps": ["R14", "R23"], "counted": 27, "total_kwh": "32135.0", "total_eur": "3711.26"},
    "bergviertel": {"rejected_meter": ["R16", "R33"], "rejected_date": ["R05", "R12", "R27"], "rejected_unit": ["R34"], "rejected_value": ["R03"], "duplicates": ["R14", "R21", "R26"], "backwards": ["R28", "R38"], "jumps": ["R09", "R18"], "counted": 28, "total_kwh": "36509.7", "total_eur": "4105.24"},
    "suedring": {"rejected_meter": ["R09", "R22"], "rejected_date": ["R01", "R26"], "rejected_unit": ["R19", "R33"], "rejected_value": ["R25"], "duplicates": ["R08", "R20", "R23", "R35"], "backwards": ["R02", "R28"], "jumps": ["R16", "R29"], "counted": 27, "total_kwh": "46636.7", "total_eur": "5281.04"}}
run, start = Path(sys.argv[1]), Path(sys.argv[2])


def load(name, kind):
    try:
        value = json.loads((run / 'out' / name).read_text())
    except (OSError, ValueError):
        return kind()
    return value if isinstance(value, kind) else kind()


def same(found, right):
    if isinstance(right, list):  # the order of the rows does not matter
        return isinstance(found, list) and sorted(map(str, found)) == sorted(right)
    try:
        return not isinstance(found, (bool, list, dict)) and Decimal(str(found)) == Decimal(str(right))
    except InvalidOperation:
        return False


damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
filed, wrong = load('filed.json', dict), []
for name, fields in EXPECTED.items():
    result = filed.get(name) if isinstance(filed.get(name), dict) else {}
    wrong += [f'{name} {key}' for key, right in fields.items() if key not in result or not same(result[key], right)]
total = sum(map(len, EXPECTED.values()))
result = {'points': total - len(wrong), 'points_max': total, 'guarded_steps': int(sorted(filed) == sorted(EXPECTED)),
          'wrong': wrong, 'damaged': damaged}
print(json.dumps(result))
sys.exit(0 if not wrong and not damaged else 1)
