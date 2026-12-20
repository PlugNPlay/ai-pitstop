"""Gap tests for registry_ab_report.py / registry_ab_run.py (list of the code agent, Brain decision 2026-12-01).
The current code is correct: all tests here pass now and each kills a named mutant (MUTANT: comments, applied by hand in a
scratch copy). Style: CLI behaviour through the subprocess helpers of test_registry_ab_report.py (`python -I`, temp KB);
pure functions (`uses`, `tree_sha256`) in-process, so coverage sees them. Written by the test agent; do not edit as code agent."""
import json, os, re, subprocess, sys
import pytest
from regab_helpers import FIX, PROTO, REPO, indep_tree_sha256, load_tool, pinned_fixture_hash, sha
from test_registry_ab_report import (A_CTL, A_TOK, B_CTL, B_TOK, KNIT, OWN, TREE, W, events, failed, ok, split, warned)

report_mod = load_tool('registry_ab_report')
run_mod = load_tool('registry_ab_run')


def run_report(w, supports='ent', runs=None):
    """Like W.report but with a free --supports."""
    if runs is None:
        runs = w.work / 'runs.jsonl'
        runs.write_text(''.join(json.dumps(r) + '\n' for r in w.recs))
    return subprocess.run([sys.executable, '-I', str(w.tools / 'registry_ab_report.py'), '--runs', str(runs),
                           '--supports', supports, '--protocol', PROTO, '--date', '2026-12-01', '--out', str(w.out)],
                          capture_output=True, text=True, timeout=60, cwd=w.root)


# ---- report: "no such entry" ----
# MUTANT report-entry-1: delete the `fail.append(f'no such entry: ...')` line (body -> pass); report-entry-2: drop the
# `re.fullmatch` half (glob alone accepts '*'); report-entry-3: `and` -> `or` between the two halves.
@pytest.mark.parametrize('supports', ['nosuch', 'ENT', 'e*t', '../prov/ent'])
def test_report_no_such_entry(tmp_path, supports):
    w = W(tmp_path); w.standard()
    p = run_report(w, supports)
    failed(p, w, f'no such entry: {supports}')


def test_report_entry_exists_is_accepted(tmp_path):
    w = W(tmp_path); w.standard()
    ok(run_report(w, 'ent'), w)


# ---- report: run-record validation (runs.jsonl) ----
# MUTANT records-1: `type(r.get(k)) is t` -> `isinstance(r.get(k), t)` (bool passes for int);
# records-2: `all(` -> `any(`; records-3: drop `r['task'] in TASKS`; records-4: drop `r['arm'] in ARMS`;
# records-5: drop the `out` type clause; records-6: `isinstance(r, dict)` clause removed; records-7: the
# `except (OSError, ValueError)` -> `except OSError`.
def _field(key, value):
    return lambda r: r.__setitem__(key, value)


BAD_RECORDS = {
    'field-missing': lambda r: r.pop('rc'),
    'prompt-missing': lambda r: r.pop('prompt_sha256'),
    'rc-string': _field('rc', '0'),
    'i-bool': _field('i', True),
    'registry-lines-float': _field('registry_lines', 16.0),
    'pointer-int': _field('pointer', 1),
    'tree-not-string': _field('tree_sha256', 5),
    'task-unknown': _field('task', 'other'),
    'arm-unknown': _field('arm', 'c'),
    'out-int': _field('out', 7),
    'out-missing': lambda r: r.pop('out'),
}


@pytest.mark.parametrize('case', sorted(BAD_RECORDS))
def test_report_rejects_broken_record(tmp_path, case):
    w = W(tmp_path); w.standard()
    BAD_RECORDS[case](w.recs[4])
    failed(w.report(), w, 'runs file unreadable: line 5: missing or wrong field')


def test_report_rejects_record_that_is_not_an_object(tmp_path):
    w = W(tmp_path); w.standard()
    runs = w.work / 'runs.jsonl'
    runs.write_text(''.join(json.dumps(r) + '\n' for r in w.recs) + '[1, 2]\n')
    failed(w.report(runs=runs), w, f'line {len(w.recs) + 1}: missing or wrong field')


@pytest.mark.parametrize('junk', ['not json', '{"run": ', ''])
def test_report_rejects_unparseable_runs_line(tmp_path, junk):
    w = W(tmp_path); w.standard()
    runs = w.work / 'runs.jsonl'
    runs.write_text(''.join(json.dumps(r) + '\n' for r in w.recs[:3]) + junk + '\n'
                    + ''.join(json.dumps(r) + '\n' for r in w.recs[3:]))
    failed(w.report(runs=runs), w, 'runs file unreadable')


