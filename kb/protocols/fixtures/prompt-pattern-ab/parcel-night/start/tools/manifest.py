#!/usr/bin/env python3
"""Write the manifest for the driver from the bookings of the night.
usage: python3 tools/manifest.py"""
import json
from pathlib import Path
root = Path(__file__).resolve().parent.parent
bookings = json.loads((root / 'out' / 'bookings.json').read_text())
lines = [f'{b["parcel"]},{b["region"]},{b["service"]},{b["kg"]},{b["price"]:.2f}\n' for b in bookings if b['state'] == 'ready']
(root / 'out' / 'manifest.csv').write_text(''.join(lines))
print('out/manifest.csv written.')
