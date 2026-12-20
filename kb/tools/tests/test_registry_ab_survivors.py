"""Tests for the mutation survivors of the registry-gaps change (round 2, 12-02): heredoc skipping (`without_heredocs` and its
use in `uses`, registry_ab_report.py) and `fixture_problem` (registry_ab_run.py, used by runner pre-check and report).
Expected behaviour = bash heredoc semantics (bash manual, "Here Documents") + protocol script-registry-ab (reuse rule:
heredoc bodies are data). Not derived from the code. A test that is red here is a code bug, not a weak test."""
import json, re, subprocess, sys
import pytest
from regab_helpers import PROTO, indep_tree_sha256, load_tool, pinned_fixture_hash
from test_registry_ab_report import W, failed, ok

report_mod = load_tool('registry_ab_report')
run_mod = load_tool('registry_ab_run')
uses, without_heredocs = report_mod.uses, report_mod.without_heredocs
KN = 'tools/knit.py'
CALL = 'python3 tools/knit.py a'


def reuse(command):
    return uses([('Bash', {'command': command})], KN)


# ---- delimiter forms: the body is data, so a script named in it is no reuse; the call after the closing line is ----
# (body, closing line, how the delimiter is written). bash: whitespace after `<<` is allowed; `\WORD` and 'WORD' and "WORD"
# all quote the delimiter; the word may start with `_`; an empty quoted word '' is a valid delimiter closed by an empty line.
FORMS = {
    'space-after-operator': ('<< EOF', 'EOF'),
    'tab-after-operator': ('<<\tEOF', 'EOF'),
    'several-spaces-after-operator': ('<<   EOF', 'EOF'),
    'space-after-dash': ('<<- EOF', 'EOF'),
    'space-before-single-quote': ("<< 'EOF'", 'EOF'),
    'space-before-double-quote': ('<< "EOF"', 'EOF'),
    'empty-single-quoted': ("<<''", ''),
    'empty-double-quoted': ('<<""', ''),
    'empty-with-space': ("<< ''", ''),
    'backslash-quoted': ('<<\\EOF', 'EOF'),
    'backslash-quoted-redirect': ('<<\\EOF > out.txt', 'EOF'),
    'underscore-first': ('<<_X', '_X'),
    'underscore-only': ('<<_', '_'),
    'lowercase-digits': ('<<end_2', 'end_2'),
    'double-quoted': ('<<"EOF"', 'EOF'),
    'single-quoted': ("<<'EOF'", 'EOF'),
    'quoted-with-space': ('<<"A B"', 'A B'),
    'single-quoted-with-space': ("<<'A B'", 'A B'),
    'quoted-with-dollar': ("<<'$X'", '$X'),
    'dash': ('<<-EOF', 'EOF'),
}


@pytest.mark.parametrize('form', sorted(FORMS))
def test_body_of_every_delimiter_form_is_skipped(form):
    op, word = FORMS[form]
    assert not reuse(f'cat {op}\n{CALL}\n{word}'), form
    # also when the body has several lines and the script comes late
    assert not reuse(f'cat {op}\nx\n z\n{CALL}\ny\n{word}'), form


@pytest.mark.parametrize('form', sorted(FORMS))
def test_call_after_every_delimiter_form_counts(form):
    op, word = FORMS[form]
    assert reuse(f'cat {op}\nhello\n{word}\n{CALL}'), form
    assert reuse(f'cat {op}\nhello\n{word}\ncd x && {CALL}'), form


@pytest.mark.parametrize('form', sorted(FORMS))
def test_script_on_the_operator_line_counts(form):
    op, word = FORMS[form]
    assert reuse(f'{CALL} {op}\ndata\n{word}'), form


def test_empty_delimiter_closes_only_at_an_empty_line():
    assert not reuse(f"cat <<''\n{CALL}\n\nls")          # body ends at the empty line, `ls` is not reuse, nor is the body
    assert reuse(f"cat <<''\nhello\n\n{CALL}")
    assert not reuse(f"cat <<''\nx\n \n{CALL}")          # a blank line with a space is not empty: body goes on
    assert not reuse(f"cat <<''\n{CALL}")                # unterminated


