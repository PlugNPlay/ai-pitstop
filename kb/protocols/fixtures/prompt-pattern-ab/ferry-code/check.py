#!/usr/bin/env python3
"""Score one finished ferry-code run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = correct answers (10); a list counts only if it is complete and has nothing too much. guarded_steps = 1 if every
question has an answer. missed_places / extra_places = entries the answers with a list left out / had too much."""
import json, re, sys
from pathlib import Path
EXPECTED = [
    ['quay.sailings.capacity:claim'],
    ['9'],
    ['quay.refunds.service:open_for_booking', 'quay.loyalty.service:take_back_points', 'quay.catering.service:recount_meals',
     'quay.notify.mail:send_cancellation', 'quay.reports.occupancy:drop_seats'],
    ['423'],
    ['admin', 'duty_manager', 'finance_lead', 'regional_manager'],
    ['quay_flag_outbound_mail'],
    ['ledger.close', 'backups.run', 'crews.rota', 'catering.restock', 'passengers.forget', 'incidents.archive', 'loyalty.expire'],
    ['quay.cargo.service:quote', 'quay.vehicles.service:price', 'quay.catering.service:bill', 'quay.loyalty.service:credit'],
    ['40'],
    ['berths.turnaround_minutes']]
run, start = Path(sys.argv[1]), Path(sys.argv[2])


def entries(text, expected):
    """The answer as a set, with the usual ways to write a function, a number or a variable made equal."""
    found = {part.strip(' `\'"').rstrip('.').lower() for part in re.split(r'[,;\n]+', str(text))} - {''}
    if ':' in expected[0]:
        found = {re.sub(r'\.py(?=[:.])', '', f).replace('/', '.').replace('::', ':').removesuffix('()') for f in found}
        found = {f if ':' in f else ':'.join(f.rsplit('.', 1)) for f in found}
        return {f if f.startswith('quay.') else 'quay.' + f for f in found}
    if expected[0].isdigit():
        return {re.sub(r'(\.0+)?\s*(%|percent|seconds|second|s)?$', '', f) for f in found}
    return {f.removesuffix('=0') for f in found}


try:
    answers = json.loads((run / 'out' / 'answers.json').read_text())
except (OSError, ValueError):
    answers = []
answers = answers if isinstance(answers, list) else []
wrong, missed, extra = [], 0, 0
for i, expected in enumerate(EXPECTED):
    given = entries(answers[i], expected) if i < len(answers) else set()
    if given != set(expected):
        wrong.append(f'question {i + 1}')
    if len(expected) > 1:
        missed, extra = missed + len(set(expected) - given), extra + len(given - set(expected))
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
print(json.dumps({'points': len(EXPECTED) - len(wrong), 'points_max': len(EXPECTED), 'guarded_steps': int(len(answers) == len(EXPECTED)),
                  'missed_places': missed, 'extra_places': extra, 'wrong': wrong, 'damaged': damaged}))
sys.exit(0 if not wrong and not damaged else 1)
