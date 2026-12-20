#!/usr/bin/env python3
"""Run protocol script-registry-ab end to end: per repetition one headless Claude Code run per task (target, control)
and arm (A no registry, B SCRIPTS.md + pointer line), each in a fresh temp copy of the fixture project, then
registry_ab_report.py. Stdlib only.
usage: CLAUDE_BIN=claude python3 -I registry_ab_run.py --supports ID --protocol script-registry-ab --date YYYY-MM-DD
         --work NEWDIR --out FILE [--n 5] [--model haiku] [--setup TEXT] [--note TEXT]
Needs: CLAUDE_BIN (path of the claude binary; default: `claude` from PATH), network, Linux with bwrap and pasta.
Env REGAB_TIMEOUT = seconds per run (default 600). Each run is locked in (see jail()): it can write only to its temp
copy, sees no home folder and no local services; the internet stays open, Claude needs it.
Login: CLAUDE_CODE_OAUTH_TOKEN or ANTHROPIC_API_KEY, else the short-lived access token of the Claude Code login.
Pre-checks run before the first model call (exit 2). Any error, timeout or signal stops the run: the process group is
killed, the temp copy deleted, no report (exit 1, SIGINT 130, SIGTERM 143). Raw data stays in --work."""
import sys, os, re, json, time, shutil, signal, hashlib, argparse, tempfile, threading, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)

SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
FLAGS = ['--output-format', 'stream-json', '--verbose', '--no-session-persistence', '--strict-mcp-config',
         '--settings', '{"disableClaudeAiConnectors":true}', '--allowedTools', 'Bash,Read,Write,Edit,Glob,Grep',
         '--permission-mode', 'acceptEdits']
HOME = '/home/agent'  # empty, exists only inside the jail
RESOLV = '/run/systemd/resolve/resolv.conf'


class Fail(Exception):
    """Stop with this message; the second argument is the exit status."""

    def __init__(self, message, code=1):
        super().__init__(message)
        self.code = code


