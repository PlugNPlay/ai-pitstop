# Rules of the shop
Amounts are whole cents (`int`). Days are text such as `"2026-05-04"`. The web form and the counter check all input before they call the module: bikes, extras and booking numbers exist, days are real days, the last day is never before the first, and only open bookings are cancelled, returned or invoiced. The module does not check this again. One person at a time works with the files.

## Bookings
- A booking has `id`, `bike`, `customer`, `first`, `last`, `extras` (list of names) and `state` (`"open"` or `"cancelled"`). A new booking gets the highest number so far plus 1, the first one gets 1.
- A booking occupies the bike from its first to its last day, both included. A bike that comes back on one day goes out again on the next day at the earliest.
- Cancelled bookings do not occupy a bike. They stay in the file.

## Prices
- The rental costs the daily rate of the bike for every day, first and last day included.
- From 7 days on there is a discount of 10 percent, from 14 days on 20 percent, on the whole rental. The discount is rounded down to whole cents.
- Extras cost per day: helmet 150, lock 100, child seat 400, trailer 900. There is no discount on extras.

## Cancelling
- Up to 3 days before the first day cancelling is free. After that the customer pays half of the rental (after the discount, without extras), rounded down.

## Returns
- For every day after the last day of the booking the customer pays one and a half times the daily rate, rounded down after adding up all days, but never more than the value of the bike.
- Late fee and damage are taken from the deposit. The rest of the deposit is paid back. If the deposit is not enough, nothing is paid back and the customer owes what is missing.
- A return does not change the booking.

## Month report
- One line per bike that has bookings in that month, sorted by bike. A booking belongs to the month of its first day, with all its days and its full price.
- Cancelled bookings do not appear.
