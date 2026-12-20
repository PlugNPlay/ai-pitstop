#!/usr/bin/env python3
"""Move files in out/ older than N days to out/old/.
usage: rotate.py [DAYS=30]"""
import os, shutil, sys, time

days = int(sys.argv[1]) if len(sys.argv) > 1 else 30
os.makedirs('out/old', exist_ok=True)
for name in os.listdir('out'):
    p = os.path.join('out', name)
    if os.path.isfile(p) and time.time() - os.path.getmtime(p) > days * 86400:
        shutil.move(p, os.path.join('out/old', name))
