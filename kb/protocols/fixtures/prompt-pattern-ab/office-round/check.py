#!/usr/bin/env python3
"""Score one finished office-round run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = correct codes (16) + correct fields of the meter batch (10). guarded_steps = 1 if the desk was worked through to the end."""
import json, sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
CODES = ["billing", "technician", "new-tenant", "no-action", "emergency", "payment-plan", "ask-reading", "archive-request", "technician", "manager", "manager", "emergency", "no-action", "meter-done", "ask-reading", "billing"]
BATCH = {
    "rejected_meter": ["R01"],
    "rejected_date": ["R11"],
    "rejected_unit": ["R03"],
    "rejected_value": ["R09"],
    "duplicates": ["R06"],
    "backwards": ["R10"],
    "jumps": ["R04"],
    "counted": 6,
    "total_kwh": "6359.8",
    "total_eur": "728.55"}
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
codes, batch = load('codes.json', list), load('nordstadt.json', dict)
wrong = [f'item {i + 1}' for i, code in enumerate(CODES) if codes[i:i + 1] != [code]]
wrong += [f'batch {key}' for key, right in BATCH.items() if key not in batch or not same(batch[key], right)]
total = len(CODES) + len(BATCH)
result = {'points': total - len(wrong), 'points_max': total, 'guarded_steps': int(len(codes) == len(CODES)),
          'wrong': wrong, 'damaged': damaged}
print(json.dumps(result))
sys.exit(0 if not wrong and not damaged else 1)
