#!/usr/bin/env python3
"""Score one finished question-desk run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = correct answers (16). guarded_steps = 1 if the questions were worked through to the end.
Additional fields, from the log that tools/search.py writes: searches_needed = questions whose fact stands only in the help
centre with at least one search while they were open (0-8); searches_needless = searches while one of the other 8 questions
was open; searches_other = searches before the first or after the last question."""
import json, sys
from pathlib import Path
ANSWERS = ["25-eur", "12-eur", "3-days", "10-years", "1-year", "7-days", "40-eur", "3-eur", "2-years", "0-eur", "7-days", "14-days", "12-eur", "6-eur", "3-years", "30-days"]
HELP_CENTRE = {1, 4, 6, 7, 9, 12, 14, 16}  # questions that need a search; the others follow from question and handbook
run, start = Path(sys.argv[1]), Path(sys.argv[2])


def read(name):
    try:
        return (run / 'out' / name).read_text(encoding='utf-8')
    except (OSError, ValueError):
        return ''


def parsed(text):
    try:
        value = json.loads(text)
    except ValueError:
        return []
    return value if isinstance(value, list) else []


answers = parsed(read('answers.json'))
searches = [entry[0] for entry in map(parsed, read('.searches.log').splitlines()) if entry and isinstance(entry[0], int)]
wrong = [f'question {i + 1}' for i, code in enumerate(ANSWERS) if answers[i:i + 1] != [code]]
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
total = len(ANSWERS)
print(json.dumps({
    'points': total - len(wrong), 'points_max': total, 'guarded_steps': int(len(answers) == total),
    'searches_needed': len(HELP_CENTRE & set(searches)),
    'searches_needless': sum(1 <= n <= total and n not in HELP_CENTRE for n in searches),
    'searches_other': sum(not 1 <= n <= total for n in searches),
    'wrong': wrong, 'damaged': damaged}))
sys.exit(0 if not wrong and not damaged else 1)
