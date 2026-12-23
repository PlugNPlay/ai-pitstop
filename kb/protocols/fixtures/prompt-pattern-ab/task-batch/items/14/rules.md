# Pay rules
1. A row in `shifts.csv` whose end is earlier than its start ends on the next day. `break` is the recorded break in minutes.
2. Two rows of one person with less than 60 minutes between the end of the first and the start of the next are one shift. The time between them is break and is added to the recorded breaks.
3. The start of a shift is rounded up to the next full quarter of an hour, its end down to the last one. Only the start and end of the whole shift are rounded, not the rows inside it.
4. From the rounded length of a shift the break comes off: the recorded one, but at least 30 minutes if the shift is longer than 6 hours, at least 45 minutes if it is longer than 9 hours.
5. Extra pay goes by the clock, minute by minute: night (22:00 to 06:00) 25 percent, Sunday 50 percent, public holiday 100 percent. Night and Sunday are added up. On a public holiday only the 100 percent count, nothing is added.
6. The break is taken from the minutes with the lowest extra pay; among equal ones from the latest.
7. Overtime: the paid minutes of a week (Monday to Sunday) beyond 2400 are overtime, counted in the order in which they were worked. For this count all minutes of a shift belong to the week in which the shift begins. An overtime minute gets 20 percent more, added to its other extra pay, but nothing more if its extra pay is already 50 percent or higher; it still counts as an overtime minute.
8. The hourly rate is the one valid on the day the shift begins. All percentages are taken from this rate. Round once, at the end, the total of each person to whole cents, half a cent up.

Public holidays: 2026-05-14, 2026-05-25.
