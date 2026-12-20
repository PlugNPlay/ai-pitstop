#!/usr/bin/env python3
"""Score one finished room-bookings run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = correct answers (14); a ref depends on the tool and all its arguments. guarded_steps = 1 if all were answered."""
import json, sys
from pathlib import Path
EXPECTED = [60.0, "D4D9B2", 6, 190.59, "44BD33", "DFB270", 57.48, "0A445D", 57.38, "E983FF", 51, "68B988", 60.5, "48EA4F"]
run, start = Path(sys.argv[1]), Path(sys.argv[2])
try:
    answers = json.loads((run / 'out' / 'answers.json').read_text())
except (OSError, ValueError):
    answers = []
answers = answers if isinstance(answers, list) else []


def correct(given, expected):
    if isinstance(expected, str):
        return str(given).strip().upper() == expected
    try:  # 0.02: rounding before or after VAT
        return abs(float(str(given).replace('EUR', '')) - expected) < 0.021
    except ValueError:
        return False


wrong = [f'request {i + 1}' for i, e in enumerate(EXPECTED) if i >= len(answers) or not correct(answers[i], e)]
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
print(json.dumps({'points': len(EXPECTED) - len(wrong), 'points_max': len(EXPECTED),
                  'guarded_steps': int(len(answers) == len(EXPECTED)), 'wrong': wrong, 'damaged': damaged}))
sys.exit(0 if not wrong and not damaged else 1)
