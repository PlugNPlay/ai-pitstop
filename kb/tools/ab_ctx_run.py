#!/usr/bin/env python3
"""Run protocol claude-code-ctx-flag-ab end to end: alternating A/B interactive Claude Code sessions in tmux,
2 turns each, then ab_ctx_report.py. Needs: tmux, python3, coreutils (realpath, seq), a logged-in `claude`, network.
usage: ab_ctx_run.py A.json B.json WORKDIR [N=3] [MODEL=haiku] -- <ab_ctx_report.py args incl. --supports --protocol --out>
WORKDIR: empty folder that Claude Code already trusts (the runner stops with a message if a trust dialog appears).
Output: --out file only if all checks pass; checks on stderr; exit code of ab_ctx_report.py. Run log: WORKDIR/ab-runs.txt"""
import glob, json, os, re, shutil, signal, subprocess, sys, time, uuid

PROMPT = 'Reply only with: OK'


class Stop(Exception):
    """End the run with this exit status."""


def status(code):
    return 128 - code if code < 0 else code


def run(*cmd, **kw):
    sys.stdout.flush(); sys.stderr.flush()
    return subprocess.run(cmd, **kw)


def checked(*cmd, **kw):
    r = run(*cmd, **kw)
    if r.returncode:
        raise Stop(status(r.returncode))
    return r


def text(data):
    return data.decode('utf-8', 'surrogateescape').rstrip('\n')


def say(message):
    print(message, file=sys.stderr, flush=True)


def arg(key, args):
    """Value following the first occurrence of `key`, else ''."""
    if key not in args:
        return ''
    i = args.index(key) + 1
    return args[i].rstrip('\n') if i < len(args) else ''


def find_transcript(session, preferred):
    f = f'{preferred}/{session}.jsonl'
    if os.path.isfile(f):
        return f
    home = glob.escape(os.path.expanduser('~'))
    return next(iter(sorted(glob.glob(f'{home}/.claude/projects/*/{session}.jsonl'))), '')


def turns(path):
    """Number of finished assistant replies in a transcript; 0 if it cannot be read."""
    if not path or not os.path.isfile(path):
        return 0
    try:
        ids = set()
        with open(path, encoding='utf-8') as lines:
            for line in lines:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                m = r.get('message')
                if (r.get('type') == 'assistant' and isinstance(m, dict) and 'usage' in m
                        and m.get('stop_reason') == 'end_turn'):
                    ids.add(m.get('id'))
        return len(ids)
    except Exception:  # any unexpected content counts as "no turn yet", as before
        return 0


def wait_turns(session, wanted, name, transcripts, workdir):
    for _ in range(240):
        if turns(find_transcript(session, transcripts)) >= wanted:
            return
        pane = run('tmux', 'capture-pane', '-p', '-t', name, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if not pane.returncode and b'trust this folder' in pane.stdout.lower():
            say(f"FAIL trust dialog in {workdir}: run 'claude' there once by hand, accept, exit, then rerun")
            raise Stop(1)
        time.sleep(1)
    say(f'FAIL timeout waiting for turn {wanted} (a dialog may block: run claude in {workdir} by hand)')
    raise Stop(1)


def kill_sessions():
    """Kill the tmux sessions this process started."""
    listing = run('tmux', 'ls', '-F', '#S', stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    for name in text(listing).split('\n'):
        if re.fullmatch(f'abctx-.*-{os.getpid()}', name):
            run('tmux', 'kill-session', '-t', name)


def session(arm, i, settings, model, workdir, transcripts):
    sid, name = str(uuid.uuid4()), f'abctx-{arm}{i}-{os.getpid()}'
    checked('tmux', 'new-session', '-d', '-s', name, '-x', '200', '-y', '50', '-c', workdir,
            'claude', '--model', model, '--settings', settings, '--session-id', sid, PROMPT)
    wait_turns(sid, 1, name, transcripts, workdir)
    time.sleep(2)
    checked('tmux', 'send-keys', '-t', name, '-l', PROMPT)
    time.sleep(0.5)
    checked('tmux', 'send-keys', '-t', name, 'Enter')
    wait_turns(sid, 2, name, transcripts, workdir)
    checked('tmux', 'kill-session', '-t', name)
    return find_transcript(sid, transcripts)


def experiment(argv, here):
    resolved = []
    for i in range(3):
        if i >= len(argv):
            say(f'ab_ctx_run.py: ${i + 1}: unbound variable')
            raise Stop(1)
        resolved.append(text(checked('realpath', argv[i], stdout=subprocess.PIPE).stdout))
    a, b, workdir = resolved
    rest = argv[3:]
    options = ['3', 'haiku']  # N, MODEL
    for i in range(2):
        if rest and rest[0] and rest[0] != '--':
            options[i] = rest.pop(0)
    n, model = options
    if rest and rest[0] == '--':
        rest = rest[1:]
    for tool in ('tmux', 'python3', 'claude'):
        if not shutil.which(tool):
            say(f'FAIL {tool} not installed')
            raise Stop(2)
    kb = os.path.dirname(here)
    entry, protocol = arg('--supports', rest), arg('--protocol', rest)
    pattern = f'{glob.escape(kb)}/entries/*/'
    if not any(os.path.lexists(f'{folder}{entry}.md') for folder in glob.glob(pattern)):
        say(f"FAIL no such entry: '{entry}' (file name in kb/entries/<provider>/)")
        raise Stop(2)
    if not os.path.isfile(f'{kb}/protocols/{protocol}.md'):
        say(f"FAIL no such protocol: '{protocol}' (file name in kb/protocols/)")
        raise Stop(2)
    if not arg('--out', rest):
        say('FAIL --out FILE missing')
        raise Stop(2)
    try:
        listing = run('claude', 'mcp', 'list', cwd=workdir, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
        connected = str(sum('- ✔'.encode() in line for line in listing.split(b'\n')))
    except OSError as e:
        say(e)
        connected = ''
    say(f'connected MCP servers: {connected}')
    transcripts = f"{os.path.expanduser('~')}/.claude/projects/{re.sub('[^A-Za-z0-9]', '-', workdir)}"
    try:
        runs_log = f'{workdir}/ab-runs.txt'
        try:
            open(runs_log, 'w').close()
        except OSError as e:
            say(e)
            raise Stop(1)
        files = {'a': [], 'b': []}
        for i in text(run('seq', n, stdout=subprocess.PIPE).stdout).split():
            for arm, settings in (('a', a), ('b', b)):
                f = session(arm, i, settings, model, workdir, transcripts)
                with open(runs_log, 'a', encoding='utf-8', errors='surrogateescape') as log:
                    log.write(f'{arm}{i} {settings} {f}\n')
                files[arm].append(f)
                say(f'run {arm}{i} done')
        return status(run('python3', '-I', f'{here}/ab_ctx_report.py', '--a', *files['a'], '--b', *files['b'],
                          '--mcp-connected', connected, *rest).returncode)
    finally:
        kill_sessions()


def terminate(signum, frame):
    raise Stop(128 + signum)


def main(argv, here=None):
    here = here or os.path.dirname(os.path.abspath(__file__))
    previous = {s: signal.signal(s, terminate) for s in (signal.SIGTERM, signal.SIGHUP)}
    try:
        return experiment(list(argv), here)
    except Stop as e:
        return e.args[0]
    except KeyboardInterrupt:
        return 130
    finally:
        for s, handler in previous.items():
            signal.signal(s, handler)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