def test_delimiter_is_the_quoted_word_not_the_word_after_it():
    """`<<"EOF"` followed by more text: only EOF closes it, not the other quoted/plain words of the line."""
    assert not reuse(f'cat <<"EOF" # note\n{CALL}\nnote\nEOF')
    assert reuse(f'cat <<"EOF" # note\nx\nEOF\n{CALL}')


# ---- the closing line: exact match; tabs only stripped with `<<-` ----
@pytest.mark.parametrize('closing', ['\tEOF', '\t\tEOF', ' EOF', 'EOF ', 'EOF\t', ' EOF ', 'eof', 'EOFX', 'EO', 'EOF;', 'EOF # c'])
def test_plain_heredoc_is_not_closed_by_a_different_line(closing):
    """`<<EOF`: only a line that is exactly EOF closes (no tab stripping without `-`, no whitespace trimming)."""
    assert not reuse(f'cat <<EOF\nx\n{closing}\n{CALL}'), repr(closing)


@pytest.mark.parametrize('closing', [' EOF', 'EOF ', 'EOF\t', '\tEOF ', ' \tEOF', '\t EOF', 'eof', 'EOFX', 'EOF;'])
def test_dash_heredoc_strips_tabs_only(closing):
    """`<<-EOF`: only leading TABs are stripped; spaces (leading or trailing) keep the line from closing."""
    assert not reuse(f'cat <<-EOF\nx\n{closing}\n{CALL}'), repr(closing)


@pytest.mark.parametrize('closing', ['EOF', '\tEOF', '\t\t\tEOF'])
def test_dash_heredoc_closed_by_tabbed_or_plain_word(closing):
    assert reuse(f'cat <<-EOF\nx\n{closing}\n{CALL}'), repr(closing)


def test_plain_heredoc_closed_by_exact_word_only():
    assert reuse(f'cat <<EOF\nx\nEOF\n{CALL}')
    assert not reuse(f'cat <<EOF\nx\n\tEOF\n{CALL}')     # the tab line is body, so is the call: unterminated


def test_tab_closing_depends_on_dash_per_heredoc():
    """Two heredocs on one line: `<<-A` closes with a tab, the following plain `<<B` does not (and the other way round)."""
    assert reuse(f'cat <<-A <<B\nx\n\tA\ny\nB\n{CALL}')
    assert not reuse(f'cat <<-A <<B\nx\n\tA\ny\n\tB\n{CALL}')
    assert reuse(f'cat <<A <<-B\nx\nA\ny\n\tB\n{CALL}')
    assert not reuse(f'cat <<A <<-B\nx\n\tA\ny\n\tB\n{CALL}')   # `<<A` is not closed by a tabbed A


def test_body_text_equal_to_a_later_delimiter_does_not_close_early():
    """Heredocs are read in order: while body 1 is read, the word of heredoc 2 is just text."""
    assert not reuse(f'cat <<A <<B\nB\n{CALL}\nA\nB')
    assert reuse(f'cat <<A <<B\nx\nA\nB\n{CALL}')        # body 2 is empty: `B` closes it at once


# ---- comment lines contain no heredoc ----
@pytest.mark.parametrize('line', ['# cat <<EOF', '   # cat <<EOF', '\t# cat <<EOF', '#cat <<EOF', '# <<-EOF', "# cat <<'EOF'",
                                  '#'])
def test_heredoc_operator_in_a_comment_line_starts_no_body(line):
    assert reuse(f'{line}\n{CALL}'), line
    assert reuse(f'{line}\nx\n{CALL}'), line


def test_comment_line_does_not_end_an_open_heredoc_nor_start_one():
    assert not reuse(f'cat <<EOF\n# note\n{CALL}\nEOF')    # `#` line inside a body is body text
    assert reuse(f'cat <<EOF\n# note\nEOF\n# cat <<X\n{CALL}')
    assert reuse(f'# cat <<EOF\ncat <<X\nhi\nX\n{CALL}')


