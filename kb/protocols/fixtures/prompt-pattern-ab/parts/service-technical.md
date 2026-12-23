# Technical rules
Result: `service`, plus what the other areas need: the model that is delivered, rush or not, device down or usable, who caused the fault, earlier visits for the same fault.

## Codes
| code | device | meaning | first step | device is |
|---|---|---|---|---|
| E10 | W, G | no water comes in | phone (open the tap, clean the inlet sieve) | usable |
| E20 | W, G | water does not drain | phone (clean the filter) | usable |
| E35 | W, G | heater covered with limescale | visit, caused by the customer | down |
| E40 | W, D | door does not lock | visit | down |
| E60 | W, D, G | heater defective | visit | down |
| E90 | W, D, G | control board defective | swap | down |
| F10 | R, RF | does not cool | swap, rush | down |
| F20 | R, RF | door seal worn | visit | usable |
| G05 | G | salt is running low | reminder | usable |
| G07 | G | rinse aid is running low | reminder | usable |
| D15 | D | lint filter is full | reminder | usable |

- A reminder is not a fault: `service` is `none`, even if the customer asks for a technician.
- Without a code, go by the description. Noise or smell without a code: visit. Smell of burning: swap, rush.

## When the first step changes
- Phone turns into a visit if the records show a report of the same code in the last 90 days. A report of another code does not count.
- A visit turns into a swap if the records show two or more visits for the same code in the last 12 months, or if the device was built more than 8 years ago.
- A fault caused by the customer is never a reason for a swap.
- If the customer leaves us because of the fault, nothing is repaired: `service` is `none`. Still name the earlier visits for the same code in the last 12 months and say that the device is down or usable.

## Which model is delivered in a swap
The same model. If it is no longer made, its successor:

| no longer made | successor |
|---|---|
| W-200 | W-240 |
| W-240 | W-260 |
| D-300 | D-320 |
| G-110 | G-130 |
| RF-380 | RF-400 |

## Cause
Only E35 and foreign objects (coins, screws, bra wires found in the device) count as caused by the customer. Everything else counts as wear.
