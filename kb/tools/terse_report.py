#!/usr/bin/env python3
"""Report for protocol terse-english. Reads raw.json written by terse_run.py (never typed numbers) and writes two result files,
style.yaml (A terse English vs B normal English prose) and lang.yaml (B vs C normal German prose), into --out-dir,
ONLY if all checks pass; checks go to stderr. Stdlib only. Exit 1 if a check fails.
Also holds the shared helpers (facts, answer scoring) used by terse_run.py.
usage: python3 -I terse_report.py --raw RAW.json --out-dir DIR
Checks: n>=3 repetitions and >=3 files; one model; every fact of the original present in every version (control, counts equal across arms);
file adds >0 tokens; same question count in all arms. Warns: delta 0; delta not clearly larger than spread."""
import sys, os, re, json, argparse, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kb_rev import protocol_rev

def _digits(t): return re.sub(r'(?<=\d)[.,](?=\d)', '', t)  # 1,000 / 1.000 -> 1000
def facts_of(t):
    """Facts that must survive rewriting and translation: dates, text in backticks, paths, snake_case/camelCase/digit-letter identifiers, numbers of 2+ digits."""
    f = set(re.findall(r'\d{4}-\d{2}-\d{2}', t)) | set(x.strip() for x in re.findall(r'`([^`\n]+)`', t))
    # paths: rooted (~/, /, ./) or ending in a file extension; plain 'a/b' word pairs are style, not facts
    f |= set(re.findall(r'(?<![\w/.~-])(?:~|\.{1,2})?/[\w.-]*[\w-](?:/[\w.-]*[\w-])*', t)) | set(re.findall(r'\b[\w-]+(?:/[\w-]+)*\.[a-z]{2,4}\b', t))
    f |= set(re.findall(r'\b[A-Za-z]+(?:_[A-Za-z0-9]+)+\b|\b[a-z]+[A-Z][A-Za-z0-9]*\b|\b[A-Za-z]+\d[A-Za-z0-9]*\b', t))
    f |= set(re.findall(r'(?<![\w.])\d[\d.,]*\d(?![\w])', t))
    return sorted(x for x in f if x)
def fact_in(f, text):
    if re.fullmatch(r'\d[\d.,]*\d', f):
        return re.search(r'(?<!\d)' + re.escape(_digits(f)) + r'(?!\d)', _digits(text)) is not None
    return f in text
def norm_answer(s): return ' '.join(re.sub(r'[^0-9a-zäöüß]+', ' ', _digits(s.lower())).split())
def score(answer, keys):
    """1 if any answer key (normalized) occurs as whole words in the normalized answer, else 0. Scripted, no LLM judge."""
    a = ' ' + norm_answer(answer) + ' '
    return int(any(' ' + norm_answer(k) + ' ' in a for k in keys if norm_answer(k)))