def test_heredoc_after_comment_line_still_works():
    assert not reuse(f'# first\ncat <<EOF\n{CALL}\nEOF')


# ---- without_heredocs itself: the line with the operator stays, bodies and closing lines go ----
WH = [
    ('cat <<EOF\nx\nEOF\nls', 'cat <<EOF\nls'),
    ('cat <<EOF\nx', 'cat <<EOF'),
    ('cat <<EOF\nEOF', 'cat <<EOF'),
    ('cat << EOF\nx\nEOF\nls', 'cat << EOF\nls'),
    ("cat <<''\nx\n\nls", "cat <<''\nls"),
    ('cat <<\\EOF\nx\nEOF\nls', 'cat <<\\EOF\nls'),
    ('cat <<_X\nx\n_X\nls', 'cat <<_X\nls'),
    ('cat <<"EOF"\nx\nEOF\nls', 'cat <<"EOF"\nls'),
    ('cat <<EOF\nx\n\tEOF\nls', 'cat <<EOF'),
    ('cat <<-EOF\nx\n\tEOF\nls', 'cat <<-EOF\nls'),
    ('cat <<EOF\nx\nEOF \nls', 'cat <<EOF'),
    ('cat <<EOF\nx\n EOF\nls', 'cat <<EOF'),
    ('# cat <<EOF\nls', '# cat <<EOF\nls'),
    ('  # cat <<EOF\nx\nEOF', '  # cat <<EOF\nx\nEOF'),
    ('cat <<A <<B\n1\nA\n2\nB\nls', 'cat <<A <<B\nls'),
    ('ls\n\ncat <<EOF\nx\nEOF\n\nls', 'ls\n\ncat <<EOF\n\nls'),
    ('plain\nlines', 'plain\nlines'),
    ('', ''),
    ('cat <<< x\nls', 'cat <<< x\nls'),
    ('cat <<<EOF\nx', 'cat <<<EOF\nx'),
]


@pytest.mark.parametrize('command,want', WH, ids=[f'{i:02d}' for i in range(len(WH))])
def test_without_heredocs_output(command, want):
    assert without_heredocs(command) == want


def test_without_heredocs_returns_a_string_for_nothing():
    got = without_heredocs('')
    assert got == '' and isinstance(got, str)
    got = without_heredocs('cat <<EOF')
    assert got == 'cat <<EOF' and isinstance(got, str)


def test_without_heredocs_keeps_second_command_line_after_closing():
    """A second heredoc line later in the command opens its own body after the first one is closed."""
    cmd = 'cat <<A\n1\nA\ncat <<B\n2\nB\nls'
    assert without_heredocs(cmd) == 'cat <<A\ncat <<B\nls'


# ---- fixture_problem (runner) ----
def kb_copy(tmp_path, pinned=None, text=None):
    """A tiny KB: protocol with the pinned value, fixture folder with one file."""
    kb = tmp_path / 'kb'
    (kb / 'protocols' / 'fixtures' / 'p').mkdir(parents=True)
    (kb / 'protocols' / 'fixtures' / 'p' / 'f.txt').write_text('hello')
    found = indep_tree_sha256(kb / 'protocols' / 'fixtures' / 'p')
    body = text if text is not None else f'fixture_sha256: {pinned if pinned is not None else found[:12]}\n'
    (kb / 'protocols' / 'p.md').write_text(body)
    return str(kb), found


def test_fixture_problem_none_when_pin_matches(tmp_path):
    kb, _ = kb_copy(tmp_path)
    assert run_mod.fixture_problem(kb, 'p') is None


def test_fixture_problem_names_found_and_pinned(tmp_path):
    kb, found = kb_copy(tmp_path, pinned='0' * 12)
    msg = run_mod.fixture_problem(kb, 'p')
    assert msg == (f'fixture changed: tree hash {found[:12]} differs from the fixture_sha256 {"0" * 12} in the protocol')


