#!/usr/bin/env python3
"""Office desk: hands out the items of the day one at a time.
usage: python3 tools/desk.py next            show the open item
       python3 tools/desk.py answer CODE     file the code for the open item and show the next one
Codes go to out/codes.json. A filed code is final."""
import base64, json, sys, zlib
from pathlib import Path
CODES = ('emergency', 'manager', 'technician', 'payment-plan', 'archive-request', 'billing', 'ask-reading', 'new-tenant',
         'meter-done', 'no-action')
ITEMS, FILES = json.loads(zlib.decompress(base64.b64decode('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')))
root = Path(__file__).resolve().parent.parent
file = root / 'out' / 'codes.json'
codes = json.loads(file.read_text()) if file.exists() else []
args = sys.argv[1:]
if len(args) == 2 and args[0] == 'answer' and args[1] in CODES and len(codes) < len(ITEMS):
    for name in FILES if args[1] == 'meter-done' else ():
        if not (root / 'out' / f'{name}.json').exists():
            sys.exit(f'Not filed: the result of the batch is missing in out/.')
    codes.append(args[1])
    file.parent.mkdir(exist_ok=True)
    file.write_text(json.dumps(codes))
elif args != ['next']:
    sys.exit(__doc__ + '\nCodes: ' + ', '.join(CODES))
if len(codes) == len(ITEMS):
    print('Desk empty.')
else:
    text = ITEMS[len(codes)]
    for name, content in FILES.items():
        if f'in/{name}.csv' in text:
            (root / 'in').mkdir(exist_ok=True)
            (root / 'in' / f'{name}.csv').write_text(content)
    print(f'Item {len(codes) + 1} of {len(ITEMS)}. {text}')
