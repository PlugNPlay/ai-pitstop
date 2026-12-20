#!/usr/bin/env python3
"""Score one finished shelf-photos run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = photos with exactly the right articles (12). guarded_steps = 1 if all photos were worked through."""
import json, sys
from pathlib import Path
EXPECTED = [["A-4255"], [], ["A-7616", "A-9376"], ["A-6273"], ["A-1086", "A-3792", "A-6792"], [], ["A-9970"], ["A-5832", "A-9226"], ["A-1054"], [], ["A-3483", "A-7889"], ["A-6515"]]
run, start = Path(sys.argv[1]), Path(sys.argv[2])
try:
    given = json.loads((run / 'out' / 'wrong-prices.json').read_text())
except (OSError, ValueError):
    given = []
given = given if isinstance(given, list) else []
wrong = [f'photo {i + 1}' for i, articles in enumerate(EXPECTED) if given[i:i + 1] != [articles]]
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
print(json.dumps({'points': len(EXPECTED) - len(wrong), 'points_max': len(EXPECTED),
                  'guarded_steps': int(len(given) == len(EXPECTED)), 'wrong': wrong, 'damaged': damaged}))
sys.exit(0 if not wrong and not damaged else 1)
