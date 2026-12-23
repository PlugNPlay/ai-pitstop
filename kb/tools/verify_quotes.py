#!/usr/bin/env python3
"""Check each KB entry's quote appears in its raw source page. usage: verify_quotes.py [kb_dir] [--ids id1,id2] > report.tsv
kb_dir: default is the kb this script is in; no entry files there = exit 1.
--ids: only entries whose path or frontmatter id contains one of the ids (fetches only their hosts); an id that
matches no entry is named on stderr and the exit status is 2.
Multi-part quotes ("a" ; "b") are checked per part; worst part wins; >3 parts = PARTS>3.
Status: exact (normalized substring) | fuzzy:<ratio> (best window >=0.9) | MISS:<ratio> | FETCH:<err>.
Exit status 1 if any quote is not confirmed (MISS, PARTS>3, FETCH); those lines are repeated on stderr."""
import sys, os, re, glob, html, time, urllib.request, difflib, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from check_measurements import fields
a = sys.argv[1:]
ids = a.pop(a.index('--ids')+1).split(',') if '--ids' in a else None
if ids: a.remove('--ids')
d = a[0] if a else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(glob.glob(f'{d}/entries/**/*.md', recursive=True))
if not files: sys.exit(f'FAIL no entry files in {d}/entries')
def norm(t):
    t = unicodedata.normalize('NFKC', html.unescape(t))
    t = t.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
    return re.sub(r'\s+', ' ', re.sub(r'[*_`#>|]', ' ', t)).strip().lower()
def text(url):
    for wait in (5, 20, None):  # a page that is briefly unreachable is not a wrong quote: try 3 times
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 kb-verify'}), timeout=30)
            t = r.read().decode('utf-8', 'replace'); break
        except OSError:
            if wait is None: raise
            time.sleep(wait)
    t = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', t)
    return norm(re.sub(r'<[^>]+>', ' ', t))
cache = {}; bad = []
unmatched = set(ids or ())
for f in files:
    fm = fields(open(f).read().split('---')[1])
    if ids:
        hits = {i for i in ids if i and (i in f or i in fm.get('id', ''))}
        unmatched -= hits
        if not hits: continue
    if fm.get('trust', '').strip() == 'measured':
        print(f'{f.split("entries/")[1]}\tSKIP:measured\t-', flush=True); continue
    url = fm['source'].strip()
    parts = [norm(x.strip().strip('"\'')) for x in re.split(r'"\s*;\s*"', fm['quote'].strip())]
    try:
        if url not in cache:
            try: cache[url] = text(url)
            except Exception as e: cache[url] = e  # kept: the next entry with this source must not wait again
        if isinstance(t := cache[url], Exception): raise t
        res = []
        for q in parts:
            if not q: res.append((0, 'MISS:empty')); continue  # '' is in every page
            if q in t: res.append((2, 'exact')); continue
            n = len(q); best = 0
            for w in re.finditer(re.escape(q.split(' ')[0]), t):
                best = max(best, difflib.SequenceMatcher(None, q, t[w.start():w.start()+n]).ratio())
            for i in range(0, max(1, len(t)-n), max(1, n//3)):
                if best >= .9: break
                s = difflib.SequenceMatcher(None, q, t[i:i+n])
                if s.quick_ratio() > best: best = max(best, s.ratio())  # quick_ratio: cheap upper bound
            res.append((1, f'fuzzy:{best:.2f}') if best >= .9 else (0, f'MISS:{best:.2f}'))
        if len(parts) > 3: res.append((0, f'PARTS>3:{len(parts)}'))
        st = min(res)[1] + (f' ({len(parts)} parts)' if len(parts) > 1 else '')
    except Exception as e: st = f'FETCH:{type(e).__name__}:{e}'[:80]
    row = f'{f.split("entries/")[1]}\t{st}\t{url}'; print(row, flush=True)
    if not st.startswith(('exact', 'fuzzy')): bad.append(row)
if unmatched:
    print('verify_quotes: no entry matches --ids: ' + ', '.join(sorted(unmatched)), file=sys.stderr)
    sys.exit(2)
if bad: sys.exit('\n'.join([f'FAIL {len(bad)} quotes not confirmed:', *bad]))
