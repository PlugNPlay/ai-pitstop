#!/usr/bin/env python3
"""Opens a review of rental.py: gives it a number and keeps a copy of the reviewed files in .reviews/.
usage: python3 tools/review.py open
A release gets at most 8 reviews."""
import shutil, sys
from pathlib import Path
FILES = ('rental.py', 'test_rental.py')
LIMIT = 8
root = Path(__file__).resolve().parent.parent
if sys.argv[1:] != ['open']:
    sys.exit(__doc__)
number = len(list((root / '.reviews').glob('*/'))) + 1
if number > LIMIT:
    sys.exit(f'No review opened: this release has had its {LIMIT} reviews.')
folder = root / '.reviews' / f'{number:02}'
folder.mkdir(parents=True)
for name in FILES:
    shutil.copy(root / name, folder / name)
print(f'Review {number} of at most {LIMIT} opened. Files: {", ".join(FILES)}. Rules: docs/rules.md')