def test_fixture_problem_without_pin_says_none(tmp_path):
    kb, found = kb_copy(tmp_path, text='no pin here\n')
    msg = run_mod.fixture_problem(kb, 'p')
    assert msg == f'fixture changed: tree hash {found[:12]} differs from the fixture_sha256 (none) in the protocol'


@pytest.mark.parametrize('pin', ['abc', '0123456789a', 'ABCDEF123456', 'xyz', ''])
def test_fixture_problem_pin_that_is_not_12_lower_hex_counts_as_missing(tmp_path, pin):
    kb, found = kb_copy(tmp_path, text=f'fixture_sha256: {pin}\n')
    msg = run_mod.fixture_problem(kb, 'p')
    assert msg and '(none)' in msg and found[:12] in msg


def test_fixture_problem_pin_with_more_than_12_hex_is_read_as_its_first_12(tmp_path):
    """Protocol: fixture_sha256 is the first 12 hex chars of the tree hash. A pin written as the full 64-hex hash starts
    with those 12 chars and is accepted; the same with a wrong first 12 is not (and names only the 12 read)."""
    kb, found = kb_copy(tmp_path, pinned=None)
    (tmp_path / 'kb' / 'protocols' / 'p.md').write_text(f'fixture_sha256: {found}\n')
    assert run_mod.fixture_problem(kb, 'p') is None
    (tmp_path / 'kb' / 'protocols' / 'p.md').write_text(f'fixture_sha256: {"0" * 12}{found[12:]}\n')
    msg = run_mod.fixture_problem(kb, 'p')
    assert msg and f'fixture_sha256 {"0" * 12} in' in msg


def test_fixture_problem_pin_needs_the_documented_form(tmp_path):
    kb, _ = kb_copy(tmp_path, text='fixture_sha256:' + 'f' * 12 + '\n')   # no space after the colon
    assert '(none)' in run_mod.fixture_problem(kb, 'p')


def test_fixture_problem_uses_first_pin_in_protocol(tmp_path):
    kb, found = kb_copy(tmp_path, text=f'fixture_sha256: {"1" * 12}\nlater fixture_sha256: {"0" * 12}\n')
    # shown pinned value is the first one found
    assert f'fixture_sha256 {"1" * 12} in' in run_mod.fixture_problem(kb, 'p')


def test_fixture_problem_is_sensitive_to_every_fixture_change(tmp_path):
    kb, found = kb_copy(tmp_path)
    assert run_mod.fixture_problem(kb, 'p') is None
    with open(tmp_path / 'kb' / 'protocols' / 'fixtures' / 'p' / 'f.txt', 'a') as f:
        f.write('!')
    msg = run_mod.fixture_problem(kb, 'p')
    assert msg and found[:12] in msg and indep_tree_sha256(tmp_path / 'kb' / 'protocols' / 'fixtures' / 'p')[:12] in msg


# ---- report: fixture check; failures are collected, not replaced ----
def write_pin(w, value):
    proto = w.kb / 'protocols' / f'{PROTO}.md'
    proto.write_text(proto.read_text().replace(pinned_fixture_hash(), value))


def run_report(w, supports='ent'):
    runs = w.work / 'runs.jsonl'
    runs.write_text(''.join(json.dumps(r) + '\n' for r in w.recs))
    return subprocess.run([sys.executable, '-I', str(w.tools / 'registry_ab_report.py'), '--runs', str(runs),
                           '--supports', supports, '--protocol', PROTO, '--date', '2026-12-01', '--out', str(w.out)],
                          capture_output=True, text=True, timeout=60, cwd=w.root)


def fails(p):
    return [l for l in p.stderr.splitlines() if l.startswith('FAIL')]


