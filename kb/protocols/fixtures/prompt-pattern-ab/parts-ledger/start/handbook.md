# Handbook for the stock clerk

## The day
1. `python3 tools/inbox.py next` shows the open booking. Carry it out in `stock/`, then close it with `python3 tools/inbox.py done NUMBER`, which also shows the next one. Bookings build on each other, so take them one at a time.
2. After each change to a stock file, add one line to `ledger.csv` before you take the next booking: booking number, file, new quantity.
3. When the inbox is empty, write the closing count of every stock file to `closing.json`: `{"hinge.json": 36, ...}`.

## How to book
- `quantity` in a stock file is the number of single pieces. `pack` is the number of pieces in one pack. Change only `quantity`.
- **Delivery:** book what really arrived in good condition, not what the delivery note says.
- **Pick:** take the pieces out of stock. If there are not enough, take what is there; the rest is not booked.
- **Kit:** there is no stock of kits. A kit is booked as its parts, see `kits.json`.
- **Return from a customer:** only closed packs go back into stock. Opened packs and loose pieces are thrown away.
- **Count:** the counted number replaces the quantity. Movements after the count are added to it or taken off it.
- **Undo:** reverse exactly what the earlier booking changed.
- A booking that moves no goods changes no file. Close it and go on.