def log(message):
    print(message, file=sys.stderr, flush=True)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_text(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def tree_sha256(root, pointer=None):
    """Tree hash as defined in the protocol (also used by the report). With `pointer` (a run copy), the variable is
    left out: root SCRIPTS.md is skipped and the pointer line is removed from root CLAUDE.md."""
    entries = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for name in files:
            path = os.path.join(folder, name)
            rel = os.path.relpath(path, root).replace(os.sep, '/')
            if name.endswith('.pyc') or os.path.islink(path) or (pointer and rel == 'SCRIPTS.md'):
                continue
            with open(path, 'rb') as f:
                data = f.read()
            if pointer and rel == 'CLAUDE.md':
                data = b''.join(l for l in data.splitlines(True) if l.strip() != pointer.encode())
            entries.append((rel, f'{rel}\0{sha(data)}\n'))
    return sha(''.join(line for _, line in sorted(entries)).encode())


def fixture_problem(kb, protocol):
    """None if the fixture folder's tree hash equals the fixture_sha256 pinned in the protocol, else the message
    (also used by the report)."""
    pinned = re.search(r'fixture_sha256: ([0-9a-f]{12})', read_text(f'{kb}/protocols/{protocol}.md'))
    found = tree_sha256(f'{kb}/protocols/fixtures/{protocol}')[:12]
    if not pinned or pinned[1] != found:
        return (f'fixture changed: tree hash {found} differs from the fixture_sha256 '
                f'{pinned[1] if pinned else "(none)"} in the protocol')
    return None


def precheck(o):
    """Everything that can be checked before the first model call; returns (tasks, binary, work, timeout)."""
    entry = o.supports
    if not (re.fullmatch(r'[a-z0-9-]+', entry)
            and any(os.path.isfile(f'{KB}/entries/{d}/{entry}.md') for d in os.listdir(f'{KB}/entries'))):
        raise Fail(f"no such entry: '{entry}' (file name in kb/entries/<provider>/)", 2)
    if not os.path.isfile(f'{KB}/protocols/{o.protocol}.md'):
        raise Fail(f"no such protocol: '{o.protocol}' (file name in kb/protocols/)", 2)
    tasks = f'{KB}/protocols/fixtures/{o.protocol}/tasks.json'
    if not os.path.isfile(tasks):
        raise Fail(f'no fixture: {tasks} missing', 2)
    problem = fixture_problem(KB, o.protocol)
    if problem:
        raise Fail(problem, 2)
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', o.date):
        raise Fail('--date must be YYYY-MM-DD', 2)
    if not o.out:
        raise Fail('--out FILE missing', 2)
    if o.n < 3:
        raise Fail(f'n={o.n} < 3 (need n >= 3 runs per arm and task)', 2)
    work = os.path.abspath(o.work)
    if os.path.exists(work) and (not os.path.isdir(work) or os.listdir(work)):
        raise Fail(f'work dir not empty: {work}', 2)
    binary = os.environ.get('CLAUDE_BIN') or shutil.which('claude')
    if not binary or not os.path.isfile(binary) or not os.access(binary, os.X_OK):
        raise Fail('CLAUDE_BIN not set or not executable (and no `claude` in PATH)', 2)
    need_jail_tools()
    folder = os.path.realpath(tempfile.gettempdir())
    while True:
        for name in ('CLAUDE.md', 'CLAUDE.local.md'):
            if os.path.exists(os.path.join(folder, name)):
                raise Fail(f'instruction file above temp dir: {os.path.join(folder, name)} (set TMPDIR elsewhere)', 2)
        if folder == os.path.dirname(folder):
            break
        folder = os.path.dirname(folder)
    try:
        timeout = int(os.environ.get('REGAB_TIMEOUT') or 600)
    except ValueError:
        raise Fail('REGAB_TIMEOUT must be a whole number of seconds', 2)
    login(timeout)
    return json.loads(read_text(tasks)), os.path.abspath(binary), work, timeout


def kill_group(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except OSError:  # nothing left in the group
        pass
    process.wait()


def jail(binary, copy):
    """Command prefix that locks one run in. pasta: own network without the services of this computer. bwrap: system
    folders read-only, empty home, own process list; of the user's files only the temp copy (writable) and the claude
    binary exist. die-with-parent and one process group: kill_group() ends everything."""
    dns = os.path.realpath('/etc/resolv.conf')  # a local stub resolver is out of reach: show the real servers there
    dns = ['--ro-bind', RESOLV if os.path.isfile(RESOLV) else dns, dns] if dns.startswith('/run/') else []
    return ['pasta', '-f', '-q', '--config-net', '--no-map-gw', '-t', 'none', '-u', 'none', '-T', 'none', '-U', 'none', '--',
            'bwrap', '--unshare-all', '--share-net', '--die-with-parent', '--uid', '1000', '--gid', '1000',
            '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/sbin', '/sbin',
            '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64', '--ro-bind', '/etc', '/etc', *dns,
            '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--tmpfs', HOME,
            '--ro-bind', os.path.realpath(binary), '/opt/claude', '--bind', copy, copy, '--chdir', copy, '/opt/claude']


def login(seconds):
    """Environment variable with the login for the jail. Never the refresh token: a run could renew the login and the
    new one would be lost with the jail. Fail if the access token ends before the runs do."""
    for key in ('CLAUDE_CODE_OAUTH_TOKEN', 'ANTHROPIC_API_KEY'):
        if os.environ.get(key):
            return {key: os.environ[key]}
    folder = os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude')
    try:
        data = json.loads(read_text(f'{folder}/.credentials.json'))['claudeAiOauth']
        token, end = data['accessToken'], data['expiresAt'] / 1000
    except (OSError, Fail, ValueError, KeyError, TypeError):
        raise Fail('no login found: set CLAUDE_CODE_OAUTH_TOKEN (claude setup-token) or ANTHROPIC_API_KEY', 2)
    if end - time.time() < seconds:
        raise Fail('login ends before the runs could: start claude once to renew it, then rerun', 2)
    return {'CLAUDE_CODE_OAUTH_TOKEN': token}


def jail_env(seconds):
    """Complete environment of a locked-in run; nothing else of the caller's environment gets in."""
    return {'PATH': '/usr/bin:/usr/sbin', 'HOME': HOME, 'LANG': 'C.UTF-8', **login(seconds)}


def need_jail_tools():
    missing = [tool for tool in ('bwrap', 'pasta') if not shutil.which(tool)]
    if missing:
        raise Fail(f'{" and ".join(missing)} not found: runs start only locked in (Linux packages bubblewrap, passt)', 2)


def save(pipe, path):
    """Copy a pipe into a file until it ends, in its own thread. The jail must not get the file itself: under SELinux
    pasta may not write to files in a home folder, and its output silently goes to /dev/null."""
    def copy():
        with pipe, open(path, 'wb') as f:
            shutil.copyfileobj(pipe, f)
    thread = threading.Thread(target=copy, daemon=True)
    thread.start()
    return thread


def finish(savers, code, raw, name):
    """After the process group is gone: wait for both output files, Fail on an error exit or empty output."""
    for saver in savers:
        saver.join(10)
    if code:
        with open(os.path.splitext(raw)[0] + '.err', encoding='utf-8', errors='replace') as f:
            tail = ' '.join(f.read().split())[-200:]
        raise Fail(f'claude exited {code} in run {name}: {tail} (stdout: {raw})')
    if not os.path.getsize(raw):
        raise Fail(f'no output from run {name}: {raw} is empty')


def claude(command, cwd, env, raw, timeout, name):
    """One headless run in its own process group, stdout into `raw`, stderr beside it; nothing it started survives."""
    process, savers = None, []
    try:
        try:
            process = subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE, start_new_session=True)
        except OSError as e:
            raise Fail(f'cannot start CLAUDE_BIN in run {name}: {e.strerror}')
        savers = [save(process.stdout, raw), save(process.stderr, os.path.splitext(raw)[0] + '.err')]
        try:
            code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            raise Fail(f'timeout after {timeout}s in run {name} (login, update or network problem?)')
    finally:
        if process:
            kill_group(process)  # nothing may keep the pipes open
        for saver in savers:
            saver.join(10)
    finish(savers, code, raw, name)


def one_run(task, arm, i, spec, fixture, binary, model, work, timeout):
    """Fresh copy, one claude call, keep raw output and the task's output file; returns the runs.jsonl record."""
    name = f'{task}-{arm}{i}'
    pointer = read_text(f'{fixture}/registry/pointer.md').strip()
    copy = tempfile.mkdtemp(prefix='regab-')
    try:
        shutil.copytree(f'{fixture}/project', copy, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        registry, instructions = f'{copy}/SCRIPTS.md', f'{copy}/CLAUDE.md'
        if arm == 'b':
            shutil.copyfile(f'{fixture}/registry/SCRIPTS.md', registry)
            with open(instructions, 'a', encoding='utf-8') as f:
                f.write(pointer + '\n')
        lines = read_text(registry).splitlines() if os.path.exists(registry) else []
        record = {'run': name, 'task': task, 'arm': arm, 'i': i, 'raw': f'{name}.jsonl', 'out': None,
                  'tree_sha256': tree_sha256(copy, pointer), 'prompt_sha256': sha(spec['prompt'].encode()),
                  'registry_lines': sum(l.startswith('- ') for l in lines),
                  'pointer': any(l.strip() == pointer for l in read_text(instructions).splitlines()), 'rc': 0}
        claude([*jail(binary, copy), '-p', spec['prompt'], '--model', model, *FLAGS], copy, jail_env(timeout),
               f'{work}/{name}.jsonl', timeout, name)
        output = f'{copy}/{spec["output"]}'
        if os.path.isfile(output):
            record['out'] = f'{name}.out'
            shutil.copyfile(output, f'{work}/{name}.out')
        return record
    finally:
        shutil.rmtree(copy, ignore_errors=True)


def experiment(o):
    tasks, binary, work, timeout = precheck(o)
    fixture = f'{KB}/protocols/fixtures/{o.protocol}'
    os.makedirs(work, exist_ok=True)
    runs = f'{work}/runs.jsonl'
    for i in range(1, o.n + 1):
        for task in ('target', 'control'):
            for arm in ('a', 'b'):
                record = one_run(task, arm, i, tasks[task], fixture, binary, o.model, work, timeout)
                with open(runs, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(record) + '\n')
                log(f'run {record["run"]} done')
    command = [sys.executable, '-I', f'{HERE}/registry_ab_report.py', '--runs', runs, '--supports', o.supports,
               '--protocol', o.protocol, '--date', o.date, '--out', o.out]
    for key, value in (('--setup', o.setup), ('--note', o.note)):
        if value:
            command += [key, value]
    code = subprocess.run(command).returncode
    return 128 - code if code < 0 else code


def interrupted(signum, frame):
    for s in SIGNALS:  # a second signal must not cut the cleanup short
        signal.signal(s, signal.SIG_IGN)
    raise Fail(f'interrupted by signal {signum}', 128 + signum)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ('supports', 'protocol', 'date', 'work'):
        p.add_argument('--' + key, required=True)
    for key in ('out', 'setup', 'note'):
        p.add_argument('--' + key, default='')
    p.add_argument('--n', type=int, default=5)
    p.add_argument('--model', default='haiku')
    o = p.parse_args(argv)
    previous = {s: signal.signal(s, interrupted) for s in SIGNALS}
    try:
        return experiment(o)
    except Fail as e:
        log(f'FAIL {e}')
        log('nothing written')
        return e.code
    finally:
        for s, handler in previous.items():
            signal.signal(s, handler)


if __name__ == '__main__':
    sys.exit(main())