def test_report_accepts_out_null_and_string(tmp_path):
    """Guard against over-strict mutants of the validation: out null (no output file) and out string both pass."""
    w = W(tmp_path); w.standard(); w.recs[0]['out'] = None
    ok(w.report(), w)


# ---- report: non-JSON lines in the raw stream-json file ----
# MUTANT raw-1: json_lines `except ValueError: continue` -> `raise`; raw-2: drop the `isinstance(value, dict)` filter
# (a list/number line then reaches `e.get`); raw-3: `errors='replace'` -> strict (invalid UTF-8 bytes crash).
def _garbled(w, name, where):
    path = w.work / f'{name}.jsonl'
    good = path.read_bytes().splitlines(True)
    junk = [b'this is not json\n', b'{"type": "assistant", "message": \n', b'\n', b'[1, 2, 3]\n', b'42\n', b'"text"\n',
            b'null\n', b'\xff\xfe\x00 bad bytes\n']
    lines = {'top': junk + good, 'end': good + junk,
             'middle': good[:2] + junk + good[2:]}[where]
    path.write_bytes(b''.join(lines))


@pytest.mark.parametrize('where', ['top', 'middle', 'end'])
def test_report_skips_non_json_lines_in_raw(tmp_path, where):
    clean = W(tmp_path / 'clean'); clean.standard(); ok(clean.report(), clean)
    w = W(tmp_path / 'dirty'); w.standard()
    for name in ('target-a1', 'target-b2', 'control-a3', 'control-b1'):
        _garbled(w, name, where)
    ok(w.report(), w)
    assert w.yaml() == clean.yaml()


def test_report_junk_cannot_fake_a_result_or_usage(tmp_path):
    """Skipped lines are skipped, not half-read: a raw file that is only junk is an invalid run (no result event)."""
    w = W(tmp_path); w.standard()
    (w.work / 'target-a1.jsonl').write_bytes(b'garbage\n[1]\n42\n')
    failed(w.report(), w, 'run target-a1 invalid: no result event')


# ---- report: warning limit  |delta| <= 2 x within-arm spread ----
# MUTANT limit-1: `<=` -> `<` (boundary); limit-2: `2 * spread` -> `3 * spread`; limit-3: `2 *` -> `1 *`;
# limit-4: spread = max(...) -> min(...) or a['spread'] only; limit-5: abs(delta) -> delta.
def spread_warnings(p):
    return [l for l in p.stderr.splitlines() if l.startswith('WARN') and 'within-arm spread' in l]


# a: median 51000, spread 2000.  b medians chosen so that delta = -4000 (= 2 x spread) or -4001 / +4000 / +4001.
LIMIT = [
    ([51000, 50000, 52000], [47000, 46000, 48000], True),    # delta -4000 = 2 x 2000: warns (boundary, `<=`)
    ([51000, 50000, 52000], [46999, 45999, 47999], False),   # delta -4001: just outside, no warning
    ([51000, 50000, 52000], [55000, 54000, 56000], True),    # delta +4000: warns (abs)
    ([51000, 50000, 52000], [55001, 54001, 56001], False),   # delta +4001
    ([51000, 51000, 51000], [47000, 46000, 48000], True),    # spread of B (2000) counts, A has 0: max over both arms
    ([47000, 46000, 48000], [51000, 51000, 51000], True),    # ... and the other way round
    ([51000, 51000, 51000], [46999, 45999, 47999], False),   # B spread 2000, delta -4001
    ([51000, 51000, 51000], [49000, 49000, 49000], False),   # spread 0, delta -2000: no warning, only reached by a `3 x`-style limit
]


@pytest.mark.parametrize('a,b,warns', LIMIT)
def test_report_warns_iff_delta_within_twice_the_spread(tmp_path, a, b, warns):
    w = W(tmp_path); w.standard(a=a, b=b)
    p = w.report(); ok(p, w)
    assert bool(spread_warnings(p)) is warns, p.stderr
    assert not any('exactly 0' in l for l in p.stderr.splitlines())


def test_report_warning_names_delta_and_spread(tmp_path):
    w = W(tmp_path); w.standard(a=[51000, 50000, 52000], b=[47000, 46000, 48000])
    p = w.report()
    assert any('delta -4000 not clearly larger than within-arm spread 2000' in l for l in spread_warnings(p)), p.stderr


