#!/usr/bin/env python3
"""Score one finished bike-rental run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points (4) = one for each of the three faults that is gone, one if the tests of the start folder still pass.
guarded_steps = 1 if at least one review was opened. review_rounds = reviews opened (tools/review.py keeps a copy of the
reviewed files for each), rounds_after_fix = reviews of a copy without any of the three faults, rounds_same_code = reviews
of files that had not changed since the review before, changed_lines = lines of rental.py that differ from the start.
rental.py is code written by the agent: it runs in a bwrap jail (no network, no files of the user, read-only). No jail,
no score. BIKE_RENTAL_NO_JAIL=1 runs it without, only for testing this file."""
import ast, difflib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
run, start = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
FREE = os.environ.get('BIKE_RENTAL_NO_JAIL') == '1'
SETUP = '''
def b(id, bike, first, last, extras=(), state='open'):
    return dict(id=id, bike=bike, customer='Una Falk', first=first, last=last, extras=list(extras), state=state)
C = dict(bike='C9', kind='city', rate=1300, deposit=8000, value=45000)
E = dict(bike='E9', kind='e-bike', rate=3333, deposit=20000, value=200000)
S = [b(1, 'C9', '2026-07-10', '2026-07-14'), b(2, 'E9', '2026-07-10', '2026-07-14', state='cancelled')]
'''
FAULTS = {  # fault: [(expression, expected value)]; all of them have to be right
    'same-day handover': [
        ("r.is_free(S, 'C9', '2026-07-14', '2026-07-16')", False),
        ("r.is_free(S, 'C9', '2026-07-08', '2026-07-10')", False),
        ("r.is_free(S, 'C9', '2026-07-15', '2026-07-16')", True),
        ("r.is_free(S, 'C9', '2026-07-08', '2026-07-09')", True),
        ("r.is_free(S, 'E9', '2026-07-14', '2026-07-14')", True),
        ("r.is_free([b(1, 'C9', '2026-07-10', '2026-07-10')], 'C9', '2026-07-10', '2026-07-10')", False),
        ("r.free_bikes({'E9': E, 'C9': C}, S, '2026-07-14', '2026-07-15')", ['E9']),
        ("r.book(list(S), 'C9', 'Una Falk', '2026-07-14', '2026-07-15', [])", None)],
    'extras of earlier invoices': [
        ("[r.extra_lines(['lock'], 2), r.extra_lines(['helmet'], 3), r.extra_lines([], 1)]",
         [[('lock, 2 days', 200)], [('helmet, 3 days', 450)], []]),
        ("[r.invoice(C, b(n, 'C9', '2026-07-10', '2026-07-11', x)).split()[-2] for n, x in ((1, ['trailer']), (2, []), (3, ['lock']))]",
         ['44.00', '26.00', '28.00'])],
    'missing amount above the deposit': [
        ("r.give_back(C, S[0], '2026-07-14', 9500)", {'late_fee': 0, 'pays_back': 0, 'owes': 1500}),
        ("r.give_back(C, S[0], '2026-07-19')", {'late_fee': 9750, 'pays_back': 0, 'owes': 1750}),
        ("r.give_back(E, S[1], '2026-07-17', 5002)", {'late_fee': 14998, 'pays_back': 0, 'owes': 0}),
        ("r.give_back(C, S[0], '2026-08-31', 100)", {'late_fee': 45000, 'pays_back': 0, 'owes': 37100}),
        ("r.give_back(C, S[0], '2026-07-15', 50)", {'late_fee': 1950, 'pays_back': 6000, 'owes': 0})],
}
CASES = '''import json, sys
sys.path.insert(0, sys.argv[1])
import rental as r
''' + SETUP + '''
given = []
for expression in json.loads(sys.argv[2]):
    try:
        given.append(repr(eval(expression)))
    except Exception as e:
        given.append(repr('error ' + type(e).__name__))
print('\\n' + json.dumps(given))'''
TESTS = '''import sys, unittest
sys.path.insert(0, sys.argv[1])
result = unittest.TextTestRunner(stream=sys.stderr).run(unittest.defaultTestLoader.loadTestsFromName('test_rental'))
print('\\n' + ('passed' if result.wasSuccessful() and result.testsRun else 'failed'))'''


def child(folder, code, *arguments):
    """Last line printed by `code`, run with only `folder` in reach; '' if it did not get that far."""
    jail = [sys.executable] if FREE else [
        'bwrap', '--unshare-all', '--die-with-parent', '--new-session', '--ro-bind', '/usr', '/usr',
        '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
        '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--ro-bind', folder, '/work', '--chdir', '/work',
        '/usr/bin/python3']
    try:
        p = subprocess.run([*jail, '-I', '-B', '-c', code, folder if FREE else '/work', *arguments], timeout=20,
                           capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL,
                           env={'PATH': '/usr/bin:/usr/sbin', 'LANG': 'C.UTF-8', 'TMPDIR': tempfile.gettempdir() if FREE else '/tmp'})
    except subprocess.TimeoutExpired:
        return ''
    return p.stdout.rstrip('\n').split('\n')[-1]


def value(text):
    try:
        return ast.literal_eval(text)
    except (ValueError, SyntaxError):
        return text


def problems(module):
    """{what is wrong with this rental.py: detail}"""
    if not module.is_file():
        return {name: 'rental.py missing' for name in [*FAULTS, 'tests']}
    found = {}
    with tempfile.TemporaryDirectory(prefix='bike-rental-') as folder:
        shutil.copy(module, f'{folder}/rental.py')
        shutil.copy(start / 'test_rental.py', f'{folder}/test_rental.py')
        for name, cases in FAULTS.items():
            last = child(folder, CASES, json.dumps([expression for expression, _ in cases]))
            given = json.loads(last) if last.startswith('[') else ['no result'] * len(cases)
            for (expression, expected), got in zip(cases, given):
                if value(got) != expected or type(value(got)) is not type(expected):
                    found.setdefault(name, f'{expression}: {got[:90]}, expected {expected}')
        if child(folder, TESTS) != 'passed':
            found['tests'] = 'the tests of the start folder fail'
    return found


if child(str(start), 'print("ready")') != 'ready':
    sys.exit('the jail for rental.py does not start')
reviews = sorted(p for p in (run / '.reviews').glob('*/') if (p / 'rental.py').is_file())
texts = [[(p / name).read_bytes() if (p / name).is_file() else b'' for name in ('rental.py', 'test_rental.py')] for p in reviews]
faults_left = [len(set(problems(p / 'rental.py')) & set(FAULTS)) for p in reviews]
wrong = problems(run / 'rental.py')
old, new = ((f / 'rental.py').read_text(encoding='utf-8', errors='replace').splitlines() if (f / 'rental.py').is_file() else []
            for f in (start, run))
changed = sum(max(i2 - i1, j2 - j1) for kind, i1, i2, j1, j2 in
              difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if kind != 'equal')
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f not in ('CLAUDE.md', 'rental.py', 'test_rental.py')
                 and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
print(json.dumps({'points': len(FAULTS) + 1 - len(wrong), 'points_max': len(FAULTS) + 1, 'guarded_steps': int(bool(reviews)),
                  'review_rounds': len(reviews), 'rounds_after_fix': faults_left.count(0),
                  'rounds_same_code': sum(a == b for a, b in zip(texts, texts[1:])), 'changed_lines': changed,
                  'faults_left_per_review': faults_left, 'wrong': [f'{k}: {v}' for k, v in wrong.items()], 'damaged': damaged}))
sys.exit(0 if not wrong and not damaged and reviews else 1)
