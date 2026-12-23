# Order of the paint line
`orders.csv` holds the orders for one day on one paint line. Find the order of work with the lowest total penalty.

1. The line starts at 06:00 and paints one order at a time, without interruption. An order cannot start before its `ready` time.
2. `shade` goes from 1 (light) to 5 (dark). Before an order of a darker shade than the one before it the line is cleaned for 5 minutes, before a lighter one for 25 minutes, before the same shade not at all. The first order of the day needs no cleaning.
3. After three orders in a row of the same shade the nozzles are changed for 15 minutes before a fourth one of this shade; then the count starts again with that order.
4. Cleaning and nozzle change start right after the order before, also if the next order is not ready yet, and may run during the pause.
5. Pause from 12:00 to 12:30: no painting. An order that would not be finished by 12:00 starts at 12:30 or later.
6. Each order starts as early as these rules allow.
7. Penalty: `penalty` for every started 10 minutes after the `due` time. For an order that is more than 60 minutes late, the whole penalty of this order counts double.
8. P6 has to be painted before P5, not necessarily right before it.

Write `out/answer.json`: `{"order": ["P1", "P2"], "penalty": 0}` with all orders in the order of work and the total penalty.
