"""The two kb checkers must not pass without having checked anything (empty or wrong folder), and find their own kb by default."""
import os, subprocess, sys
import pytest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.dirname(TOOLS)


def run(script, cwd, *args):
    return subprocess.run([sys.executable, '-I', os.path.join(TOOLS, script), *args], cwd=cwd, capture_output=True, text=True)


@pytest.mark.parametrize('script', ['check_measurements.py', 'check_entries.py'])
def test_folder_without_files_fails(script, tmp_path):
    p = run(script, tmp_path, str(tmp_path))
    assert p.returncode == 1, p.stdout
    assert str(tmp_path) in p.stdout


@pytest.mark.parametrize('script', ['check_measurements.py', 'check_entries.py'])
def test_default_folder_is_the_scripts_own_kb(script, tmp_path):
    p = run(script, tmp_path)
    assert p.returncode == 0, p.stdout + p.stderr
    assert p.stdout == run(script, tmp_path, KB).stdout
