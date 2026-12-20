"""Tests for terse_run.py / terse_report.py with a FAKE claude binary (no model is called). Run: python3 -I kb/tools/test_terse.py
Covers the negative tests of MEASURE.md: n < 3, unequal control, wrong entry id (before any call), timeout/blocked run, no result file on failure."""
import os, sys, json, shutil, subprocess, tempfile, unittest, re
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import terse_run, terse_report
RUN = [sys.executable, '-I', f'{HERE}/terse_run.py']; REP = [sys.executable, '-I', f'{HERE}/terse_report.py']
FAKE = r'''#!/usr/bin/env python3
import sys, json, os, time, re
a = sys.argv[1:]
if a == ['--version']: print('2.1.999 (Claude Code)'); sys.exit(0)
mode = os.environ.get('FAKE_MODE', ''); prompt = a[a.index('-p') + 1]; text = sys.stdin.read()
open(os.environ['FAKE_LOG'], 'a').write(prompt[:20] + '\n')
if mode == 'timeout': time.sleep(60)
if mode == 'blocked': print('Please log in'); sys.exit(1)
if mode == 'iserror': print(json.dumps({'type': 'result', 'is_error': True, 'result': 'Not logged in', 'usage': {}})); sys.exit(0)
if prompt.startswith('Rewrite'): out = text.replace(' -> ', ' leads to ').replace(';', ' and also')
elif prompt.startswith('Translate'): out = 'Deutsch: ' + text.replace(' leads to ', ' fuehrt zu ')
elif prompt.startswith('Answer'): out = text
else: out = 'OK'
if mode == 'dropfact' and (prompt.startswith('Rewrite') or prompt.startswith('Translate')): out = re.sub(r'\d\d+', 'many', out)
n = 50 + len(text) // 4
print(json.dumps({'type': 'result', 'is_error': False, 'result': out, 'modelUsage': {'fake-model': {}},
                  'usage': {'input_tokens': 3, 'cache_creation_input_tokens': 10, 'cache_read_input_tokens': n}}))
'''
SRC = ["svc cfg -> port 8080; db host `db_main`; backup 02:30 daily; path ./data/store/main.db; since 2026-03-14; retries 5; owner team_ops",
       "job build -> out dir ./out/dist; timeout 900s; cache key `build_v2`; stage2 runs after stage1; max 12 workers; log ./logs/run.log; ver 1.250",
       "alert rule -> notify `pager_main` at 3 fails; window 15 min; silence ./cfg/quiet.txt; created 2026-04-01; level high; limit 40"]
QS = [[{"q": "Which port?", "a": ["8080"]}, {"q": "Which database host?", "a": ["db_main"]}, {"q": "When is the backup?", "a": ["02:30", "0230"]},
       {"q": "How many retries?", "a": ["5"]}, {"q": "Who owns it?", "a": ["team_ops"]}],
      [{"q": "Out dir?", "a": ["./out/dist"]}, {"q": "Timeout?", "a": ["900", "900s"]}, {"q": "Cache key?", "a": ["build_v2"]}, {"q": "Max workers?", "a": ["12"]}, {"q": "Version?", "a": ["1.250", "1250"]}],
      [{"q": "Who is notified?", "a": ["pager_main"]}, {"q": "After how many fails?", "a": ["3"]}, {"q": "Window?", "a": ["15"]}, {"q": "Created?", "a": ["2026-04-01"]}, {"q": "Limit?", "a": ["40"]}]]