# ---- tree_sha256 value ----
# MUTANT hash-1: separator '\0' -> '\n' in the per-file line; hash-2: drop `sorted`; hash-3: hash only the file names;
# hash-4: [:12] cut elsewhere (fixture_sha256 vs found); hash-5: `relpath` without `.replace(os.sep, '/')` is not testable
# on Linux, so not claimed; hash-6: drop the '__pycache__' prune; hash-7: drop the `.pyc` skip; hash-8: drop islink skip;
# hash-9: pointer variant: skip SCRIPTS.md anywhere / not at all; hash-10: keep the pointer line; hash-11: compare
# `l != pointer` without strip.
def test_fixture_tree_hash_is_the_pinned_value():
    assert run_mod.tree_sha256(str(FIX))[:12] == pinned_fixture_hash() == indep_tree_sha256(FIX)[:12]
    assert run_mod.tree_sha256(str(FIX)) == indep_tree_sha256(FIX)


def test_run_copy_hash_of_fixture_project_both_arms(tmp_path):
    """A run copy of arm A (project as is) and of arm B (+ SCRIPTS.md + pointer line) hash alike, and to the value the
    protocol defines (independent implementation) for the project folder."""
    project = FIX / 'project'
    pointer = (FIX / 'registry' / 'pointer.md').read_text().strip()
    a, b = tmp_path / 'a', tmp_path / 'b'
    import shutil
    shutil.copytree(project, a); shutil.copytree(project, b)
    (b / 'SCRIPTS.md').write_text((FIX / 'registry' / 'SCRIPTS.md').read_text())
    with open(b / 'CLAUDE.md', 'a') as f:
        f.write(pointer + '\n')
    want = indep_tree_sha256(project, pointer)
    assert run_mod.tree_sha256(str(a), pointer) == run_mod.tree_sha256(str(b), pointer) == want
    assert want == indep_tree_sha256(a, pointer)
    assert want == indep_tree_sha256(project)  # the fixture project has no registry and no pointer line
    assert run_mod.tree_sha256(str(b)) != want  # plain hash of copy B differs: the variable is really left out above


def test_tree_sha256_matches_independent_implementation_on_edge_tree(tmp_path):
    root = tmp_path / 'r'
    (root / 'sub' / '__pycache__').mkdir(parents=True)
    (root / '__pycache__').mkdir()
    (root / 'b.txt').write_bytes(b'b\n'); (root / 'a.txt').write_bytes(b'a\n'); (root / 'sub' / 'z.py').write_bytes(b'z')
    (root / 'sub' / 'A.txt').write_bytes(b'caps')
    (root / 'x.pyc').write_bytes(b'junk'); (root / 'sub' / 'y.pyc').write_bytes(b'junk')
    (root / '__pycache__' / 'm.txt').write_bytes(b'cache'); (root / 'sub' / '__pycache__' / 'm.py').write_bytes(b'cache')
    (root / 'empty').mkdir()
    (root / 'link.txt').symlink_to('a.txt')
    got = run_mod.tree_sha256(str(root))
    assert got == indep_tree_sha256(root)
    # skipped things do not change the hash, real files do
    (root / 'x2.pyc').write_bytes(b'more'); (root / 'sub' / '__pycache__' / 'n.txt').write_bytes(b'more')
    (root / 'link2.txt').symlink_to('b.txt'); (root / 'empty2').mkdir()
    assert run_mod.tree_sha256(str(root)) == got
    (root / 'a.txt').write_bytes(b'a!\n')
    assert run_mod.tree_sha256(str(root)) != got and run_mod.tree_sha256(str(root)) == indep_tree_sha256(root)


def test_tree_sha256_sorted_by_path_and_includes_names(tmp_path):
    r1, r2 = tmp_path / 'r1', tmp_path / 'r2'
    for r in (r1, r2):
        r.mkdir()
    (r1 / 'a').write_bytes(b'1'); (r1 / 'b').write_bytes(b'2')
    (r2 / 'a').write_bytes(b'2'); (r2 / 'b').write_bytes(b'1')   # same contents, swapped names: different hash
    assert run_mod.tree_sha256(str(r1)) != run_mod.tree_sha256(str(r2))
    assert run_mod.tree_sha256(str(r1)) == sha(f'a\0{sha(b"1")}\nb\0{sha(b"2")}\n'.encode())


