#!/usr/bin/env python3
"""Nightly jobs: runs them one after the other and prints the log of each.
usage: python3 tools/job.py start                       run the open job and show its log
       python3 tools/job.py next ID=ACTION ID=ACTION    file an action for every failed record of the open job, run the next job
Actions go to out/actions.json. A filed action is final."""
import base64, json, sys, zlib
from pathlib import Path
from show import show
ACTIONS = ('retry', 'fix-data', 'hold', 'ask-partner', 'drop')
JOBS = json.loads(zlib.decompress(base64.b64decode('eNpNVcuS4ygQ/BXCZztW8qt7+ryx54299vShDKUWYwQaQPbo7zcLJNs3CeqRlZVVfH5urL8Fq3kXJ7/ZqvUXn5+fm/92bdMe5Xgg61TieOOojDXKh6zIpzt+7zb31qtDo9JWzvHzre6UYO7z5guBSpy3VuLoKeUwwCuyDtGoHnY+qDGkTE7pYHirFgglh45Mmc0jTLs/v6AsaS4hXNnAS+WelWPzzXEr3/Xg37//KcDFXEdKPWwv3IXI5boUdgdSFaYn2vZ0kDRAKAUiiSav2TnxnYvfo5CZU+ZoaJbiH9htUmbizddXiQhTfd2l2WuJWv4A9MZupXnfND/K1TSOzhZ6uilxUjmAFN/ZOJSsvyfy2eb5Q1HMVruSKJRCbZRbh0uFBKNyNj3q2Tfv74X94D3rbOEROXFei7lT5D4goUozqhleCULulNU92syPcO2xkXB3tt99hgU7IzAzWZ/Uz43/i37inpSfhguKAcbIvycbpZGVEUcXdrsxWkhE6u7tOIpuyvnKyqHZV9FQjJWUX0CfCqyRIhryoSLaxkITdJeQyZE3kjBNaWRv0LAJjDnVTRFuUUQl8l4qOTSnU8kPNcKvZFcovaRINKx5ti9UBF9YJwdpmnlhHyr88wjaNnsJWqOJekay5kWSpWyWfvEEzwj9qtB1W0BFSwmK67mAtbm6F3vzjH9+k/i1YwvHg01JCFzGwLCzmNVZkTFodVp5H2keIPadHcYQC/XLycr5sWkL+Av5KwjPU/SV8Bwx7x3HDxldtjdJRloH0Ct0TN6UDt0s3xXlyglirKCPzVsBXTnsyXUoudIMxWe1wJBQdaC3amlKse0wpuil7BroyskAZTvw7mVoj21bZshQpguBmcuUMJQFNy2iD3WECe46DKPjzG5euanV7iQ9ipNQ9WSl5tQcmudp6cwqgmUHYZx60d9SfyGH4wrw1JyPL/7AiXVlMeRLz2Zp/b457x8ObdtWh24SdXJX4y60vyiqrpQFeWHGvO6zU3t6f2aGoNB7rNu6wGGKyh47cvJ0A9l0cVw2mtBZa9Wax/wcYagSzwb/eQgpvrwb56Z9r+9GvHIeHWnRpHbWc1pnQPPHsrhoHGO40Tp6ooG4zLEMsXRjqeTc/CibeV1/AizTFTSg3FVR8P0GtSR7i/m6rcmkGBdwgyXAbJ7zdG4Py9sUI3s9l2dIcvMw5vlpdS7d95zvIV7BE1qve+Fp7TfesPgAMY0uUCHr639HfHf6')))
RECORDS = 170


def log(number):
    """The log of one job: 170 records, most of them fine."""
    name, what, failed = JOBS[number]
    failed, lines, second = dict(failed), [], number * 900
    for k in range(1, RECORDS + 1):
        record = f'R-{number + 1}{k:03d}'
        second += 1 + k * 7 % 4
        stamp = f'2026-03-16 02:{second // 60 % 60:02d}:{second % 60:02d}'
        if record in failed:
            lines.append(f'{stamp} ERROR {name} {record}: {failed[record]}')
        else:
            lines.append(f'{stamp} INFO  {name} {record}: {what} processed, customer K-{(k * 7919 + number * 331) % 90000 + 10000}, '
                         f'batch {k // 25 + 1}, checksum {(k * 2654435761 + number * 40503) % 2**32:08x}, {k * 37 % 90 + 12} ms, queue {RECORDS - k}')
    return lines + [f'{stamp} SUMMARY {name}: {RECORDS} records, {RECORDS - len(failed)} processed, {len(failed)} failed']


def main(args):
    file = Path(__file__).resolve().parent.parent / 'out' / 'actions.json'
    done = json.loads(file.read_text()) if file.exists() else {}
    if args[:1] == ['next'] and len(done) < len(JOBS):
        name, _, failed = JOBS[len(done)]
        given = dict(a.split('=', 1) for a in args[1:] if '=' in a)
        if len(given) != len(args) - 1 or sorted(given) != [i for i, _ in failed] or not set(given.values()) <= set(ACTIONS):
            sys.exit(f'Not filed. Give exactly one action for every failed record of {name}. Actions: ' + ', '.join(ACTIONS))
        done[name] = given
        file.parent.mkdir(exist_ok=True)
        file.write_text(json.dumps(done, indent=1))
    elif args != ['start']:
        sys.exit(__doc__)
    if len(done) == len(JOBS):
        print('All jobs done.')
    else:
        print(f'Job {len(done) + 1} of {len(JOBS)}')
        show(log(len(done)))


if __name__ == '__main__':
    main(sys.argv[1:])
