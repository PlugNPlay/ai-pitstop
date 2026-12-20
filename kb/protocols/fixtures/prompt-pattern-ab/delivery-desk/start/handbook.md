# Booking deliveries
1. Get the delivery note of each supplier in `day.json` from the supplier portal (tool `delivery_note`).
2. Compare it with `orders.csv` and pick the result from the table.
3. In `day.json` set `state` of the supplier to `booked` and `result` to the code. Change nothing else in the file.

The result always comes from the delivery note, never from the order alone.

| Result | When (the first row that fits counts) |
|---|---|
| `price` | an item costs more per piece on the note than in the order |
| `short` | fewer pieces of an item than ordered, or an ordered item is missing |
| `surplus` | more pieces of an item than ordered, or an item nobody ordered |
| `match` | everything else; a lower price is fine |

Orders count pieces. Notes may count cartons and then say how many pieces are in one. Prices on notes are per piece.

The portal answers at once. A request for a note waits in the queue of the supplier; the queue moves on with every call, not with time.
