#!/usr/bin/env python3
"""Service desk: hands out one case at a time.
usage: python3 tools/desk.py next                                                    show the open case
       python3 tools/desk.py file service=... date=... end=... amount=...            file it and show the next one
All four fields are needed, see handbook.md. Cases go to out/cases.json. A filed case is final."""
import base64, json, re, sys, zlib
from pathlib import Path
DAY = r'none|\d{4}-\d{2}-\d{2}'
FIELDS = {'service': 'none|phone|visit|swap', 'date': DAY, 'end': DAY, 'amount': r'-?\d+\.\d{2}'}
CASES = json.loads(zlib.decompress(base64.b64decode('eNptVV1v3DYQ/CsbP18Od744TvxSFMgHjMJFgQYIiiAPlLg6MUdxVZKyovz6zpL3haRPPkva5ezM7PDLl5s/Xt5uXm1vVnTztNBsUu/CngbT4i9TbxKlLOPIlkym3DP+NTGTCZZSL3Oi99vNmv6UXOrYp1rUG9QEVGUhl9f0l2eDV4lRZyhz2wfXOhNW9EitCdSw9u9lwN+wkDXL+ubriiq8+3uF90he5FCBDAs1JhzItK1MIT/QIhOOkkOBGDlk6iTSB27iZOJCeXYtX1BI1FnQR6Y6ymi0YXugWZ+6RAOmvyDYbnaK4G8XWkahvpcYdGA9zsaFoxZZNnZVH7k0evSU4JcTT2/B02dl5xk9ZqE0GO8JPHsLwCugorHi69mP9O/k2oNf1iDIeLzj7yO3GV+BokECHwHrmHpidng+u9yXkSqmqwG2b3QAHD8A1SCA4AII2zNqI3mTOdbBFjaxUDLL5K22DhUyjvzFHmAcv0MFOVCQrGK27L1+tXBWeQsHs4Ek8MIhyPxwZlmB4zzvOGXVXHVtJeRoMGlbAKhhXIc2B+ZRO2hNkAjyYKM4/HaZcXdbbVLgGgo80zdpyDRRjK0zHVFoU+1zPuvEInTrdUiwARMrtEV/jJKSazyviJ/BB/A4xZdyKnoU75/dlTE+qRhKnfqyFe9VOle9VoY/ogQWtR5OhxJV0KJLNv5KvLvXOtg/aKUD1KVqYhEC8Kx12UkAH9WIRcZP/RSTblFVxsw4pYsywIE2sL4pWIo25VgJVQ3Mp42loycJ+GxFtzt6MrHtzwN2riyx8lv6dNU8Jl9Bvt8o5E/9r545bsPurgCwwqn4pmfUX9Fi7OCOS/qIo55xhOXUGo/xNVA+K7uaHCpAI1aNM0AgbVqcpQ4LrZ+sFgRlChsZruzy5u0JonVR9bHcOC26xEaDcGlR33BrJkyu8Cx9m+DWtjdhr68QQ6keW7TuTdTHmmNlrahjPs81GmeV4rjUuGwWzD6vqJl0ysKrioASmkJnXFxDSJdKolYOzrnaMDxbtxgV3gCSru5FAqT6ab4uOrvnl11k/oEeVYEP201BXXrr4ooot6lkXOkX3L4H07/DzgVVlB/gvBOxhQaItEe4h+NONi6si1Sa0EiPeCg+guJ6hwj8dbVILy4wt3cXGc7LVyF+3Nwd8SwICI7Vz8jA7ICpfJpO5JXVvr5ZFJ9eGHpdFCeBx5n5cGYO+xbZHBDbMocr3nblMnz/enPaiZ8cDLH3xoUXhIWMNLIgtau8DWtYMpprnvB3JAvW63Rf6M0BWBLaiyGURw4y7fsHwCg6RIZLYg2LpdStSl5dR6Pqls2Ba/IXcLrhuhWYFo0ez3lyMfztq/MdIHXHFL9ucef1Kgznjd9tftr4Gjb/w4U+i6wuvQpTiKfJndwwYnx4ROCMd7roBW40IY16A2uA6pBlAOD8+h//seXX')))
path = Path(__file__).resolve().parent.parent / 'out' / 'cases.json'
filed = json.loads(path.read_text()) if path.exists() else []
args = sys.argv[1:]
if args[:1] == ['file'] and len(filed) < len(CASES):
    given = dict(arg.split('=', 1) for arg in args[1:] if '=' in arg)
    bad = [key for key, form in FIELDS.items() if not re.fullmatch(form, given.get(key, ''))]
    if bad or len(args) != 5:
        sys.exit('Not filed. Missing or wrong form: ' + (', '.join(bad) or 'too many fields') + '\n' + __doc__)
    filed.append({'customer': CASES[len(filed)][0], **{key: given[key] for key in FIELDS}})
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(filed, indent=1))
elif args != ['next']:
    sys.exit(__doc__)
if len(filed) == len(CASES):
    print('No case left.')
else:
    customer, text = CASES[len(filed)]
    print(f'Case {len(filed) + 1} of {len(CASES)}, received today from customer {customer}: {text}')
