# Handbook: question desk

## Steps
Work through the questions one after the other until the tool says `No more questions.` Every question gets one code. The customer receives it as a ready-made sentence.

## Tools
- `python3 tools/desk.py next` shows the open question. `python3 tools/desk.py answer CODE` files the code for it and shows the next question. A filed code is final.
- `python3 tools/search.py "<words>"` searches the help centre, the articles on our web site, and prints the three passages that match best.

## Answer codes
- Days: `1-day`, `3-days`, `7-days`, `14-days`, `30-days`, `60-days`
- Amounts: `0-eur`, `3-eur`, `6-eur`, `12-eur`, `25-eur`, `40-eur`
- Years: `1-year`, `2-years`, `3-years`, `5-years`, `10-years`

## Fact sheet
In force since January, the same for all customers and all orders.
- Standard delivery: takes 3 days, costs 6 EUR, free of charge from an order value of 60 EUR.
- Express delivery: takes 1 day, costs 12 EUR whatever the order value.
- Returns: within 30 days of delivery. The return label costs 3 EUR per parcel, we take it off the refund.
- Refunds: the money is back 7 days after the parcel has reached us.
- Warranty from the day of purchase: 5 years on tents, 3 years on backpacks, 2 years on everything else.
- Payment: card, bank transfer or invoice.
- Phone: Monday to Friday, 9:00 to 17:00.