def main():
    p = argparse.ArgumentParser(); p.add_argument('--raw', required=True); p.add_argument('--out-dir', required=True); o = p.parse_args()
    try: R = json.load(open(o.raw))
    except (OSError, ValueError) as e: print(f'FAIL raw data unreadable: {e}', file=sys.stderr); sys.exit(1)
    fail, warn = [], []
    rev = protocol_rev(KB, R.get('protocol', ''))
    if not rev: fail.append(f'protocol {R.get("protocol")}: file or one of its listed scripts missing')
    if not any(os.path.exists(f'{KB}/entries/{d}/{R.get("supports")}.md') for d in os.listdir(f'{KB}/entries')): fail.append(f'no such entry: {R.get("supports")}')
    reps, files = R.get('reps', []), R.get('files', [])
    if len(reps) < 3: fail.append(f'n={len(reps)} < 3 repetitions per arm')
    if len(files) < 3: fail.append(f'{len(files)} source files < 3')
    if len(R.get('models', [])) != 1: fail.append(f'models differ or unknown: {R.get("models")}')
    arms = ('A', 'B', 'C')
    try:
        for i, fl in enumerate(files):
            for k in arms:
                if fl['facts_present'][k] != fl['facts_total']: fail.append(f'control: file {i+1} version {k} has {fl["facts_present"][k]} of {fl["facts_total"]} facts')
        for r, rep in enumerate(reps):
            for k in arms:
                if len(rep['tokens'][k]) != len(files) or any(not isinstance(x, int) for x in rep['tokens'][k]): fail.append(f'repetition {r+1} arm {k}: token data incomplete')
        tok = {k: [sum(t - rep['base'] for t in rep['tokens'][k]) for rep in reps] for k in arms}
        cor = {k: [sum(rep['correct'][k]) for rep in reps] for k in arms}
        ctl = {k: [sum(fl['facts_present'][k] for fl in files)] * len(reps) for k in arms}
        chars = {k: sum(fl['chars'][k] for fl in files) for k in arms}
        qtot = sum(fl['questions'] for fl in files)
    except (KeyError, TypeError, IndexError): print('FAIL raw data incomplete or malformed', file=sys.stderr); sys.exit(1)
    for k in arms:
        if any(x <= 0 for x in tok[k]): fail.append(f'arm {k}: file adds <= 0 tokens in a repetition (baseline subtraction invalid)')
        if any(x > qtot for x in cor[k]): fail.append(f'arm {k}: more correct answers than questions')
    if len({sum(ctl[k][:1]) for k in arms}) != 1: fail.append('control differs between arms: ' + str({k: ctl[k][0] for k in arms}))
    pairs = (('style', 'A', 'B', 'A terse English (original)', 'B normal English prose, same content'),
             ('lang', 'B', 'C', 'B normal English prose', 'C normal German prose, same content'))
    outs = {}
    for name, a, b, la, lb in pairs:
        if fail: break
        delta = st.median(tok[b]) - st.median(tok[a]); spread = max(max(tok[k]) - min(tok[k]) for k in (a, b))
        if delta == 0: warn.append(f'{name}: delta is exactly 0: versions may be identical')
        elif abs(delta) <= 2 * spread: warn.append(f'{name}: delta {delta:+.0f} not clearly larger than within-arm spread {spread:.0f}: add repetitions')
        print(f'{name}: tokens added by files, median {b} - {a} = {delta:+.0f} ({100*delta/st.median(tok[a]):+.1f} % of {a}); '
              f'comprehension {a} {st.median(cor[a]):.0f}/{qtot}, {b} {st.median(cor[b]):.0f}/{qtot}', file=sys.stderr)
        L = lambda v, f='{:d}': '[' + ', '.join(f.format(x) for x in v) + ']'
        outs[name] = (f"""supports: {R['supports']}
protocol: {R['protocol']}
protocol_rev: {rev}
date: {R['date']}
tool_version: claude-code {R['tool_version']}
model: {R['models'][0]}
metric: file_input_tokens_{name}
setup: {len(files)} internal text files, {chars[a]} chars in arm {a}, {chars[b]} chars in arm {b}, {qtot} comprehension questions, pair {name}
driver_metric: source_chars
driver_unit: kchar
a_driver: {L([chars[a] / 1000] * len(reps), '{:.3f}')}
b_driver: {L([chars[b] / 1000] * len(reps), '{:.3f}')}
a_label: {la}
b_label: {lb}
a_runs: {L(tok[a])}
b_runs: {L(tok[b])}
control_metric: facts_preserved
a_control: {L(ctl[a])}
b_control: {L(ctl[b])}
comprehension_metric: correct_answers_of_questions_total
questions_total: {qtot}
a_comprehension: {L(cor[a])}
b_comprehension: {L(cor[b])}
a_version_sha256: [{', '.join(fl['sha256'][a][:12] for fl in files)}]
b_version_sha256: [{', '.join(fl['sha256'][b][:12] for fl in files)}]
note: tokens = total input tokens (input + cache creation + cache read) of one claude -p call with the file minus the same call without it, summed over files; comprehension scored by script
""")
    for x in fail: print('FAIL ' + x, file=sys.stderr)
    for x in warn: print('WARN ' + x, file=sys.stderr)
    if fail: print('nothing written', file=sys.stderr); sys.exit(1)
    os.makedirs(o.out_dir, exist_ok=True)
    for name, txt in outs.items():
        open(f'{o.out_dir}/{name}.yaml', 'w').write(txt); print(f'written {o.out_dir}/{name}.yaml', file=sys.stderr)

if __name__ == '__main__': main()
