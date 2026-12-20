"""Spec of one new runner pre-check of registry_ab_run.py: "fixture changed" (written first, RED until the code agent
implements it; the code agent must not edit this file).
Rule: before the first model call the runner hashes the whole fixture folder (kb/protocols/fixtures/<protocol>/, the same
tree hash the report uses: first 12 hex chars) and compares it with `fixture_sha256: <12 hex>` in kb/protocols/<protocol>.md.
Mismatch, or no pinned value at all: exit 2 (pre-check status), stderr line `FAIL fixture changed: ...` that names both the
found and the pinned hash, then `nothing written`; zero claude calls, nothing created in --work, no report, no temp copy.
Same source as the report's check (the protocol text), same wording. A fake claude counts calls (see test_registry_ab_run.py)."""
import re
import pytest
from regab_helpers import FIX, PROTO, indep_tree_sha256, pinned_fixture_hash
from test_registry_ab_run import W, pytestmark  # noqa: F401 (pytestmark: skip without the jail tools)

KB_FIX = lambda w: w.kb / 'protocols' / 'fixtures' / PROTO


def append(path, data=b'\n'):
    with open(path, 'ab') as f:
        f.write(data)


def assert_stopped_before_any_call(w, p):
    assert p.returncode == 2, (p.returncode, p.stderr)
    assert w.calls() == [], 'claude must not be called'
    assert w.report_argv() is None and not w.out.exists()
    assert not w.work.exists() or not list(w.work.iterdir()), 'nothing may be created in --work'
    assert w.leftovers() == []
    assert p.stderr.strip().splitlines()[-1] == 'nothing written'


CHANGES = {
    'project-file': lambda f: append(f / 'project' / 'data' / 'stock.json'),
    'project-new-file': lambda f: (f / 'project' / 'extra.txt').write_text('x'),
    'project-file-deleted': lambda f: (f / 'project' / 'data' / 'stock.json').unlink(),
    'project-claude-md': lambda f: append(f / 'project' / 'CLAUDE.md', b'dirty line\n'),
    'registry': lambda f: append(f / 'registry' / 'SCRIPTS.md'),
    'pointer': lambda f: append(f / 'registry' / 'pointer.md', b' '),
    'tasks-json': lambda f: append(f / 'tasks.json'),
    'expected': lambda f: append(f / 'expected' / 'orders-all.csv'),
}


@pytest.mark.parametrize('what', sorted(CHANGES))
def test_changed_fixture_stops_runner_before_first_call(tmp_path, what):
    w = W(tmp_path)
    CHANGES[what](KB_FIX(w))
    found = indep_tree_sha256(KB_FIX(w))[:12]
    assert found != pinned_fixture_hash()
    p = w.run()
    assert_stopped_before_any_call(w, p)
    fail = [l for l in p.stderr.splitlines() if l.startswith('FAIL') and 'fixture changed' in l]
    assert fail, p.stderr
    assert found in fail[0] and pinned_fixture_hash() in fail[0] and 'fixture_sha256' in fail[0], fail[0]


def test_changed_fixture_stops_even_with_other_options(tmp_path):
    w = W(tmp_path)
    append(KB_FIX(w) / 'project' / 'data' / 'stock.json')
    p = w.run('--model', 'sonnet', '--setup', 's', '--note', 'n', n='5')
    assert_stopped_before_any_call(w, p)
    assert 'fixture changed' in p.stderr


def test_fixture_not_pinned_in_protocol_stops_runner(tmp_path):
    w = W(tmp_path)
    proto = w.kb / 'protocols' / f'{PROTO}.md'
    proto.write_text(re.sub(r'fixture_sha256: [0-9a-f]{12}', 'fixture_sha256: none', proto.read_text()))
    p = w.run()
    assert_stopped_before_any_call(w, p)
    assert 'FAIL fixture changed' in p.stderr and indep_tree_sha256(FIX)[:12] in p.stderr


def test_wrong_pinned_value_stops_runner(tmp_path):
    w = W(tmp_path)
    proto = w.kb / 'protocols' / f'{PROTO}.md'
    proto.write_text(proto.read_text().replace(pinned_fixture_hash(), '0' * 12))
    p = w.run()
    assert_stopped_before_any_call(w, p)
    assert '000000000000' in p.stderr and indep_tree_sha256(FIX)[:12] in p.stderr


def test_pinned_value_is_read_from_the_protocol_not_hardcoded(tmp_path):
    """A fixture edit together with the matching pin (a protocol edit, as the protocol demands) is accepted."""
    w = W(tmp_path)
    append(KB_FIX(w) / 'project' / 'data' / 'stock.json')
    new = indep_tree_sha256(KB_FIX(w))[:12]
    proto = w.kb / 'protocols' / f'{PROTO}.md'
    proto.write_text(proto.read_text().replace(pinned_fixture_hash(), new))
    p = w.run()
    assert 'fixture changed' not in p.stderr
    assert p.returncode == 0, p.stderr
    assert len(w.calls()) == 12


def test_unchanged_fixture_is_not_blocked(tmp_path):
    """Guard (passes before and after): the pre-check must not fire on an untouched fixture, nor on .pyc/__pycache__
    leftovers, which the tree hash skips."""
    w = W(tmp_path)
    cache = KB_FIX(w) / 'project' / 'lib' / '__pycache__'
    cache.mkdir(parents=True, exist_ok=True); (cache / 'x.cpython-311.pyc').write_bytes(b'junk')
    (KB_FIX(w) / 'project' / 'lib' / 'y.pyc').write_bytes(b'junk')
    p = w.run()
    assert p.returncode == 0, p.stderr
    assert 'fixture changed' not in p.stderr and len(w.calls()) == 12


def test_other_precheck_failures_keep_their_message(tmp_path):
    """Guard: a missing entry is still reported as such (exit 2), fixture check or not."""
    w = W(tmp_path)
    p = w.run(argv=w.argv(supports='nosuch'))
    assert p.returncode == 2 and "no such entry: 'nosuch'" in p.stderr and w.calls() == []
