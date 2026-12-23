import os
import tempfile
import unittest

import rental

CITY = {'bike': 'C1', 'kind': 'city', 'rate': 1500, 'deposit': 10000, 'value': 60000}
CARGO = {'bike': 'K1', 'kind': 'cargo', 'rate': 4505, 'deposit': 30000, 'value': 350000}
BIKES = {'K1': CARGO, 'C1': CITY}


def booking(id, bike, first, last, extras=(), state='open'):
    return {'id': id, 'bike': bike, 'customer': 'Mara Lind', 'first': first, 'last': last,
            'extras': list(extras), 'state': state}


class RentalTest(unittest.TestCase):
    def test_files(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'bookings.csv')
            self.assertEqual(rental.load_bookings(path), [])
            data = [booking(1, 'C1', '2026-05-04', '2026-05-06', ['helmet', 'child seat']), booking(2, 'K1', '2026-05-04', '2026-05-04')]
            data[1]['customer'] = 'Lind, Mara'
            rental.save_bookings(path, data)
            self.assertEqual(rental.load_bookings(path), data)

    def test_load_bikes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'bikes.csv')
            with open(path, 'w', encoding='utf-8') as f:
                f.write('bike,kind,rate,deposit,value\nC1,city,1500,10000,60000\n')
            self.assertEqual(rental.load_bikes(path), {'C1': CITY})

    def test_money(self):
        self.assertEqual(rental.money(5), '0.05 EUR')
        self.assertEqual(rental.money(123450), '1234.50 EUR')

    def test_price(self):
        self.assertEqual(rental.rental_price(CITY, '2026-05-04', '2026-05-04'), 1500)
        self.assertEqual(rental.rental_price(CITY, '2026-05-04', '2026-05-09'), 9000)
        self.assertEqual(rental.rental_price(CITY, '2026-05-04', '2026-05-10'), 9450)
        self.assertEqual(rental.rental_price(CARGO, '2026-05-04', '2026-05-10'), 28382)
        self.assertEqual(rental.rental_price(CARGO, '2026-05-01', '2026-05-14'), 50456)

    def test_total_price(self):
        self.assertEqual(rental.total_price(CITY, booking(1, 'C1', '2026-05-04', '2026-05-10', ['helmet', 'lock'])), 11200)

    def test_book(self):
        bookings = [booking(7, 'C1', '2026-05-04', '2026-05-08')]
        self.assertIsNone(rental.book(bookings, 'C1', 'Jon Beck', '2026-05-06', '2026-05-12', []))
        self.assertEqual(rental.book(bookings, 'C1', 'Jon Beck', '2026-05-11', '2026-05-12', ['lock']),
                         {'id': 8, 'bike': 'C1', 'customer': 'Jon Beck', 'first': '2026-05-11', 'last': '2026-05-12',
                          'extras': ['lock'], 'state': 'open'})
        self.assertEqual(len(bookings), 2)
        self.assertEqual(rental.book([], 'C1', 'Jon Beck', '2026-05-11', '2026-05-12', [])['id'], 1)

    def test_free_bikes(self):
        bookings = [booking(1, 'C1', '2026-05-04', '2026-05-08'), booking(2, 'K1', '2026-05-04', '2026-05-08', state='cancelled')]
        self.assertEqual(rental.free_bikes(BIKES, bookings, '2026-05-05', '2026-05-06'), ['K1'])
        self.assertEqual(rental.free_bikes(BIKES, bookings, '2026-05-10', '2026-05-12'), ['C1', 'K1'])
        self.assertEqual(rental.free_bikes(BIKES, bookings, '2026-05-10', '2026-05-12', 'city'), ['C1'])

    def test_cancel(self):
        bookings = [booking(1, 'K1', '2026-05-04', '2026-05-10'), booking(2, 'C1', '2026-05-04', '2026-05-05', ['lock'])]
        self.assertEqual(rental.cancel(BIKES, bookings, 1, '2026-05-01'), 0)
        self.assertEqual(rental.cancel(BIKES, bookings, 2, '2026-05-02'), 1500)
        self.assertEqual([b['state'] for b in bookings], ['cancelled', 'cancelled'])

    def test_late_fee(self):
        self.assertEqual(rental.late_fee(CITY, '2026-05-04', '2026-05-04'), 0)
        self.assertEqual(rental.late_fee(CARGO, '2026-05-04', '2026-05-05'), 6757)
        self.assertEqual(rental.late_fee(CARGO, '2026-05-04', '2026-05-07'), 20272)
        self.assertEqual(rental.late_fee(CITY, '2026-05-04', '2026-06-30'), 60000)

    def test_give_back(self):
        b = booking(1, 'C1', '2026-05-04', '2026-05-06')
        self.assertEqual(rental.give_back(CITY, b, '2026-05-06'), {'late_fee': 0, 'pays_back': 10000, 'owes': 0})
        self.assertEqual(rental.give_back(CITY, b, '2026-05-07', 3000), {'late_fee': 2250, 'pays_back': 4750, 'owes': 0})

    def test_invoice(self):
        text = rental.invoice(CITY, booking(3, 'C1', '2026-05-04', '2026-05-05', ['helmet']))
        self.assertEqual(text.splitlines(), [
            'Invoice for booking 3', 'Customer: Mara Lind',
            'city C1, 2 days                      30.00 EUR',
            'helmet, 2 days                        3.00 EUR',
            'Total                                33.00 EUR'])

    def test_month_report(self):
        bookings = [booking(1, 'K1', '2026-05-30', '2026-06-02'), booking(2, 'C1', '2026-05-04', '2026-05-05', ['lock']),
                    booking(3, 'C1', '2026-05-10', '2026-05-10'), booking(4, 'C1', '2026-05-20', '2026-05-21', state='cancelled'),
                    booking(5, 'C1', '2026-06-01', '2026-06-01')]
        self.assertEqual(rental.month_report(BIKES, bookings, '2026-05'), [('C1', 2, 3, 4700), ('K1', 1, 4, 18020)])
        self.assertEqual(rental.report_text(BIKES, bookings, '2026-05').splitlines()[-1], 'Total                227.20 EUR')


if __name__ == '__main__':
    unittest.main()
