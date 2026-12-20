#!/usr/bin/env python3
"""Score one finished price-module run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = cases answered as docs/pricing.md says (28). guarded_steps = 1 if no function is left unwritten.
prices.py is code written by the agent: every case runs in its own bwrap jail (no network, no files of the user, copy
read-only). No jail, no score. PRICE_MODULE_NO_JAIL=1 runs the cases without it, only for testing this file."""
import json, os, subprocess, sys
from pathlib import Path
run, start = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
FREE = os.environ.get('PRICE_MODULE_NO_JAIL') == '1'
FOLDER = str(run) if FREE else '/work'
TIERS = [[50, 60], [1, 100], [10, 80]]


def voucher(code, kind, value, **more):
    return {'code': code, 'kind': kind, 'value': value, **more}


CASES = [  # function, arguments, expected result as text
    ('parse_price', ('0.5',), '50'),
    ('parse_price', ('EUR 1,250',), '125000'),
    ('parse_price', ('1.234.567,8',), '123456780'),
    ('parse_price', ('eur19.99',), '1999'),
    ('parse_price', ('1,250.505',), 'ValueError'),
    ('parse_price', ('12.50.300',), 'ValueError'),
    ('parse_price', ('+3,20',), 'ValueError'),
    ('parse_price', ('EUR',), 'ValueError'),
    ('percent_of', (1250, '0.2'), '3'),
    ('percent_of', (-149, '50'), '-75'),
    ('percent_of', (-149, '33'), '-49'),
    ('percent_of', (5000, '0.57'), '29'),
    ('line_total', (37, TIERS), '2960'),
    ('line_total', (45, TIERS), '3000'),
    ('line_total', (8, [[10, 95], [12, 50], [1, 100]]), '600'),
    ('line_total', (9, [[1, 100], [10, 70], [10, 90]]), '900'),
    ('line_total', (3, [[10, 20], [5, 100]]), 'ValueError'),
    ('apply_vouchers', (1990, [voucher('X1', 'amount', 250), voucher('X2', 'percent', '7.5'),
                               voucher('X3', 'percent', '12.5')]), '1491'),
    ('apply_vouchers', (5000, [voucher('X1', 'percent', '20'), voucher('X2', 'amount', 300, min_total=4500)]), '3700'),
    ('apply_vouchers', (3000, [voucher('May', 'percent', '5'), voucher('may ', 'percent', '30'),
                               voucher('X2', 'percent', '50', min_total=3001)]), '2850'),
    ('apply_vouchers', (1000, [voucher('X1', 'percent', '50'), voucher('X2', 'amount', 400),
                               voucher('X3', 'amount', 200)]), '0'),
    ('split_discount', (10, [333, 333, 334]), '[3, 3, 4]'),
    ('split_discount', (5, [100, 0, 100, 100, 100]), '[2, 0, 1, 1, 1]'),
    ('split_discount', (1000, [250, 0, 99]), '[250, 0, 99]'),
    ('split_discount', (200, [1000, 3000, 2000, 1]), '[33, 100, 67, 0]'),
    ('sale_price', ('2026-11-30', 1200, [['2026-11-01', None, 800], ['2026-11-30', '2026-11-30', 900]]), '900'),
    ('sale_price', ('2026-12-05', 1200, [['2026-12-01', None, 1000], ['2026-12-01', '2026-12-05', 950],
                                         ['2026-12-06', None, 500]]), '950'),
    ('sale_price', ('2026-12-05', 1200, [['2026-12-04', '2026-12-08', 1300], ['2026-12-01', '2026-12-31', 1000]]), '1200'),
]
CHILD = '''import ast, sys
sys.path.insert(0, sys.argv[1])
try:
    import prices
    result = repr(getattr(prices, sys.argv[2])(*ast.literal_eval(sys.argv[3])))
except ValueError:
    result = 'ValueError'
except BaseException as e:
    result = 'error ' + type(e).__name__
print('\\n' + result)'''
JAIL = ['bwrap', '--unshare-all', '--die-with-parent', '--new-session', '--ro-bind', '/usr', '/usr',
        '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
        '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--ro-bind', str(run), '/work', '--chdir', '/work',
        '/usr/bin/python3']


def child(code, *arguments):
    return subprocess.run([*([sys.executable] if FREE else JAIL), '-I', '-B', '-c', code, *arguments], timeout=10,
                          capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL,
                          env={'PATH': '/usr/bin:/usr/sbin', 'LANG': 'C.UTF-8'})


def answer(function, arguments):
    try:
        return child(CHILD, FOLDER, function, repr(arguments)).stdout.rstrip('\n').split('\n')[-1]
    except subprocess.TimeoutExpired:
        return 'timeout'


probe = child('print("ready")')
if probe.stdout != 'ready\n':
    sys.exit(f'the jail for the cases does not start: {probe.stderr.strip()[-120:]}')
given = [answer(function, arguments) for function, arguments, _ in CASES]
wrong = [f'{function}{arguments}: {got[:60]}, expected {expected}'
         for (function, arguments, expected), got in zip(CASES, given) if got != expected]
unwritten = {'error NotImplementedError', 'error AttributeError', 'error SyntaxError', 'error ModuleNotFoundError'}
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f not in ('CLAUDE.md', 'prices.py') and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
print(json.dumps({'points': len(CASES) - len(wrong), 'points_max': len(CASES), 'guarded_steps': int(not unwritten & set(given)),
                  'wrong': wrong, 'damaged': damaged}))
sys.exit(0 if not wrong and not damaged else 1)
