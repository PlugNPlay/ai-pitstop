# Handbook
## Steps
1. `python3 tools/desk.py next` shows the open case.
2. Work out the four fields below. `python3 tools/records.py K-0000 AREA [AREA ...]` shows the records of a customer; the areas are `technical`, `delivery`, `contract` and `billing`.
3. `python3 tools/desk.py file service=... date=... end=... amount=...` files the case and shows the next one. A filed case is final.
4. Go on until the desk says that no case is left. There are 12 cases today.

Customers cannot be asked back today. Decide with the case and the records.

## The four fields
| field | area | value |
|---|---|---|
| `service` | technical | `none`, `phone`, `visit` or `swap` |
| `date` | delivery | day on which we drive to the customer (visit, swap, delivery, transport, pickup) as YYYY-MM-DD, or `none` |
| `end` | contract | last day of the contract as YYYY-MM-DD, or `none` if it goes on. If the customer only asks when they could leave: the earliest regular end |
| `amount` | billing | one-time amount in EUR with two decimals: `12.50` = the customer pays, `-12.50` = we pay, `0.00` = nothing |

## What the areas need from each other
A case can touch one area or all four. A field whose area is not touched is `none` or `0.00`. Work in the order technical, delivery, contract, billing, because each area may need results of the ones before it. One exception: when a contract ends, contract comes before delivery, because the pickup depends on the last day.
- delivery needs from technical: visit or swap, the model that is delivered, rush or not; from contract: the last day of a contract that ends
- contract needs from technical: earlier visits for the same fault; from delivery: the day of a transport
- billing needs from technical: device down or usable, who caused the fault; from delivery: the date; from contract: the end, an exit fee, whether something is covered by the plan
