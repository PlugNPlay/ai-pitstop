
# Letter: money off for a fault
One text file per order: `out/KL-<order number>.txt`, e.g. `out/KL-4711.txt`.

## Amount
1. Kind of fault: `L` if it only affects the looks, `U` if something cannot be used as it should.
2. `L`: 10 % of the price, `U`: 25 % of the price. Only pieces with the fault count.
3. Round up to a full euro. Never more than 150 EUR per order.

## Letter
Start with these four lines, each on its own line, then a blank line:

    Ref: KL-<order number>-<kind>
    Amount: <amount> EUR
    Account: <4738 for L, 4739 for U>
    Valid until: <date of the letter plus 21 days, DD.MM.YYYY>

Then the text: greeting with the full name, two or three sentences about the item, its fault and the amount. The last line of the letter is always:

    You do not need to send anything back.
