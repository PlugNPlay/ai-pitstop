# Booking desk, step by step
1. `python3 tools/desk.py next` shows the first request.
2. Handle it in the booking system. One or two calls are enough for each request.
3. `python3 tools/desk.py file ANSWER` files the answer and shows the next request. Go on until there are no more requests.

## Good to know
- The answer is one value: the ref the booking system returned, a number, or an amount in EUR with two decimals, e.g. `118.50`. The request says which.
- Dates and times in the requests are the local time of the house (Berlin, summer time).
- VAT is 19 %.
- Nobody is there to answer questions: decide with what the request says.
