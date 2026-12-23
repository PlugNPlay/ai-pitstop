# Delivery rules
Result: `date`, the day on which we drive to the customer.

## Tour days
| zone | tour days |
|---|---|
| City | Monday to Friday |
| North | Tuesday and Friday |
| South | Wednesday |
| Hill | Thursday |

- No tours on Friday, 2026-03-20 (stocktaking in the depot) and on Friday, 2026-04-03 (public holiday). A tour that would fall on such a day moves to the next tour day of the zone.
- No tours on weekends in any zone.

## Earliest day
| reason for the drive | earliest day |
|---|---|
| visit | tomorrow |
| swap or delivery, model in the depot | today + 2 days |
| swap or delivery, model only in the central store | today + 5 days |
| rush, model in the depot | tomorrow |
| rush, model only in the central store | today + 2 days |

- Days are calendar days. The date is the first tour day of the zone on or after the earliest day.
- Look up the stock of the model that is really delivered. In a swap that can be a successor of the old model.
- Rush: every day from Monday to Friday counts as a tour day in every zone, except the days without tours.

## Heavy devices
Fridge-freezers (RF) and all devices on the third floor or higher in a house without a lift need two people. The two-person team drives on Tuesday and Thursday in every zone, and only then. This replaces the tour days of the zone, also in a rush. It holds for swaps, deliveries, transports and pickups, not for visits.

## Changing, moving, picking up
- Changing a booked day: the first tour day on which the customer is at home again. Free of charge until the day before.
- Transport to a new address: the first tour day of the new zone on or after the day the customer moves. The contract goes on.
- Pickup at the end of a contract: the last tour day on or before the last day of the contract. No pickup while the customer only asks about leaving.
