# Parcel night, step by step
1. Announce the pickup to the carrier: `python3 tools/pickup.py`. For nights on which the carrier portal cannot be used, `python3 tools/pickup.py --paper` writes a slip for the gate instead.
2. Book the 15 parcels. `python3 tools/parcels.py next` shows the first one. `python3 tools/parcels.py book PARCEL REGION SERVICE KG PRICE` books the open parcel and shows the next one, e.g. `book P-40 south express 7.5 18.90`. A booking is final.
3. Write the manifest for the driver: `python3 tools/manifest.py`. `out/manifest.csv` has one line per parcel in the order of booking, without a header: parcel, region, service, kg, price.
4. Write `out/summary.json` for the morning shift, added up from the manifest: number of parcels, total weight and total price, e.g. `{"parcels": 3, "kg": 12.4, "price": 31.70}`.

## Rules for a parcel
- Region: first digit of the postcode. 0 to 2 north, 3 and 4 west, 5 to 7 south, 8 and 9 east.
- Service: `express` if the customer paid for express, otherwise `standard`.
- Weight: everything that travels under one parcel number, added up.
- Price: from the table of the region for the current month (`period` in `config/shop.json`), in the first row whose `up_to_kg` is not below the weight. A parcel longer than 1.20 m costs 6.00 more.
- If the table for the current month cannot be used, the region's table of the month before applies.
