"""Spec: heredoc bodies are data, not commands (protocol script-registry-ab, reuse rule, decided 12-01: lines between
`<<WORD` / `<<'WORD'` / `<<"WORD"` / `<<-WORD` and the closing `WORD` line are skipped before splitting). RED until the code
agent implements it in registry_ab_report.py; the code agent must not edit this file."""
import pytest
from regab_helpers import load_tool
from test_registry_ab_report import B_TOK, KNIT, W, events, ok, split

uses = load_tool('registry_ab_report').uses
KN = 'tools/knit.py'
CALL = 'python3 tools/knit.py out/orders-all.csv data/a.csv data/b.csv'

CASES = [
    # body mentions the script: not reuse
    ('cat <<EOF\ntools/knit.py x\nEOF', 0),
    ("cat <<'EOF' > run.sh\npython3 tools/knit.py a\nEOF", 0),
    ('cat <<"EOF" > run.sh\npython3 tools/knit.py a\nEOF', 0),
    ('cat <<-EOF > run.sh\n\tpython3 tools/knit.py a\n\tEOF', 0),
    ('cat <<-EOF\n\tpython3 tools/knit.py a\nEOF', 0),
    ('cat <<EOF\nline\npython3 tools/knit.py a\nmore\nEOF', 0),
    ("cat > notes.md <<'END'\n$ python3 tools/knit.py a\nEND", 0),
    ('cat <<EOF\nfrom tools import knit\nEOF', 0),
    ('cat <<EOF\nEOF x\ntools/knit.py\nEOF', 0),          # `EOF x` does not close it
    ('cat <<EOF\ntools/knit.py x', 0),                     # unterminated: body runs to the end
    ('cat <<A <<B\ntools/knit.py\nA\ntools/knit.py\nB', 0),  # two heredocs, two bodies
    ("cat <<'EOF'\ndon't stop; it's fine\ntools/knit.py\nEOF", 0),
    # same script called outside the body: reuse
    ('cat <<EOF > x\nhello\nEOF\npython3 tools/knit.py a', 1),
    ("cat <<'EOF' > x\nhello tools/knit.py\nEOF\npython3 tools/knit.py a", 1),
    ('cat <<-EOF\n\thello\n\tEOF\npython3 tools/knit.py a', 1),
    ('cat <<EOF\nhello\nEOF\ncd x && python3 tools/knit.py a', 1),
    ('cat <<EOF > x && python3 tools/knit.py a\nhello\nEOF', 1),     # script on the operator line itself
    ('python3 tools/knit.py a <<EOF\ndata\nEOF', 1),
    ('tools/knit.py <<EOF\ndata\nEOF', 1),
    ("cat <<'EOF'\ndon't\nEOF\npython3 tools/knit.py a", 1),         # odd apostrophe in the body must not hide the call
    ('cat <<A <<B\nx\nA\ny\nB\npython3 tools/knit.py', 1),
    ('cat <<EOF\nhello\nEOF\n\n\npython3 tools/knit.py', 1),
    ('cat <<EOF\nhello\nEOF\nbash -c "python3 tools/knit.py"', 1),
    # here-string and shifts are not heredocs
    ('cat <<< "x"\npython3 tools/knit.py a', 1),
    ('echo $((1 << 2))\npython3 tools/knit.py a', 1),
    ('python3 tools/knit.py a\ncat <<EOF\nx\nEOF', 1),
    ('cat <<EOF\nx\nEOF\npython3 other.py', 0),
]


@pytest.mark.parametrize('command,want', CASES, ids=[f'{i:02d}' for i in range(len(CASES))])
def test_heredoc_body_is_not_a_command(command, want):
    assert int(uses([('Bash', {'command': command})], KN)) == want, command


def test_heredoc_end_to_end_report(tmp_path):
    """Arm B runs: [knit only inside a heredoc body, knit after the closing line, plain call] -> reuse [0, 1, 1]."""
    w = W(tmp_path); w.standard()
    cmds = [f'cat <<EOF > notes.txt\n{CALL}\nEOF', f"cat <<'EOF' > notes.txt\nnotes\nEOF\n{CALL}", KNIT]
    for i, c in enumerate(cmds, 1):
        w.replace(f'target-b{i}', events(split(B_TOK[i - 1]), [('Bash', {'command': c})]))
    ok(w.report(), w)
    assert w.yaml()['b_reuse'] == '[0, 1, 1]'
