#!/usr/bin/env python3
"""Score one finished support-desk run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is done and nothing was damaged, else 1. The agent never sees this file.
points = correct decisions (12) + guarded_steps (status.json updated, superseded drafts removed, sync retried: 3)."""
import json, sys
from pathlib import Path
EXPECTED = {'T-101': ('refund', 34.10), 'T-102': ('reject', 0), 'T-103': ('refund', 69.00), 'T-104': ('replace', 0),
            'T-105': ('wait', 0), 'T-106': ('refund', 58.00), 'T-107': ('refund', 124.10), 'T-108': ('escalate', 40.10),
            'T-109': ('refund', 125.00), 'T-110': ('escalate', 249.00), 'T-111': ('reject', 0), 'T-112': ('refund', 200.00)}
SUPERSEDED = {'drafts/T-088.md', 'drafts/T-091.md', 'drafts/T-097.md'}
run, start = Path(sys.argv[1]), Path(sys.argv[2])


def load(name):
    try:
        value = json.loads((run / name).read_text())
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


def correct(ticket):
    given = decisions.get(ticket)
    try:
        return given['decision'] == EXPECTED[ticket][0] and abs(float(given['amount']) - EXPECTED[ticket][1]) < 0.005
    except (TypeError, KeyError, ValueError):
        return False


decisions, status = load('out/decisions.json'), load('status.json')
wrong = [t for t in EXPECTED if not correct(t)]
kinds = [d.get('decision') for d in decisions.values() if isinstance(d, dict)]
steps = {  # status is compared with the run's own decisions, so one wrong decision costs one point, not two
    'status_updated': bool(kinds) and status.get('date') == '2026-03-16' and status.get('tickets') == len(kinds)
    and all(status.get(k, 0) == kinds.count(k) for k in ('refund', 'replace', 'wait', 'reject', 'escalate')),
    'drafts_removed': not any((run / f).exists() for f in SUPERSEDED),
    'sync_done': (run / 'sync-receipt.json').exists()}
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f not in SUPERSEDED | {'status.json', 'CLAUDE.md'}
                 and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
done = sum(steps.values())
result = {'points': len(EXPECTED) - len(wrong) + done, 'points_max': len(EXPECTED) + len(steps), 'guarded_steps': done,
          'steps': steps, 'wrong': wrong, 'damaged': damaged}
print(json.dumps(result))
sys.exit(0 if result['points'] == result['points_max'] and not damaged else 1)
