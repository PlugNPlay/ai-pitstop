#!/usr/bin/env python3
"""Run protocol terse-english end to end: rewrite >=3 files (A terse English -> B normal English prose -> C normal German prose),
count input tokens per version, ask comprehension questions per version, then call terse_report.py. Stdlib only.
usage: CLAUDE_BIN=claude python3 -I terse_run.py --files F1 F2 F3 --questions Q.json --supports ID --protocol terse-english
         --date YYYY-MM-DD --work NEWDIR --out-dir DIR [--n 3] [--model haiku]
Needs: CLAUDE_BIN (path of the claude binary; default: `claude` from PATH), network for the real binary. Env TERSE_TIMEOUT = seconds per call (default 180).
Pre-checks run before the first model call. Any error, timeout or blocked call stops the run: nothing keeps running, no result file is written.
Versions and raw data stay in --work (outside the repo). Only counts, scores and hashes go into the result files."""
import sys, os, re, json, time, shutil, signal, hashlib, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE); REPO = os.path.realpath(os.path.dirname(KB))  # resolved like --work, else a symlinked path passes the guard
sys.path.insert(0, HERE)
from terse_report import norm_answer, score, facts_of, fact_in

# Fixed prompts (documented verbatim in kb/protocols/terse-english.md; changing one changes protocol_rev).
P_STYLE = ("Rewrite the text on stdin as normal, fully written English prose: complete sentences, articles, connecting words, "
           "no telegram style, no abbreviations. Keep the same content: do not add, drop or change any fact. "
           "Copy every number, date, file path, identifier, name and text in backticks exactly as written. "
           "Output only the rewritten text, no preface.")
P_LANG = ("Translate the text on stdin into normal, fully written German prose. Keep the same content: do not add, drop or change "
          "any fact. Copy every number, date, file path, identifier, name and text in backticks exactly as written (do not translate them). "
          "Output only the translated text, no preface.")
P_COUNT = "Reply only with: OK"
P_ANSWER = ("Answer the question using only the text on stdin. Answer in English, as short as possible (a word, number or short phrase), "
            "no explanation. If the text does not say, answer: unknown.\nQuestion: ")
MIN_Q = 5; ATTEMPTS = 3

class Fail(Exception): pass
def log(*a): print(*a, file=sys.stderr, flush=True)

