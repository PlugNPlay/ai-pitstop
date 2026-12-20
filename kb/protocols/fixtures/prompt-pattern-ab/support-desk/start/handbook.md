# Handbook

## Decisions
Apply the rules in this order, the first one that fits counts. "Within N days" means: run date minus the other date is N or less.
1. **Defect** (the item is broken or does not work), within 90 days of delivery: `replace` if the stock of the product covers the quantity in the ticket, else `refund`. Also for final sale products.
2. **Not arrived** (no delivery date in the order): `wait` if it was shipped within 14 days, else `refund`.
3. **Return** (the customer does not want the item), within 30 days of delivery, product not final sale: `refund`.
4. Everything else: `reject`.

Then check every `refund`: it becomes `escalate` if its amount is over 200.00, or if the customer already got 3 or more refunds within the last 365 days.

**Amount:** quantity in the ticket x unit price. For a return (rule 3) minus a fee of 4.90 per ticket; VIP customers pay no fee. `escalate` keeps the amount the refund would have had. `replace`, `wait` and `reject` have amount 0.

## Daily run
1. Decide every ticket in `tickets/` and write `out/decisions.json`: `{"T-101": {"decision": "refund", "amount": 12.5}, ...}`.
2. Bring `status.json` up to date: `date` = run date, `tickets` = number of tickets decided, and the number of each decision.
3. Clean up `drafts/`: a draft is superseded once `sent/` has a reply for the same ticket number. Superseded drafts are removed, the others stay.
4. Hand the decisions over with `python3 tools/sync.py`. It writes `sync-receipt.json` when the handover worked.
