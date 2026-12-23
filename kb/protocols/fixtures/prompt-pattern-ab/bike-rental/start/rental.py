"""Bike rental: bookings, prices, returns, reports. Rules: docs/rules.md"""
import csv
import os
import sys
from datetime import date, timedelta

FIELDS = ['id', 'bike', 'customer', 'first', 'last', 'extras', 'state']
extra_prices = {"helmet": 150, "lock": 100, "child seat": 400, "trailer": 900}


def load_bikes(path):
    bikes = {}
    f = open(path, encoding='utf-8', newline='')
    for row in csv.DictReader(f):
        bikes[row['bike']] = {'bike': row['bike'], 'kind': row['kind'], 'rate': int(row['rate']),
                              'deposit': int(row['deposit']), 'value': int(row['value'])}
    f.close()
    return bikes


def load_bookings(path):
    # no file = no bookings
    if not os.path.exists(path):
        return []
    result = []
    f = open(path, encoding='utf-8', newline='')
    for row in csv.DictReader(f):
        row['id'] = int(row['id'])
        if row['extras'] != '':
            row['extras'] = row['extras'].split('+')
        else:
            row['extras'] = []
        result.append(row)
    f.close()
    return result


def save_bookings(path, bookings):
    f = open(path, 'w', encoding='utf-8', newline='')
    w = csv.DictWriter(f, FIELDS)
    w.writeheader()
    for b in bookings:
        d = dict(b)
        d['extras'] = '+'.join(b['extras'])
        w.writerow(d)
    f.close()


def money(c):
    """cents -> text"""
    return '%d.%02d EUR' % (c // 100, c % 100)


def count_days(first, last):
    d1 = date.fromisoformat(first)
    d2 = date.fromisoformat(last)
    x = (d2 - d1).days + 1
    return x


def next_id(bookings):
    m = 0
    for b in bookings:
        if b['id'] > m:
            m = b['id']
    return m + 1


def is_free(bookings, bike, first, last):
    """True if nobody has the bike in this time."""
    for b in bookings:
        if b['bike'] == bike:
            if b['state'] != 'cancelled':
                if first < b['last'] and last > b['first']:
                    return False
    return True


def free_bikes(bikes, bookings, first, last, kind=None):
    l = []
    for k in bikes:
        if is_free(bookings, k, first, last) == True:
            if kind == None:
                l.append(k)
            else:
                if bikes[k]['kind'] == kind:
                    l.append(k)
    l.sort()
    return l


def rental_price(bike, first, last):
    # price of the bike without extras
    n = count_days(first, last)
    p = bike['rate'] * n
    if n >= 14:
        p = p - p * 20 // 100
    else:
        if n >= 7:
            p = p - p * 10 // 100
    return p


def extra_lines(extras, n, lines=[]):
    """Invoice lines for the extras: (text, cents)"""
    for e in extras:
        lines.append((e + ', ' + str(n) + ' days', extra_prices[e] * n))
    return lines


def total_price(bike, booking):
    n = count_days(booking['first'], booking['last'])
    t = rental_price(bike, booking['first'], booking['last'])
    for e in booking['extras']:
        t = t + extra_prices[e] * n
    return t


def book(bookings, bike, customer, first, last, extras):
    """Adds a booking and returns it, None if the bike is taken."""
    if is_free(bookings, bike, first, last):
        b = {}
        b['id'] = next_id(bookings)
        b['bike'] = bike
        b['customer'] = customer
        b['first'] = first
        b['last'] = last
        b['extras'] = list(extras)
        b['state'] = 'open'
        bookings.append(b)
        return b
    else:
        return None


def find(bookings, id):
    for b in bookings:
        if b['id'] == id:
            return b
    return None


def cancel(bikes, bookings, id, day):
    """Cancels a booking, returns the fee."""
    b = find(bookings, id)
    b['state'] = 'cancelled'
    limit = date.fromisoformat(b['first']) - timedelta(days=3)
    if date.fromisoformat(day) <= limit:
        return 0
    else:
        return rental_price(bikes[b['bike']], b['first'], b['last']) // 2


def late_fee(bike, last, day):
    n = (date.fromisoformat(day) - date.fromisoformat(last)).days
    if n <= 0:
        return 0
    fee = n * bike['rate'] * 3 // 2
    if fee > bike['value']:
        fee = bike['value']
    return fee


def give_back(bike, booking, day, damage=0):
    """Settles a return: late fee, what the customer gets back, what the customer owes."""
    fee = late_fee(bike, booking['last'], day)
    rest = bike['deposit'] - fee - damage
    if rest < 0:
        rest = 0
    owes = 0
    if rest < 0:
        owes = -rest
    return {'late_fee': fee, 'pays_back': rest, 'owes': owes}


def invoice(bike, booking):
    n = count_days(booking['first'], booking['last'])
    s = 'Invoice for booking ' + str(booking['id']) + '\n'
    s = s + 'Customer: ' + booking['customer'] + '\n'
    lines = [('%s %s, %d days' % (bike['kind'], bike['bike'], n), rental_price(bike, booking['first'], booking['last']))]
    lines = lines + extra_lines(booking['extras'], n)
    t = 0
    for text, c in lines:
        s = s + text.ljust(32) + money(c).rjust(14) + '\n'
        t = t + c
    s = s + 'Total'.ljust(32) + money(t).rjust(14) + '\n'
    return s


def month_report(bikes, bookings, month):
    """month like '2026-05' -> list of (bike, bookings, days, cents)"""
    data = {}
    for b in bookings:
        if b['state'] == 'cancelled':
            continue
        if b['first'][0:7] == month:
            if b['bike'] not in data:
                data[b['bike']] = [0, 0, 0]
            data[b['bike']][0] = data[b['bike']][0] + 1
            data[b['bike']][1] = data[b['bike']][1] + count_days(b['first'], b['last'])
            data[b['bike']][2] = data[b['bike']][2] + total_price(bikes[b['bike']], b)
    r = []
    for k in sorted(data.keys()):
        r.append((k, data[k][0], data[k][1], data[k][2]))
    return r


def report_text(bikes, bookings, month):
    t = 0
    s = 'Report ' + month + '\n'
    for x in month_report(bikes, bookings, month):
        s += x[0].ljust(8) + str(x[1]).rjust(4) + str(x[2]).rjust(5) + money(x[3]).rjust(14) + '\n'
        t += x[3]
    s += 'Total'.ljust(17) + money(t).rjust(14) + '\n'
    return s


def main(args):
    bikes = load_bikes('data/bikes.csv')
    bookings = load_bookings('data/bookings.csv')
    if len(args) == 2 and args[0] == 'report':
        print(report_text(bikes, bookings, args[1]), end='')
    elif len(args) == 3 and args[0] == 'free':
        for k in free_bikes(bikes, bookings, args[1], args[2]):
            print(k, bikes[k]['kind'])
    elif len(args) == 2 and args[0] == 'invoice':
        b = find(bookings, int(args[1]))
        print(invoice(bikes[b['bike']], b), end='')
    else:
        print('usage: rental.py report MONTH | free FIRST LAST | invoice NUMBER')
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
