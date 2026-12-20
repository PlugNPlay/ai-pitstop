"""Shared helpers of the registry A/B gap tests: an independent tree hash (written from the protocol text, not from the tool)
and in-process loaders for the two tools. Written by the test agent; the code agent must not edit it."""
import hashlib, importlib.util, os, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
TOOLS = REPO / 'kb' / 'tools'
PROTO = 'script-registry-ab'
FIX = REPO / 'kb' / 'protocols' / 'fixtures' / PROTO


def sha(data):
    return hashlib.sha256(data).hexdigest()


def indep_tree_sha256(root, pointer=None):
    """Protocol, 'Tree hash': regular files below root, no __pycache__ folders / *.pyc / symlinks; per file
    '<posix rel path>\\0<sha256 of bytes>\\n'; sorted by path; sha256 over the concatenation. With `pointer` (run copy):
    root SCRIPTS.md skipped, root CLAUDE.md without lines whose stripped text equals the pointer line."""
    lines = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for name in files:
            path = Path(folder) / name
            rel = path.relative_to(root).as_posix()
            if name.endswith('.pyc') or path.is_symlink():
                continue
            data = path.read_bytes()
            if pointer is not None:
                if rel == 'SCRIPTS.md':
                    continue
                if rel == 'CLAUDE.md':
                    data = b''.join(l for l in data.splitlines(True) if l.strip() != pointer.strip().encode())
            lines.append((rel, f'{rel}\0{sha(data)}\n'))
    return sha(''.join(l for _, l in sorted(lines)).encode())


def pinned_fixture_hash():
    return re.search(r'fixture_sha256: ([0-9a-f]{12})', (REPO / 'kb' / 'protocols' / f'{PROTO}.md').read_text())[1]


def load_tool(name):
    """Import kb/tools/<name>.py in-process (coverage sees it); tools dir on sys.path as the tool itself does."""
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    spec = importlib.util.spec_from_file_location(f'regab_{name}', TOOLS / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