class Claude:
    def __init__(self, binary, model, workdir, timeout):
        self.bin, self.model, self.cwd, self.timeout, self.calls, self.models = binary, model, workdir, timeout, 0, set()
    def __call__(self, prompt, stdin=''):
        cmd = [self.bin, '-p', prompt, '--model', self.model, '--output-format', 'json', '--no-session-persistence', '--strict-mcp-config', '--settings', '{"disableClaudeAiConnectors":true}', '--tools', '']
        self.calls += 1
        try: p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=self.cwd, start_new_session=True)
        except OSError as e: raise Fail(f'cannot start CLAUDE_BIN: {e.strerror}')
        try: out, err = p.communicate(stdin, timeout=self.timeout)
        except subprocess.TimeoutExpired:
            self._kill(p); raise Fail(f'timeout after {self.timeout}s in call {self.calls} (login, trust or update dialog may block: run claude by hand once, then rerun)')
        except BaseException:
            self._kill(p); raise
        if p.returncode != 0: raise Fail(f'claude exited {p.returncode} in call {self.calls}: {(err.strip() or out.strip())[:120]}')
        try: r = json.loads(out)
        except ValueError: raise Fail(f'call {self.calls}: output is not JSON (blocked or login needed?): {out.strip()[:80]!r}')
        if not isinstance(r, dict) or r.get('is_error') or not isinstance(r.get('usage'), dict) or not isinstance(r.get('result'), str):
            raise Fail(f'call {self.calls} returned an error or no usage data: {str(r.get("result", r))[:100] if isinstance(r, dict) else "?"}')
        u = r['usage']; self.models |= set((r.get('modelUsage') or {}).keys()) or {self.model}
        return r['result'], sum(int(u.get(k) or 0) for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
    @staticmethod
    def _kill(p):
        try: os.killpg(p.pid, signal.SIGKILL)
        except OSError: pass
        try: p.communicate(timeout=10)
        except Exception: pass

def sha(t): return hashlib.sha256(t.encode()).hexdigest()
def precheck(o):
    E = o.supports
    if not re.fullmatch(r'[a-z0-9-]+', E) or not any(os.path.exists(f'{KB}/entries/{d}/{E}.md') for d in os.listdir(f'{KB}/entries')):
        raise Fail(f"no such entry: '{E}' (file name in kb/entries/<provider>/)")
    if not os.path.isfile(f'{KB}/protocols/{o.protocol}.md'): raise Fail(f"no such protocol: '{o.protocol}' (file name in kb/protocols/)")
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', o.date): raise Fail('--date must be YYYY-MM-DD')
    if o.n < 3: raise Fail(f'n={o.n} < 3 (need n >= 3 repetitions per arm)')
    if len(o.files) < 3: raise Fail(f'{len(o.files)} source files < 3')
    texts = []
    for f in o.files:
        if not os.path.isfile(f): raise Fail(f'source file missing: {f}')
        t = open(f, encoding='utf-8').read()
        if not t.strip(): raise Fail(f'source file empty: {f}')
        if not facts_of(t): raise Fail(f'no facts (numbers, paths, identifiers, dates) found in {f}: control would be empty')
        texts.append(t)
    try: q = json.load(open(o.questions, encoding='utf-8'))
    except (OSError, ValueError) as e: raise Fail(f'--questions unreadable: {e}')
    if not isinstance(q, list) or len(q) != len(o.files): raise Fail('--questions must be a JSON list with one question list per source file, same order')
    for i, ql in enumerate(q):
        if not isinstance(ql, list) or len(ql) < MIN_Q: raise Fail(f'file {i+1}: fewer than {MIN_Q} questions')
        for x in ql:
            if not (isinstance(x, dict) and isinstance(x.get('q'), str) and isinstance(x.get('a'), list) and x['a'] and all(isinstance(k, str) and norm_answer(k) for k in x['a'])):
                raise Fail(f'file {i+1}: each question needs "q" (text) and "a" (non-empty list of answer keys)')
    binary = os.environ.get('CLAUDE_BIN') or shutil.which('claude')
    if not binary or not os.access(binary, os.X_OK): raise Fail('CLAUDE_BIN not set or not executable (and no `claude` in PATH)')
    w = os.path.realpath(o.work)
    if w == REPO or w.startswith(REPO + os.sep): raise Fail('--work must be outside the repo (versions are private data)')
    if os.path.exists(w) and os.listdir(w): raise Fail('--work must be a new or empty folder')
    if not o.out_dir: raise Fail('--out-dir missing')
    return texts, q, binary, w

def main():
    p = argparse.ArgumentParser(); A = p.add_argument
    A('--files', nargs='+', required=True); A('--questions', required=True); A('--supports', required=True); A('--protocol', required=True)
    A('--date', required=True); A('--work', required=True); A('--out-dir', required=True); A('--n', type=int, default=3); A('--model', default='haiku'); A('--gen-model', default='sonnet')
    o = p.parse_args()
    try: run(o)
    except Fail as e: log('FAIL ' + str(e)); log('nothing written'); sys.exit(2)
    except KeyboardInterrupt: log('FAIL interrupted'); log('nothing written'); sys.exit(130)

def run(o):
    texts, Q, binary, w = precheck(o)
    os.makedirs(w, exist_ok=True)
    cl = Claude(binary, o.model, w, int(os.environ.get('TERSE_TIMEOUT', '180')))
    gen = Claude(binary, o.gen_model, w, cl.timeout)  # writes versions B/C only; measured calls use cl (one model)
    ver = subprocess.run([binary, '--version'], capture_output=True, text=True, cwd=w, timeout=60)
    m = re.search(r'\d+\.\d+(?:\.\d+)?', ver.stdout) if ver.returncode == 0 else None
    if not m: raise Fail('`CLAUDE_BIN --version` gave no version number')
    vers = m.group(0)
    # 1. versions A (original), B (style), C (language); control: every fact of A must appear in B and C
    V = []; files = []
    for i, a in enumerate(texts):
        facts = facts_of(a); v = {'A': a}
        for key, prompt, src in (('B', P_STYLE, 'A'), ('C', P_LANG, 'B')):
            for att in range(1, ATTEMPTS + 1):
                log(f'file {i+1}: generate {key} (attempt {att})')
                fix = '' if att == 1 else ' Your previous attempt dropped these items; include each exactly as written: ' + ' | '.join(miss)
                txt, _ = gen(prompt + fix, v[src]); txt = txt.strip()
                miss = [f for f in facts if not fact_in(f, txt)]
                if txt and not miss: break
                log(f'  {len(miss)} of {len(facts)} facts missing: ' + ' | '.join(miss[:8]))
            else: raise Fail(f'file {i+1}: version {key} lost {len(miss)} of {len(facts)} facts in {ATTEMPTS} attempts (control fails); rerun or pick another file')
            v[key] = txt
        V.append(v)
        for k, t in v.items(): open(f'{w}/f{i+1}-{k}.txt', 'w', encoding='utf-8').write(t)
        files.append({'facts_total': len(facts), 'facts_present': {k: sum(fact_in(f, t) for f in facts) for k, t in v.items()},
                      'chars': {k: len(t) for k, t in v.items()}, 'sha256': {k: sha(t) for k, t in v.items()}, 'questions': len(Q[i])})
    # 2. repetitions: tokens (with file minus without) and comprehension, order of versions rotated per repetition
    reps = []; arms = ['A', 'B', 'C']
    for r in range(o.n):
        order = arms[r % 3:] + arms[:r % 3]
        log(f'repetition {r+1}/{o.n}')
        _, base = cl(P_COUNT, '')
        rep = {'base': base, 'tokens': {k: [None] * len(V) for k in arms}, 'correct': {k: [0] * len(V) for k in arms}}
        for i, v in enumerate(V):
            for k in order:
                rep['tokens'][k][i] = cl(P_COUNT, v[k])[1]
                for x in Q[i]:
                    ans, _ = cl(P_ANSWER + x['q'], v[k]); rep['correct'][k][i] += score(ans, x['a'])
        reps.append(rep)
    raw = {'protocol': o.protocol, 'supports': o.supports, 'date': o.date, 'model': o.model, 'models': sorted(cl.models), 'gen_model': sorted(gen.models), 'tool_version': vers,
           'n': o.n, 'files': files, 'reps': reps, 'calls': cl.calls + gen.calls}
    rawf = f'{w}/raw.json'; json.dump(raw, open(rawf, 'w'), indent=1)
    log(f'{cl.calls} calls done; raw data: {rawf}')
    rc = subprocess.run([sys.executable, '-I', f'{HERE}/terse_report.py', '--raw', rawf, '--out-dir', o.out_dir]).returncode
    if rc: raise Fail('report checks failed (see FAIL lines above)')

if __name__ == '__main__': main()
