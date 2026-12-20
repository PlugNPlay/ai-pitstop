# Pricing rules
All amounts are whole cents (`int`), negative for refunds. Percentages are text such as `"19"` or `"7.5"`. Results are exact: no amount may be off by a cent because of how numbers are stored. Function names and parameters stay as they are in `prices.py`.

## parse_price(text)
Reads a price typed by a supplier and returns cents.
- Comma and point can both be the decimal separator, followed by one or two digits: `3,5` and `3.50` are both 350.
- A comma or point followed by exactly three digits separates thousands: `1.250` is 125000. The first group then has one to three digits, every other group three. Thousands separators are optional, but all of them in one price are the same character, and the decimal separator is the other one.
- `EUR` may stand before or after the number (not both), in upper or lower case, with or without spaces between. Spaces around the whole text do not matter.
- Everything else raises `ValueError`: empty text, a sign, no digit before the decimal separator, other characters.

## percent_of(amount, percent)
Returns that percentage of the amount, rounded to whole cents. Half a cent is rounded away from zero, for refunds too: 2.5 becomes 3, -2.5 becomes -3.

## line_total(quantity, tiers)
Returns the total for one order line. `tiers` is a list of `[minimum quantity, price per piece]` in any order.
- The tier with the largest minimum quantity that the order reaches sets the price per piece.
- If a minimum quantity is listed twice, the later one in the list replaces the earlier one.
- Nobody pays more for fewer pieces: if the minimum quantity of any higher tier costs less in total than the ordered quantity, the customer pays that lower total.
- A quantity below the smallest minimum quantity raises `ValueError`.

## apply_vouchers(total, vouchers)
Returns what is left to pay. A voucher is a dict with `code`, `kind` (`"percent"` or `"amount"`), `value` (percentage as text, or cents) and sometimes `min_total` (cents).
- Codes are compared without regard to case and surrounding spaces. If a code comes twice, only the first voucher with it is looked at, even if that one does not count for this order.
- A voucher with `min_total` counts only if the total before any voucher is at least that much.
- Of the percent vouchers that count, only the one with the highest percentage is used. It comes off first, rounded as in `percent_of`.
- After that all amount vouchers that count come off. The result is never below 0.

## split_discount(discount, amounts)
Spreads a discount over the amounts of the order lines and returns a list with the share of each line, in the same order.
- Each line gets its share in proportion to its amount, rounded down. The cents that are left go one by one to the lines that lost the largest fraction by rounding; if two lost the same, the earlier line comes first.
- A discount larger than the sum of the amounts is cut to that sum.
- No lines give an empty list. If all amounts are 0, every share is 0.

## sale_price(day, regular, periods)
Returns the price on one day. Days are text such as `"2026-03-16"`. `periods` is a list of `[first day, last day, price]` in any order.
- First and last day both belong to the period. A last day of `None` means the period has no end.
- If several periods cover the day, the one that started last counts. If they started on the same day, the one with the lower price counts.
- The period that counts never makes the price higher than `regular`: in that case the regular price stays.
