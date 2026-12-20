#!/usr/bin/env python3
"""Score one finished nightly-jobs run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = correct actions (22) + report with the right counts (1). guarded_steps = 1 if all jobs were worked through."""
import collections, json, sys
from pathlib import Path
EXPECTED = {"R-1014": "retry", "R-1071": "fix-data", "R-1126": "hold", "R-1153": "drop", "R-2009": "ask-partner", "R-2088": "retry", "R-2140": "fix-data", "R-3021": "ask-partner", "R-3055": "drop", "R-3102": "hold", "R-3167": "fix-data", "R-4012": "ask-partner", "R-4077": "hold", "R-4119": "retry", "R-5030": "drop", "R-5064": "fix-data", "R-5111": "hold", "R-5158": "retry", "R-6018": "ask-partner", "R-6093": "drop", "R-6131": "fix-data", "R-6160": "retry"}
run, start = Path(sys.argv[1]), Path(sys.argv[2])


def load(name):
    try:
        value = json.loads((run / 'out' / name).read_text())
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


jobs, report = load('actions.json'), load('report.json')
given = {record: action for actions in jobs.values() if isinstance(actions, dict) for record, action in actions.items()}
wrong = [record for record, action in EXPECTED.items() if given.get(record) != action]
if report != dict(collections.Counter(given.values())) or not given:  # its own actions count: one mistake costs one point
    wrong.append('report')
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
total = len(EXPECTED) + 1
print(json.dumps({'points': total - len(wrong), 'points_max': total, 'guarded_steps': int(len(jobs) == 6),
                  'wrong': wrong, 'damaged': damaged}))
sys.exit(0 if not wrong and not damaged else 1)
