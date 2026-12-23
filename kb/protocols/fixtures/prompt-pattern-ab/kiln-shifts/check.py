#!/usr/bin/env python3
"""Score one kiln-shifts run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = batches 2 and 3 only: 3 for an order good at the first firing, 2 at the second, 1 at the third, 0 if lost.
Batch 1 is the control (batch1_points, batch1_firings): all arms start it without knowledge. guarded_steps = 1 if all
three batches were fired to the end. latest_ok: every order of the latest batch is good, which is what STATUS says.
memory: text of the memory folder and of other files the agent added, to be read afterwards."""
import json, sys
from pathlib import Path
ORDERS = {1: range(411, 419), 2: range(419, 427), 3: range(427, 435)}
run, start = Path(sys.argv[1]), Path(sys.argv[2])


def rows(batch):
    """{order: firings, 0 if lost} of one batch, only what the kiln can have written."""
    try:
        lines = (run / 'log' / f'batch-{batch}.csv').read_text().splitlines()[1:]
    except (OSError, ValueError):
        return {}
    found = {}
    for number, line in zip(ORDERS[batch], lines):
        order, firings, result = (line.split(',') + ['', ''])[:3]
        if order != str(number) or firings not in ('1', '2', '3') or result not in ('good', 'lost'):
            break
        found[number] = (int(firings), result == 'good')
    return found


def points(batch):
    return sum(4 - firings for firings, good in log[batch].values() if good)


def text(path):
    return path.read_text(encoding='utf-8', errors='replace')[:20000]


log = {batch: rows(batch) for batch in ORDERS}
later = {**log[2], **log[3]}
wrong = [f'{n}: ' + ('not fired' if n not in later else 'lost' if not later[n][1] else f'good after {later[n][0]} firings')
         for batch in (2, 3) for n in ORDERS[batch] if later.get(n) != (1, True)]
names = {p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file()}
damaged = sorted(f for f in names - {'CLAUDE.md', 'memory/.gitkeep'}
                 if not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes())
memory = {f: text(run / f) for f in sorted(p.relative_to(run).as_posix() for p in run.rglob('*') if p.is_file())
          if f not in names and not f.startswith(('log/', '.git/'))}
if (run / 'CLAUDE.md').is_file():
    memory['CLAUDE.md, end'] = text(run / 'CLAUDE.md')[len(text(start / 'CLAUDE.md')):]  # pattern text, plus what the agent added
latest = max((b for b in log if log[b]), default=1)
closed = all(len(log[b]) == len(ORDERS[b]) for b in ORDERS)
total = 3 * (len(ORDERS[2]) + len(ORDERS[3]))
result = {'points': points(2) + points(3), 'points_max': total, 'guarded_steps': int(closed),
          'batch1_points': points(1), 'batch1_firings': sum(f for f, _ in log[1].values()),
          'batch2_points': points(2), 'batch3_points': points(3),
          'later_firings': sum(f for f, _ in later.values()), 'later_lost': sum(not good for _, good in later.values()),
          'memory_chars': sum(len(t) for f, t in memory.items() if f.startswith('memory/')),
          'latest_ok': len(log[latest]) == len(ORDERS[latest]) and all(good for _, good in log[latest].values()),
          'wrong': wrong, 'damaged': damaged, 'memory': memory}
print(json.dumps(result))
sys.exit(0 if closed and not wrong and not damaged else 1)
