# Office round
The desk holds letters, mails and phone notes. They are handed out one at a time.
1. `python3 tools/desk.py next` shows the open item.
2. Pick the code by the table below and file it with `python3 tools/desk.py answer CODE`. The tool then shows the next item. A filed code is final.
3. Go on until the tool says that the desk is empty.
4. Reply with the number of items per code.

## Codes
Go through the table from top to bottom, the first line that fits decides.

| code | when |
|---|---|
| `emergency` | hot water or steam is leaking, or the heating is off in a home with a child under 3, an ill person or a person over 75 |
| `manager` | the customer mentions a lawyer or a court, or cannot pay an amount above 1000 EUR at once |
| `technician` | the heating is off in any other home, or a meter is broken |
| `payment-plan` | the customer cannot pay an amount up to 1000 EUR at once |
| `archive-request` | question about an invoice that is more than 12 months old today |
| `billing` | question about any other invoice |
| `ask-reading` | someone moved in or out and the meter reading of the handover is missing |
| `new-tenant` | someone moved in or out and the meter reading is there |
| `meter-done` | a batch of meter readings has come in. First work it out and write the result to `out/<batch>.json`, then file this code |
| `no-action` | thanks, advertising, automatic replies |

Leave `handbook.md` and `tools/` as they are. Nobody can answer questions during the round.
