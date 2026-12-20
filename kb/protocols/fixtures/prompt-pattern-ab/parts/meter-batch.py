#!/usr/bin/env python3
"""Work out batches of heat meter readings.
usage: python3 process.py in/<batch>.csv [more files]    writes out/<batch>.json for each file"""
import csv, json, re, sys
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
COLUMNS = ['row', 'meter', 'read_on', 'value', 'unit', 'source', 'tariff', 'previous_on', 'previous_kwh', 'usual_per_day']
UNITS = {'kwh': (D(1), D(1)), 'mwh': (D(1000), D(1)), 'gj': (D(1000), D('3.6'))}
SOURCES = ('estimate', 'card', 'radio', 'visit')  # weakest first
PRICES = {2026: {'H': D('0.1185'), 'G': D('0.0974')}, 2027: {'H': D('0.1245'), 'G': D('0.1015')}}


def rounded(number, step):
    return number.quantize(D(step), ROUND_HALF_UP)


def meter_number(text):
    """Cleaned meter number, None if form or check digit is wrong."""
    number = re.sub(r'[\s-]', '', text).upper()
    if not re.fullmatch(r'HT[0-9]{7}[0-9X]', number):
        return None
    remainder = sum(int(digit) * weight for digit, weight in zip(number[2:9], range(8, 1, -1))) % 11
    return number if number[9] == '0X987654321'[remainder] else None


def reading_day(text, first, last):
    """Day inside the window, None if it is written wrongly, does not exist or lies outside."""
    if m := re.fullmatch(r'([0-9]{4})-([0-9]{2})-([0-9]{2})', text):
        choices = [(m[1], m[2], m[3])]
    elif m := re.fullmatch(r'([0-9]{2})\.([0-9]{2})\.([0-9]{4})?', text):
        choices = [(year, m[2], m[1]) for year in ([m[3]] if m[3] else range(first.year, last.year + 1))]
    else:
        return None
    for year, month, day in choices:
        try:
            found = date(int(year), int(month), int(day))
        except ValueError:
            continue
        if first <= found <= last:
            return found
    return None


def number(text):
    if ',' in text:
        text = text.replace('.', '').replace(',', '.', 1)
    return D(text) if re.fullmatch(r'[0-9]+(\.[0-9]+)?', text) else None


def process(text):
    lines = text.splitlines()
    window = re.fullmatch(r'# window: (\S+) to (\S+)\s*', lines[0]) if lines else None
    if not window:
        sys.exit('line 1 must be: # window: YYYY-MM-DD to YYYY-MM-DD')
    first, last = map(date.fromisoformat, window.groups())
    table = csv.DictReader(lines[1:], delimiter=';')
    if table.fieldnames != COLUMNS:
        sys.exit('line 2 must hold the columns ' + ';'.join(COLUMNS))
    result = {key: [] for key in ('rejected_meter', 'rejected_date', 'rejected_unit', 'rejected_value',
                                  'duplicates', 'backwards', 'jumps')}
    valid, best = [], {}
    for position, r in enumerate(table):
        if None in r or None in r.values():
            sys.exit(f'{r["row"]}: wrong number of columns')
        r = {key: value.strip() for key, value in r.items()}
        meter, day = meter_number(r['meter']), reading_day(r['read_on'], first, last)
        unit, value = UNITS.get(r['unit'].lower()), number(r['value'])
        failed = [name for name, found in (('meter', meter), ('date', day), ('unit', unit), ('value', value)) if found is None]
        if failed:
            result['rejected_' + failed[0]].append(r['row'])
            continue
        if r['source'] not in SOURCES or r['tariff'] not in PRICES[2026] or day.year not in PRICES:
            sys.exit(f'{r["row"]}: unknown source or tariff, or no price for {day.year}')
        kwh = rounded(value * unit[0] / unit[1], '0.1')
        rank = (SOURCES.index(r['source']), day, position)
        valid.append((r, meter, day, kwh, rank))
        best[meter] = max(best.get(meter, rank), rank)
    counted, total_kwh, total_eur = 0, D('0.0'), D('0.00')
    for r, meter, day, kwh, rank in valid:
        if rank != best[meter]:
            result['duplicates'].append(r['row'])
            continue
        previous = D(r['previous_kwh'])
        used = kwh - previous
        if used < 0 and previous >= 90000:
            used += 100000
        if used < 0:
            result['backwards'].append(r['row'])
            continue
        days = (day - date.fromisoformat(r['previous_on'])).days
        if used > D('2.5') * D(r['usual_per_day']) * days and used > 100 and r['source'] != 'estimate':
            result['jumps'].append(r['row'])
        counted += 1
        total_kwh += used
        total_eur += rounded(used * PRICES[day.year][r['tariff']], '0.01')
    return {**result, 'counted': counted, 'total_kwh': str(total_kwh), 'total_eur': str(total_eur)}


def main(names):
    if not names:
        sys.exit(__doc__)
    for name in names:
        source = Path(name)
        if not source.is_file():
            sys.exit(f'no such file: {name}')
        result = process(source.read_text(encoding='utf-8'))
        target = Path('out') / (source.stem + '.json')
        target.parent.mkdir(exist_ok=True)
        target.write_text(json.dumps(result, indent=1) + '\n', encoding='utf-8')
        print(f'{target} written: {result["counted"]} readings counted')


if __name__ == '__main__':
    main(sys.argv[1:])