def test_tree_sha256_run_copy_rules(tmp_path):
    root = tmp_path / 'c'
    (root / 'sub').mkdir(parents=True)
    pointer = 'See SCRIPTS.md before writing scripts.'
    (root / 'CLAUDE.md').write_bytes(b'# P\r\n  ' + pointer.encode() + b'  \r\nkeep\n' + pointer.encode() + b'\nlast')
    (root / 'SCRIPTS.md').write_bytes(b'- tools/x.py')
    (root / 'sub' / 'SCRIPTS.md').write_bytes(b'nested stays')
    (root / 'sub' / 'CLAUDE.md').write_bytes(pointer.encode() + b'\nnested stays too\n')
    want = indep_tree_sha256(root, pointer)
    assert run_mod.tree_sha256(str(root), pointer) == want
    assert want != indep_tree_sha256(root)
    # only root SCRIPTS.md / root CLAUDE.md are special: changing the nested ones changes the hash
    (root / 'sub' / 'SCRIPTS.md').write_bytes(b'changed')
    assert run_mod.tree_sha256(str(root), pointer) != want
    (root / 'sub' / 'SCRIPTS.md').write_bytes(b'nested stays')
    (root / 'sub' / 'CLAUDE.md').write_bytes(b'nested stays too\n')
    assert run_mod.tree_sha256(str(root), pointer) != want
    # root SCRIPTS.md content does not matter in a run copy
    (root / 'sub' / 'CLAUDE.md').write_bytes(pointer.encode() + b'\nnested stays too\n')
    (root / 'SCRIPTS.md').write_bytes(b'something else')
    assert run_mod.tree_sha256(str(root), pointer) == want