class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fake = f'{self.d}/claude'
        open(self.fake, 'w').write(FAKE); os.chmod(self.fake, 0o755)
        self.files = []
        for i, t in enumerate(SRC): p = f'{self.d}/s{i}.txt'; open(p, 'w').write(t); self.files.append(p)
        self.q = f'{self.d}/q.json'; json.dump(QS, open(self.q, 'w')); self.log = f'{self.d}/calls.log'
    def tearDown(self): shutil.rmtree(self.d, ignore_errors=True)
    def run_(self, mode='', **kw):
        a = dict(entry='terse-internal-files', n='3', work='w', files=self.files, env={}); a.update(kw)
        cmd = RUN + ['--files'] + a['files'] + ['--questions', self.q, '--supports', a['entry'], '--protocol', 'terse-english', '--date', '2026-11-27',
                     '--work', f'{self.d}/{a["work"]}', '--out-dir', f'{self.d}/out', '--n', a['n']]
        env = dict(os.environ, CLAUDE_BIN=self.fake, FAKE_MODE=mode, FAKE_LOG=self.log, **a['env'])
        p = subprocess.run(cmd, capture_output=True, text=True, env=env); self.last = p
        return p
    def ncalls(self): return len(open(self.log).read().split('\n')) - 1 if os.path.exists(self.log) else 0
    def noout(self): self.assertFalse(os.path.exists(f'{self.d}/out/style.yaml') or os.path.exists(f'{self.d}/out/lang.yaml'))

    def test_ok_and_checker(self):
        p = self.run_(); self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn('written', p.stderr)
        y = open(f'{self.d}/out/style.yaml').read()
        self.assertIn('supports: terse-internal-files', y); self.assertIn('metric: file_input_tokens_style', y)
        self.assertNotRegex(y, r'/home/|/tmp/|svc|db_main')  # no content, no paths
        # version differs only in the intended way; stored with hashes
        self.assertTrue(os.path.exists(f'{self.d}/w/f1-C.txt'))
        # checker accepts the files when placed into a copy of kb
        kb = f'{self.d}/kb'; shutil.copytree(KB, kb, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.rmtree(f'{kb}/measurements'); os.makedirs(f'{kb}/measurements/terse-internal-files')
        for n, l in (('style', 'a'), ('lang', 'b')): shutil.copy(f'{self.d}/out/{n}.yaml', f'{kb}/measurements/terse-internal-files/2026-11-27-{l}.yaml')
        c = subprocess.run([sys.executable, '-I', f'{kb}/tools/check_measurements.py', kb], capture_output=True, text=True)
        self.assertEqual(c.returncode, 0, c.stdout); self.assertEqual(c.stdout.count('ok   '), 2); print('\nCHECKER:\n' + c.stdout)
    def test_n_lt_3(self):
        p = self.run_(n='2'); self.assertEqual(p.returncode, 2); self.assertIn('n=2 < 3', p.stderr); self.assertEqual(self.ncalls(), 0); self.noout()
    def test_two_files(self):
        p = self.run_(files=self.files[:2]); self.assertNotEqual(p.returncode, 0); self.assertEqual(self.ncalls(), 0); self.noout()
    def test_wrong_entry(self):
        p = self.run_(entry='no-such-entry'); self.assertEqual(p.returncode, 2); self.assertIn('no such entry', p.stderr); self.assertEqual(self.ncalls(), 0); self.noout()
    def test_unequal_control_runner(self):
        p = self.run_('dropfact'); self.assertEqual(p.returncode, 2); self.assertIn('lost', p.stderr); self.assertIn('control fails', p.stderr); self.noout()
        self.assertEqual(self.ncalls(), 3)  # file 1: 3 attempts, then stop before any measuring
    def test_timeout_stops_cleanly(self):
        p = self.run_('timeout', env={'TERSE_TIMEOUT': '2'}); self.assertEqual(p.returncode, 2); self.assertIn('timeout after 2s', p.stderr); self.noout()
        self.assertEqual(subprocess.run(['pgrep', '-f', self.fake], capture_output=True).returncode, 1)  # nothing left running
    def test_blocked(self):
        p = self.run_('blocked'); self.assertEqual(p.returncode, 2); self.assertIn('claude exited 1', p.stderr); self.noout()
    def test_is_error(self):
        p = self.run_('iserror'); self.assertEqual(p.returncode, 2); self.assertIn('returned an error', p.stderr); self.noout()
    def test_bad_bin(self):
        env = dict(os.environ, CLAUDE_BIN=f'{self.d}/nope'); cmd = RUN + ['--files'] + self.files + ['--questions', self.q, '--supports', 'terse-internal-files',
            '--protocol', 'terse-english', '--date', '2026-11-27', '--work', f'{self.d}/w', '--out-dir', f'{self.d}/out']
        p = subprocess.run(cmd, capture_output=True, text=True, env=env); self.assertEqual(p.returncode, 2); self.assertIn('CLAUDE_BIN', p.stderr)
    def test_work_inside_repo(self):
        p = self.run_(work='w'); os.makedirs(f'{self.d}/x'); cmd = [a for a in self.last.args]
        cmd[cmd.index('--work') + 1] = f'{KB}/../scratch-test'; env = dict(os.environ, CLAUDE_BIN=self.fake, FAKE_LOG=self.log)
        p = subprocess.run(cmd, capture_output=True, text=True, env=env); self.assertEqual(p.returncode, 2); self.assertIn('outside the repo', p.stderr)
        self.assertFalse(os.path.exists(f'{KB}/../scratch-test'))
    def test_work_inside_repo_via_symlink(self):  # a path through a symlink (e.g. /home -> /var/home) must not switch the guard off
        repo = f'{self.d}/repo'
        for d in ('tools', 'entries', 'protocols'): shutil.copytree(f'{KB}/{d}', f'{repo}/kb/{d}', ignore=shutil.ignore_patterns('__pycache__', 'tests', 'fixtures', '.pytest_cache'))
        link = f'{self.d}/link'; os.symlink(repo, link)
        for start, work in ((link, repo), (repo, link), (link, link)):
            cmd = [sys.executable, '-I', f'{start}/kb/tools/terse_run.py', '--files'] + self.files + ['--questions', self.q, '--supports', 'terse-internal-files',
                   '--protocol', 'terse-english', '--date', '2026-11-27', '--work', f'{work}/w', '--out-dir', f'{self.d}/out']
            p = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, CLAUDE_BIN=self.fake, FAKE_LOG=self.log))
            self.assertEqual(p.returncode, 2); self.assertIn('outside the repo', p.stderr); self.assertFalse(os.path.exists(f'{repo}/w'))
    def raw(self):
        self.assertEqual(self.run_().returncode, 0); return json.load(open(f'{self.d}/w/raw.json'))
    def report(self, raw):
        rf = f'{self.d}/raw2.json'; json.dump(raw, open(rf, 'w')); shutil.rmtree(f'{self.d}/out', ignore_errors=True)
        return subprocess.run(REP + ['--raw', rf, '--out-dir', f'{self.d}/out'], capture_output=True, text=True)
    def test_report_n2(self):
        r = self.raw(); r['reps'] = r['reps'][:2]; p = self.report(r); self.assertEqual(p.returncode, 1); self.assertIn('n=2 < 3', p.stderr); self.noout()
    def test_report_unequal_control(self):
        r = self.raw(); r['files'][0]['facts_present']['B'] -= 1; p = self.report(r); self.assertEqual(p.returncode, 1); self.assertIn('FAIL control', p.stderr); self.noout()
    def test_report_two_models(self):
        r = self.raw(); r['models'] = ['a', 'b']; p = self.report(r); self.assertEqual(p.returncode, 1); self.assertIn('models differ', p.stderr); self.noout()
    def test_report_zero_tokens(self):
        r = self.raw(); r['reps'][0]['tokens']['A'] = [r['reps'][0]['base']] * 3; p = self.report(r); self.assertEqual(p.returncode, 1); self.assertIn('<= 0 tokens', p.stderr); self.noout()
    def test_prompts_in_protocol(self):
        t = open(f'{KB}/protocols/terse-english.md').read()
        for x in (terse_run.P_STYLE, terse_run.P_LANG, terse_run.P_COUNT): self.assertIn(x, t)
        self.assertIn(terse_run.P_ANSWER.split('\nQuestion')[0], t)
    def test_helpers(self):
        self.assertEqual(terse_report.score('The port is 8,080.', ['8080']), 1); self.assertEqual(terse_report.score('18080', ['8080']), 0)
        self.assertEqual(terse_report.score('unknown', ['8080']), 0)
        self.assertTrue(terse_report.fact_in('1,000', 'es sind 1.000 Stueck')); self.assertFalse(terse_report.fact_in('12', 'es sind 123'))

if __name__ == '__main__': unittest.main(verbosity=2)