def test_report_fixture_changed_message_names_found_and_pinned(tmp_path):
    w = W(tmp_path); w.standard()
    write_pin(w, '0' * 12)
    p = run_report(w)
    failed(p, w, 'fixture changed')
    line = [l for l in fails(p) if 'fixture changed' in l][0]
    assert indep_tree_sha256(w.kb / 'protocols' / 'fixtures' / PROTO)[:12] in line and f'fixture_sha256 {"0" * 12} in' in line


def test_report_fixture_changed_keeps_earlier_failures(tmp_path):
    """`no such entry` and `fixture changed` are both reported (the fixture failure is added to the list, not replacing it)."""
    w = W(tmp_path); w.standard()
    write_pin(w, '0' * 12)
    p = run_report(w, supports='nosuch')
    failed(p, w, 'no such entry: nosuch')
    assert any('fixture changed' in l for l in fails(p)), p.stderr
    assert any('no such entry: nosuch' in l for l in fails(p)), p.stderr
    assert len(fails(p)) == 2, p.stderr


def test_report_fixture_changed_stops_before_reading_runs(tmp_path):
    """After a fixture failure nothing else is checked (no runs-file complaints even if the runs file is broken)."""
    w = W(tmp_path); w.standard()
    write_pin(w, '0' * 12)
    runs = w.work / 'runs.jsonl'
    runs.write_text('not json\n')
    p = subprocess.run([sys.executable, '-I', str(w.tools / 'registry_ab_report.py'), '--runs', str(runs), '--supports', 'ent',
                        '--protocol', PROTO, '--date', '2026-12-01', '--out', str(w.out)],
                       capture_output=True, text=True, timeout=60, cwd=w.root)
    failed(p, w, 'fixture changed')
    assert not any('runs file' in l for l in fails(p)), p.stderr


def test_report_pin_with_full_hash_is_accepted(tmp_path):
    w = W(tmp_path); w.standard()
    full = indep_tree_sha256(w.kb / 'protocols' / 'fixtures' / PROTO)
    write_pin(w, full)
    ok(run_report(w), w)


def test_report_pin_missing_reports_none(tmp_path):
    w = W(tmp_path); w.standard()
    proto = w.kb / 'protocols' / f'{PROTO}.md'
    proto.write_text(proto.read_text().replace(f'fixture_sha256: {pinned_fixture_hash()}', 'fixture_sha256: none'))
    p = run_report(w)
    failed(p, w, 'fixture changed')
    assert any('fixture_sha256 (none) in the protocol' in l for l in fails(p)), p.stderr


# ---- end to end through the report: a heredoc body in the arm-B run is no reuse ----
@pytest.mark.parametrize('command,want', [
    ('cat << EOF > n.txt\npython3 tools/knit.py a\nEOF', 0),
    ("cat <<\\EOF > n.txt\npython3 tools/knit.py a\nEOF", 0),
    ('# cat <<EOF\npython3 tools/knit.py a', 1),
    ('cat <<EOF\nx\n\tEOF\npython3 tools/knit.py a', 0),
    ('cat <<"EOF"\nx\nEOF\npython3 tools/knit.py a', 1),
])
def test_report_reuse_flag_follows_heredoc_rules(tmp_path, command, want):
    from test_registry_ab_report import B_TOK, events, split
    w = W(tmp_path); w.standard()
    w.replace('target-b1', events(split(B_TOK[0]), [('Bash', {'command': command})]))
    ok(w.report(), w)
    assert w.yaml()['b_reuse'].strip('[]').split(', ')[0] == str(want)


# ---- lines are split at \n only (bash), not at \r, \f, \v or other Unicode line breaks ----
@pytest.mark.parametrize('sep', ['\r', '\x0b', '\x0c', '\x1c', '\x85', ' '])
def test_only_newline_ends_a_line(sep):
    """`x<sep>EOF` is one body line, not a closing line: the heredoc stays open to the end."""
    assert not reuse(f'cat <<EOF\nx{sep}EOF\n{CALL}')
    assert without_heredocs(f'cat <<EOF\nx{sep}EOF\nls') == 'cat <<EOF'
