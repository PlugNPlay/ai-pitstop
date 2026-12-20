#!/usr/bin/env python3
"""Format integer cents as a decimal amount, e.g. 1250 -> 12.50. Reads numbers from arguments or stdin.
usage: fmt_money.py [CENTS ...]"""
import sys


def fmt(cents):
    return f'{int(cents) // 100}.{int(cents) % 100:02d}'


if __name__ == '__main__':
    for v in sys.argv[1:] or sys.stdin.read().split():
        print(fmt(v))
