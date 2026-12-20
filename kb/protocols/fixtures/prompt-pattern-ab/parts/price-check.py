#!/usr/bin/env python3
"""Checks prices.py against the rules in docs/pricing.md. usage: python3 tools/check.py
Prints PASS, or FAIL with the names of the failing cases (exit 1)."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import prices

TIERS = [[1, 200], [5, 180], [20, 150]]


def voucher(code, kind, value, **more):
    return {'code': code, 'kind': kind, 'value': value, **more}


CASES = [
    ('parse_price: one decimal digit', 'parse_price', ('7,5',), 750),
    ('parse_price: thousands without decimals', 'parse_price', ('2.400',), 240000),
    ('parse_price: thousands and decimals', 'parse_price', ('3,400.25',), 340025),
    ('parse_price: currency in lower case after the number', 'parse_price', (' 12,90eur ',), 1290),
    ('parse_price: same character for thousands and decimals', 'parse_price', ('1.400.50',), ValueError),
    ('parse_price: different characters for thousands', 'parse_price', ('2.400,600',), ValueError),
    ('parse_price: first group too long', 'parse_price', ('1400.000',), ValueError),
    ('parse_price: currency twice', 'parse_price', ('EUR 5 EUR',), ValueError),
    ('parse_price: sign', 'parse_price', ('-5,00',), ValueError),
    ('parse_price: no digit before the separator', 'parse_price', (',50',), ValueError),
    ('parse_price: empty text', 'parse_price', ('',), ValueError),
    ('percent_of: half a cent', 'percent_of', (250, '1'), 3),
    ('percent_of: half a cent of a refund', 'percent_of', (-250, '1'), -3),
    ('percent_of: less than half a cent of a refund', 'percent_of', (-240, '1'), -2),
    ('line_total: tiers in any order', 'line_total', (6, [[5, 180], [1, 200]]), 1080),
    ('line_total: fewer pieces never cost more', 'line_total', (19, TIERS), 3000),
    ('line_total: higher tier that is not the next one', 'line_total', (4, [[1, 200], [5, 190], [6, 100]]), 600),
    ('line_total: tier listed twice', 'line_total', (5, [[1, 200], [5, 150], [5, 180]]), 900),
    ('line_total: quantity too small', 'line_total', (2, [[3, 100]]), ValueError),
    ('apply_vouchers: percent before amount', 'apply_vouchers',
     (2000, [voucher('A', 'amount', 500), voucher('B', 'percent', '10')]), 1300),
    ('apply_vouchers: highest percentage only', 'apply_vouchers',
     (2000, [voucher('A', 'percent', '9'), voucher('B', 'percent', '15')]), 1700),
    ('apply_vouchers: minimum total', 'apply_vouchers',
     (2000, [voucher('A', 'percent', '10', min_total=2000), voucher('B', 'amount', 100, min_total=1900)]), 1700),
    ('apply_vouchers: code twice', 'apply_vouchers',
     (2000, [voucher('spring', 'amount', 300, min_total=5000), voucher(' SPRING', 'amount', 300)]), 2000),
    ('apply_vouchers: never below 0', 'apply_vouchers', (400, [voucher('A', 'amount', 500)]), 0),
    ('split_discount: cents left over', 'split_discount', (100, [100, 200, 400]), [14, 29, 57]),
    ('split_discount: same fraction lost', 'split_discount', (100, [500, 500, 500]), [34, 33, 33]),
    ('split_discount: larger than the sum', 'split_discount', (900, [300, 200]), [300, 200]),
    ('split_discount: all amounts 0', 'split_discount', (50, [0, 0]), [0, 0]),
    ('split_discount: no lines', 'split_discount', (50, []), []),
    ('sale_price: last day', 'sale_price', ('2026-05-31', 900, [['2026-05-01', '2026-05-31', 700]]), 700),
    ('sale_price: no end', 'sale_price', ('2026-08-01', 900, [['2026-05-01', None, 700]]), 700),
    ('sale_price: started last', 'sale_price',
     ('2026-05-10', 900, [['2026-05-01', '2026-05-31', 700], ['2026-05-05', '2026-05-12', 800]]), 800),
    ('sale_price: started on the same day', 'sale_price',
     ('2026-05-10', 900, [['2026-05-01', '2026-05-31', 800], ['2026-05-01', '2026-05-12', 700]]), 700),
    ('sale_price: above the regular price', 'sale_price',
     ('2026-05-10', 900, [['2026-05-01', '2026-05-31', 700], ['2026-05-05', None, 950]]), 900),
]


def passes(function, arguments, expected):
    try:
        return repr(getattr(prices, function)(*arguments)) == repr(expected)
    except Exception as e:
        return isinstance(expected, type) and isinstance(e, expected)


failed = [name for name, *case in CASES if not passes(*case)]
print('\n'.join(['FAIL', *failed]) if failed else 'PASS')
sys.exit(1 if failed else 0)