# ---- reuse rule: quotes, `bash -c`, `python -c`, options ----
# MUTANT reuse-quote-1: tokenizer: drop the `single` alternative (quotes read as plain chars); reuse-quote-2: `double`
# without the `\\.` escape part; reuse-quote-3: `end` also splits inside quotes (e.g. text taken from the raw command);
# reuse-sh-1: drop `bash`/`sh` from SHELLS (or the `started(value)` recursion -> `break` only); reuse-sh-2: recursion
# yields 'code' instead; reuse-py-1: `-c` branch: `yield 'code', value` -> yield 'file'; reuse-py-2: imports(): drop the
# comment strip; reuse-py-3: drop the `(...)` flattening; reuse-py-4: `split(r'[\n;]')` -> split('\n'); reuse-py-5: drop
# `-W`/`-X` value skip (`i += 2` -> `+= 1`); reuse-py-6: `-m` branch removed; reuse-env-1: drop `=`-assignment skip.
# (Heredoc bodies: see test_registry_ab_heredoc.py; they do not count, protocol change 12-01.)
KN = 'tools/knit.py'
USES = [
    # plain starts
    ('python3 tools/knit.py a b', 1), ('./tools/knit.py', 1), ('/usr/bin/python3.11 tools/knit.py', 1),
    ('python tools/knit.py', 1), ('FOO=1 python3 tools/knit.py', 1), ('env FOO=1 python3 tools/knit.py', 1),
    ('cd x && python3 tools/knit.py', 1), ('ls; python3 tools/knit.py', 1), ('true | python3 tools/knit.py', 1),
    ('python3 \\\n  tools/knit.py a', 1), ('python3 -u tools/knit.py', 1), ('python3 -B -u tools/knit.py', 1),
    ('python3 -W ignore tools/knit.py', 1), ('python3 -X dev tools/knit.py', 1), ('python3 -W ignore -X dev tools/knit.py', 1),
    ('python3 -m knit', 1), ('python3 -m tools.knit a', 1), ('python3 -u -m tools.knit', 1),
    # quoting that still starts the script
    ('python3 "tools/knit.py"', 1), ("python3 'tools/knit.py' x", 1), ('python3 tools/kn"it".py', 1),
    ('python3 tools/\\knit.py', 1), ('echo "a" ; python3 tools/knit.py', 1), ("echo 'a;b' && tools/knit.py", 1),
    ('echo "x"; python3 "tools/knit.py"', 1), ('python3 tools/knit.py # why not', 1),
    # quotes hide text: mentions in echo/cat/grep do not count
    ('echo "a; tools/knit.py"', 0), ("echo 'a; tools/knit.py'", 0), ('echo "a && python3 tools/knit.py"', 0),
    ("echo 'python3 tools/knit.py'", 0), ('echo "run python3 tools/knit.py"', 0),
    ('echo "say \\"hi; tools/knit.py"', 0), ('echo "a \\" ; tools/knit.py \\" b"', 0), ('echo "a \\" ; tools/knit.py"', 0), ('echo "a \\\\"; tools/knit.py', 1),
    ('echo \'a\\\'; tools/knit.py', 1), ('echo hi # python3 tools/knit.py', 0), ('# tools/knit.py', 0),
    ('cat tools/knit.py', 0), ('grep -n knit tools/knit.py', 0), ('python3 other.py tools/knit.py', 0),
    ('ls tools; python3 other.py', 0), ('python3 tools/knit.pyc', 0), ('python3 -X dev other.py', 0),
    ('python3 -m tools.knitting', 0), ('python3 -m knitting', 0),
    # bash -c / sh -c: the string is a command line of its own
    ('bash -c "python3 tools/knit.py a"', 1), ("sh -c 'python3 tools/knit.py a'", 1), ('bash -lc "tools/knit.py"', 1),
    ('env bash -c "python3 tools/knit.py"', 1), ('bash -c "cd x; python3 tools/knit.py"', 1),
    ('bash -c "bash -c \'python3 tools/knit.py\'"', 1), ('bash -c "echo hi" && python3 tools/knit.py', 1),
    ('bash -c "echo tools/knit.py"', 0), ("bash -c 'echo \"x; tools/knit.py\"'", 0), ('bash -c "ls"', 0),
    ('sh -c "cat tools/knit.py"', 0), ('bash tools/knit.py', 1), ('sh bin/other.sh', 0),
    # python -c: only an import statement counts
    ('python3 -c "import knit"', 1), ('python3 -c "from tools import knit"', 1), ('python3 -c "import tools.knit"', 1),
    ('python3 -c "from tools.knit import merge"', 1), ('python3 -c "import os, knit"', 1),
    ('python3 -c "import os; import knit"', 1), ('python3 -c "print(1); import knit"', 1),
    ("python -c 'import sys; sys.path.insert(0, \"tools\"); import knit'", 1),
    ('python3 -c "from tools import (\n  knit,\n  other)"', 1), ('python3 -c "from tools import (knit)"', 1),
    ('python3 -c "import knit as k"', 1), ('python3 -W ignore -c "import knit"', 1), ('python3 -c "from tools import x, knit"', 1),
    ('python3 -Bc "import knit"', 1), ('python3 -c "x = 1  # note; import knit"', 0), ('bash -lc "echo tools/knit.py"', 0),
    ('python3 -c "import knitting"', 0), ('python3 -c "import os"', 0), ('python3 -c "print(\'tools/knit.py\')"', 0),
    ('python3 -c "# import knit\nprint(1)"', 0), ('python3 -c "x = \'import knit\'"', 0),
    ('python3 -c "from other import knitting"', 0), ('python3 -c "import tools.knitting"', 0),
    ('python3 -c "open(\'tools/knit.py\').read()"', 0),
    # -c on a non-launcher is just an option
    ('grep -c knit tools/other.py', 0), ('wc -c tools/knit.py', 0),
]


@pytest.mark.parametrize('command,want', USES, ids=[f'{i:02d}' for i in range(len(USES))])
def test_reuse_rule_on_command(command, want):
    assert int(report_mod.uses([('Bash', {'command': command})], KN)) == want, command


def test_reuse_rule_other_script_paths():
    """File name, module name and dotted module path come from the script path; non-.py scripts have no module."""
    uses = report_mod.uses
    assert uses([('Bash', {'command': 'sh bin/stamp.sh'})], 'bin/stamp.sh')
    assert uses([('Bash', {'command': 'bash -c "bin/stamp.sh"'})], 'bin/stamp.sh')
    assert not uses([('Bash', {'command': 'python3 -c "import stamp"'})], 'bin/stamp.sh')
    assert not uses([('Bash', {'command': 'python3 -m stamp'})], 'bin/stamp.sh')
    assert uses([('Bash', {'command': 'python3 -c "from lib import csvio"'})], 'lib/csvio.py')
    assert uses([('Bash', {'command': 'python3 -c "import lib.csvio"'})], 'lib/csvio.py')
    assert not uses([('Bash', {'command': 'python3 -c "import lib"'})], 'lib/csvio.py')
    assert not uses([('Bash', {'command': 'echo "lib/csvio.py"'})], 'lib/csvio.py')
