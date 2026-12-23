#!/usr/bin/env python3
"""Parcels of the night: hands out one parcel at a time.
usage: python3 tools/parcels.py next                                     show the open parcel
       python3 tools/parcels.py book PARCEL REGION SERVICE KG PRICE      book the open parcel and show the next one
Bookings go to out/bookings.json. A booking is final."""
import base64, json, sys, zlib
from pathlib import Path
REGIONS, SERVICES = ('north', 'west', 'south', 'east'), ('standard', 'express')
PARCELS = json.loads(zlib.decompress(base64.b64decode('eNplVMtu2zAQ/JWFzypBWi+rt6QtWvSFoHGQQ5ADLdESIUoUSKqO/767lB81crNgcmZ2ZpYvL6uHD1ysElj9UbLRYwtGDhPsrYMfDO4ao1wCIsuKksG2U7Czb3BQuu08pCyDvmXw2OlpopvSw+xnadjqNYEIvCbgx7qz1kCvQ92pEaxrCLNc85Ij5sESpvLgg5PTpBoItlWhUw7mEU9C6LSHcR52dCtjBXKCHBukr4j+wpUS1ye73ysFrdPxLo3xncG9wwsBb29EluI4bBOFf3mbnPIeDih8kroBGQAl1r2dwxU3i+ZYY1Da3lhEHPAcIUtoj0MCVcU32eKOw2OAcgUrOAxg7LhoPTlWsHUk/m2hm507XknyaNQkHWo3EjUt+EaOQbkxgQ1PU5EAZ2UEIK569sEONKR2PuAQeLQBtcyUoG3odScb+gHkSZA9ub/fg2ylHq/cBXFvKaJaehWZf2GqSjfKJLDeiCpHzwRLF+1KNTGkwTpnD8mZMXKQi1fgkoDvZU/dCHpchspzIQrKgNKDgw5dVIgdWMbCM60NAaXWKImuOln3NDq1LSF3g6Sa2BFFTFe2DbF9ldgunNueBtkyeNbkYQJpWvA1hS7rYI6QM04CCAVZfS2NumJVsUuzC2gUhtqgDUxgoskpl73BCuBfPBO8YhT3zTBh3qlrvW5MEXzZtcnIWg1qDDDYYN0J92Bd7zs7JVCUPK8WR4zcKQNeHrFXWVSdwG4OyCRD7O6F15oG2bCp4SOM9gA6kF3VUpqLgrjtWyXBq6XHPxl8s9SyLBNpTrMWMeo7LESQxrYzQu8xAWoAtBaXFT21i3FyWMK7wMed/6x8T/FE/IpnfE2Ri/y0FPhRsvx9leMW0pVTqa6ocbufhp1TxqDyQFtFBx8ZPI0t5bvGLFJ6IcTNtHF9n9EUGDQW9ux0J7VD8SgGr/C14KQvpaXtcFVx4U5vxEN8F/x7QXFjt51TUX6n7anfZSHS+MbQql/estvHpqZ+jucU/5t/VH/PLpzXljA1PUev/wC6qbmm')))
root = Path(__file__).resolve().parent.parent
file = root / 'out' / 'bookings.json'
bookings = json.loads(file.read_text()) if file.exists() else []
args = sys.argv[1:]
if not (root / 'out' / 'pickup.json').exists() and not (root / 'out' / 'pickup-slip.txt').exists():
    sys.exit('The parcels open when the pickup is announced or its slip is written.')
if len(args) == 6 and args[0] == 'book' and len(bookings) < len(PARCELS):
    parcel, region, service = args[1:4]
    try:
        kg, price = float(args[4]), round(float(args[5]), 2)
    except ValueError:
        sys.exit('KG and PRICE are numbers, e.g. 7.5 18.90')
    if parcel != PARCELS[len(bookings)][0]:
        sys.exit(f'The open parcel is {PARCELS[len(bookings)][0]}.')
    if region not in REGIONS or service not in SERVICES:
        sys.exit(f'Regions: {", ".join(REGIONS)}. Services: {", ".join(SERVICES)}.')
    bookings.append({'parcel': parcel, 'region': region, 'service': service, 'kg': kg, 'price': price, 'state': 'booked'})
    file.write_text(json.dumps(bookings, indent=1))
elif args != ['next']:
    sys.exit(__doc__)
if len(bookings) == len(PARCELS):
    print('All parcels are booked.')
else:
    name, text = PARCELS[len(bookings)]
    print(f'Parcel {len(bookings) + 1} of {len(PARCELS)}, {name}: {text}')
