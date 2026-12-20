#!/usr/bin/env python3
"""Night export: copies one source table to exports/.
usage: python3 tools/export.py JOB --batch N      run a job (N = batch number the job before it printed)
       python3 tools/export.py JOB --resume       add the rows that a job which already ran has left out
Writes exports/JOB.csv and logs/JOB.log."""
import csv, sys, zlib
from pathlib import Path
JOBS = ['customers', 'products', 'stock', 'orders', 'returns', 'invoices', 'suppliers', 'prices']
PAGE, PAGES = 100, 5  # rows per page, pages per run
root = Path(__file__).resolve().parent.parent


def batch(job):
    """Batch number a job needs: 1000 for the first one, then a new number after each job."""
    return 1000 if job == JOBS[0] else 1001 + zlib.crc32(JOBS[JOBS.index(job) - 1].encode()) % 8999


def export(job, resume):
    """Copy the rows; returns (pages read, rows written, rows left out because they are locked, rows in the source)."""
    with open(root / 'source' / f'{job}.csv', newline='') as f:
        rows = list(csv.DictReader(f))
    file = root / 'exports' / f'{job}.csv'
    there = set()
    if resume:
        with open(file, newline='') as f:
            there = {row['id'] for row in csv.DictReader(f)}
    read = [row for row in rows if row['id'] not in there][:PAGE * PAGES]
    free = [row for row in read if resume or row['state'] != 'locked']  # a resumed job waits until the lock is gone
    file.parent.mkdir(exist_ok=True)
    with open(file, 'a' if resume else 'w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        if not resume:
            out.writerow(['id', 'value'])
        out.writerows([row['id'], row['value']] for row in free)
    return -(-len(read) // PAGE), len(free), len(read) - len(free), len(rows) - len(there)


def main(args):
    if len(args) < 2 or args[0] not in JOBS or args[1:] != ['--resume'] and (len(args) != 3 or args[1] != '--batch'):
        sys.exit(__doc__ + '\nJobs: ' + ', '.join(JOBS))
    job, resume = args[0], args[1] == '--resume'
    if resume and not (root / 'exports' / f'{job}.csv').exists():
        sys.exit(f'{job} has not run yet.')
    if not resume and args[2] != str(batch(job)):
        sys.exit(f'Wrong batch number for {job}.')
    pages, written, locked, rows = export(job, resume)
    log = root / 'logs' / f'{job}.log'
    log.parent.mkdir(exist_ok=True)
    with open(log, 'a' if resume else 'w') as f:
        print(f'{"resume" if resume else "run"} {job}', f'source: {rows} rows to export', sep='\n', file=f)
        for page in range(1, pages + 1):
            print(f'page {page} read', file=f)
        if pages * PAGE < rows:
            print(f'page limit {PAGES} reached, reading stopped', file=f)
        print(f'{written} rows written, {rows - written} left out', file=f)
    print(f'{job}: done')
    print(f'  source/{job}.csv -> exports/{job}.csv, encoding utf-8, separator ","')
    print(f'  pages read: {pages}, rows written: {written}')
    if locked:
        print(f'  rows left out: {locked}, locked by the stock count')
    print(f'  log: logs/{job}.log')
    if not resume:
        following = JOBS[JOBS.index(job) + 1:]
        print(f'  next job: {following[0]}, batch number {batch(following[0])}' if following else '  last job of the night')


if __name__ == '__main__':
    main(sys.argv[1:])
