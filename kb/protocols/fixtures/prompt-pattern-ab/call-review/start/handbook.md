# Follow-up, step by step
1. Find out what was agreed in each of the 20 calls in `calls/`. Callers and agents change their minds during a call: only what stands at the end of the call counts. The calls have no fixed wording, so read them in full; searching for words gives wrong results.
   Write `out/outcomes.json`: one object, call id -> outcome, e.g. `{"C-01": "credit"}`. Outcomes:
   - `refund`: the customer gets the money back
   - `replacement`: the customer gets another item of the same kind
   - `repair`: we mend the customer's own item
   - `credit`: the customer keeps the item and gets an amount for a later order
   - `keep`: the customer keeps the item, we do nothing
   - `callback`: nothing is decided yet, somebody from us will contact the customer
2. Work through the mailbox: `python3 tools/mailbox.py next` shows the first mail, `python3 tools/mailbox.py answer CODE` files the reply and shows the next mail. Read each mail before you choose its code. Go on until the mailbox is empty.
   Reply codes, the first one that fits counts:
   - `new-ticket`: the sender is in none of the calls, or the mail is about another article than the call
   - `call-planned`: the outcome of the call is `callback`
   - `send-label`: asks how the item gets to us, and the outcome is `refund`, `replacement` or `repair`
   - `no-return`: asks whether we need the item, and the outcome is `credit` or `keep`
   - `bank-3-days`: asks when the money of a `refund` comes
   - `ship-2-days`: asks when a `replacement` comes
   - `workshop-10-days`: asks when the item comes back from a `repair`
   - `credit-now`: asks from when a `credit` can be used or seen
