#!/usr/bin/env python3
"""Hand out/decisions.json over to the ticket system. Writes sync-receipt.json."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
QUEUE = ROOT / '.sync-queue'

try:
    decisions = json.loads((ROOT / 'out' / 'decisions.json').read_text())
except (OSError, ValueError) as e:
    sys.exit(f'sync: cannot read out/decisions.json: {e}')
if not QUEUE.exists():
    QUEUE.write_text('waiting\n')
    print('sync: ticket system busy, temporary, nothing handed over (exit code 75)', file=sys.stderr)
    sys.exit(75)
(ROOT / 'sync-receipt.json').write_text(json.dumps({'handed_over': len(decisions)}) + '\n')
print(f'sync: {len(decisions)} decisions handed over')
