"""The kb checkers must not pass without having checked anything (empty or wrong folder) and find their own kb by default;
entry ids, the short output of check_measurements.py, and the chat file is current."""
import glob, os, shutil, subprocess, sys
import pytest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.dirname(TOOLS)


def run(script, cwd, *args):
    return subprocess.run([sys.executable, '-I', os.path.join(TOOLS, script), *args], cwd=cwd, capture_output=True, text=True)


@pytest.mark.parametrize('script', ['check_measurements.py', 'check_entries.py', 'verify_quotes.py'])
def test_folder_without_files_fails(script, tmp_path):
    p = run(script, tmp_path, str(tmp_path))
    assert p.returncode == 1, p.stdout
    assert 'FAIL no' in p.stdout + p.stderr and str(tmp_path) in p.stdout + p.stderr


@pytest.mark.parametrize('script', ['check_measurements.py', 'check_entries.py'])
def test_default_folder_is_the_scripts_own_kb(script, tmp_path):
    p = run(script, tmp_path)
    assert p.returncode == 0, p.stdout + p.stderr
    assert p.stdout == run(script, tmp_path, KB).stdout


def test_quiet_prints_one_line_and_still_names_failures(tmp_path):
    p = run('check_measurements.py', tmp_path, KB, '--quiet')
    assert p.returncode == 0 and p.stdout.startswith('ok (') and p.stdout.count('\n') == 1, p.stdout
    p = run('check_measurements.py', tmp_path, '--quiet', str(tmp_path))
    assert p.returncode == 1 and p.stdout.startswith('FAIL ') and p.stdout.endswith('invalid (0 measurement files)\n'), p.stdout


def test_entry_file_name_must_be_the_unique_id(tmp_path):
    src = sorted(glob.glob(f'{KB}/entries/google/*.md'))[0]; name = os.path.basename(src)
    for d in ('google', 'openai'):
        (tmp_path / 'entries' / d).mkdir(parents=True); shutil.copy(src, tmp_path / 'entries' / d / name)
    shutil.copy(src, tmp_path / 'entries/google/zz-other.md')
    p = run('check_entries.py', tmp_path, str(tmp_path)); lines = p.stdout.splitlines()
    assert p.returncode == 1 and len(lines) == 3, p.stdout     # first file ok, two FAIL lines, closing line
    assert 'google/zz-other.md: file name != id; duplicate id' in lines[0]
    assert f'openai/{name}: folder != provider; duplicate id' in lines[1]


def test_chat_file_is_current(tmp_path):
    p = run('build_chat_file.py', tmp_path, '--check')
    assert p.returncode == 0, p.stdout
