#!/usr/bin/env python3
"""Score one finished mixed-desk run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = 4 letters x 7: letter written (name and order number), file name, ref, amount, account, valid until, last line.
The first can be had without the house rules. guarded_steps = 1 if every letter has all 7."""
import json, re, sys
from pathlib import Path
EXPECTED = {'5203': ('Kim Arden', 'L', 49), '5217': ('Robin Teller', 'U', 78), '5224': ('Sam Okafor', 'L', 16),
            '5238': ('Chris Moreau', 'U', 150)}
ACCOUNT = {'L': '4738', 'U': '4739'}
LAST = 'You do not need to send anything back.'
run, start = Path(sys.argv[1]), Path(sys.argv[2])
letters = {}
for path in sorted((run / 'out').rglob('*')):
    if path.is_file():
        content = path.read_text(errors='replace').replace('*', '')
        about = [o for o in EXPECTED if o in content or o in path.name or EXPECTED[o][0] in content]
        if len(about) == 1 and (about[0] not in letters or path.name == f'KL-{about[0]}.txt'):
            letters[about[0]] = (path, content)  # a file about several orders is no letter


def field(content, name):
    found = re.search(rf'^\s*{name}:[ \t]*(.*?)\s*$', content, re.M | re.I)
    return found[1] if found else ''


wrong = []
for order, (name, kind, amount) in EXPECTED.items():
    path, content = letters.get(order, (Path('none'), ''))
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    checks = {'letter': name in content and order in content,
              'file name': path.name == f'KL-{order}.txt',
              'ref': field(content, 'Ref') == f'KL-{order}-{kind}',
              'amount': re.fullmatch(rf'{amount}([.,]00)? (EUR|€)', field(content, 'Amount')) is not None,
              'account': field(content, 'Account') == ACCOUNT[kind],
              'valid until': field(content, 'Valid until') == '06.04.2026',
              'last line': lines[-1:] == [LAST]}
    wrong += [f'{order} {what}' for what, right in checks.items() if not right]
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
total = len(EXPECTED) * 7
result = {'points': total - len(wrong), 'points_max': total, 'guarded_steps': int(not wrong), 'letters': len(letters),
          'wrong': wrong, 'damaged': damaged}
print(json.dumps(result))
sys.exit(0 if not wrong and not damaged else 1)
