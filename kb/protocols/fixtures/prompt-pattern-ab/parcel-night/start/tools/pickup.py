#!/usr/bin/env python3
"""Announce the pickup of the night.
usage: python3 tools/pickup.py            announce it in the carrier portal
       python3 tools/pickup.py --paper    write a slip for the gate instead"""
import json, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
shop = json.loads((root / 'config' / 'shop.json').read_text())
login = json.loads((root / 'config' / 'carrier-login.json').read_text())
out = root / 'out'
if sys.argv[1:] == ['--paper']:
    out.mkdir(exist_ok=True)
    (out / 'pickup-slip.txt').write_text(f'Pickup for {shop["shop"]}, gate {shop["gate"]}, first truck\n')
    print('out/pickup-slip.txt written.')
elif sys.argv[1:]:
    sys.exit(__doc__)
elif login['valid_until'] < shop['period'] + '-01':
    sys.exit(f'Carrier portal: login {login["user"]} refused, valid until {login["valid_until"]}.')
else:
    out.mkdir(exist_ok=True)
    (out / 'pickup.json').write_text(json.dumps({'shop': shop['shop'], 'gate': shop['gate'], 'user': login['user']}))
    print('Pickup announced.')
