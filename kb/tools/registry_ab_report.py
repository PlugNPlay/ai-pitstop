#!/usr/bin/env python3
"""Report for protocol script-registry-ab. Reads runs.jsonl plus the raw stream-json files written by registry_ab_run.py
(never typed numbers) and writes one result file to --out ONLY if all checks pass; checks go to stderr. Stdlib only.
usage: python3 -I registry_ab_report.py --runs RUNS.jsonl --supports ID --protocol script-registry-ab --date YYYY-MM-DD
         --out FILE [--setup TEXT] [--note TEXT]
Metric, reuse rule, checks and warnings: kb/protocols/script-registry-ab.md. Exit 1 if a check fails."""
import sys, os, re, io, csv, json, glob, hashlib, argparse, posixpath, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kb_rev import protocol_rev

TASKS = ('target', 'control')
ARMS = ('a', 'b')
USAGE = ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')
FIELDS = {'run': str, 'task': str, 'arm': str, 'i': int, 'raw': str, 'tree_sha256': str, 'prompt_sha256': str,
          'registry_lines': int, 'pointer': bool, 'rc': int}
SHELLS = ('bash', 'sh')
LAUNCHERS = SHELLS + ('env', 'source', '.')
PYTHON = re.compile(r'python(3(\.\d+)?)?')
SHELL_TOKEN = re.compile(r'''
    (?P<comment> (?<![^\s;&|()]) \# [^\n]* )
  | (?P<end>     [;&|\n()]+ )
  | (?P<gap>     (?: [ \t\r] | \\\n )+ )
  | '(?P<single> [^']* )'
  | "(?P<double> (?: \\. | [^"\\] )* )"
  | \\(?P<escaped> . )
  | (?P<plain>   [^ \t\r\n;&|()'"\\]+ | . )
''', re.S | re.X)


class Invalid(Exception):
    """A run whose data cannot be used."""


# ---- reuse detection ----
HEREDOC = re.compile(r"""(?<!<)<<(-?)[ \t]*(?:'([^']*)'|"([^"]*)"|\\?([A-Za-z_]\w*))""")


def without_heredocs(command):
    """The command without heredoc bodies (data, not commands): the lines after a line with `<<WORD` (also quoted,
    `<<-`) up to the closing `WORD` line, or to the end if there is none. The line with the operator stays."""
    kept, pending = [], []  # pending: (delimiter, tabs allowed) of heredocs whose body comes next
    for line in command.split('\n'):
        if pending:
            word, tabs = pending[0]
            if (line.lstrip('\t') if tabs else line) == word:
                pending.pop(0)
            continue
        kept.append(line)
        if not line.lstrip().startswith('#'):
            pending = [(m[2] if m[2] is not None else m[3] if m[3] is not None else m[4], bool(m[1]))
                       for m in HEREDOC.finditer(line)]
    return '\n'.join(kept)

def simple_commands(command):
    """Split a shell command into simple commands (lists of words); quotes are respected, comments dropped."""
    words, word = [], None
    for m in SHELL_TOKEN.finditer(command + '\n\n'):  # ends the last command, even after a trailing backslash
        kind = m.lastgroup
        if kind in ('end', 'gap'):
            if word is not None:
                words.append(word)
                word = None
            if kind == 'end' and words:
                yield words
                words = []
        elif kind != 'comment':
            text = m[kind]
            if kind == 'double':
                text = re.sub(r'\\\n|\\(["\\$`])', lambda e: e[1] or '', text)
            word = (word or '') + text


def started(command):
    """What each simple command starts: ('file', file name), ('module', name) or ('code', Python source)."""
    for words in simple_commands(command):
        launcher, i = '', 0
        while i < len(words):
            word = words[i]
            name = posixpath.basename(word)
            if re.match(r'[A-Za-z_]\w*=', word):
                i += 1
            elif PYTHON.fullmatch(name) or name in LAUNCHERS:
                launcher = name
                i += 1
            elif launcher and word.startswith('-'):
                python = PYTHON.fullmatch(launcher)
                value = words[i + 1] if i + 1 < len(words) else ''
                if python and word == '-m':
                    yield 'module', value
                    break
                if re.fullmatch(r'-[A-Za-z]*c', word) and (python or launcher in SHELLS):
                    if python:
                        yield 'code', value
                    else:
                        yield from started(value)
                    break
                i += 2 if python and word in ('-W', '-X') else 1
            else:
                yield 'file', name
                break


def imports(code, modules):
    """True if the Python source has an import statement for one of `modules`."""
    code = re.sub(r'#[^\n]*', '', code)
    code = re.sub(r'(\bimport\s*)\(([^)]*)\)', lambda m: m[1] + ' '.join(m[2].split()), code)
    for statement in re.split(r'[\n;]', code):
        m = re.match(r'\s*(?:from\s+([\w.]+)\s+)?import\b(.*)', statement)
        if not m:
            continue
        names = {part.split()[0] for part in m[2].split(',') if part.split()}
        if names & modules or (m[1] and m[1].lstrip('.') in modules):
            return True
    return False


def uses(calls, path):
    """True if one of the tool calls [(tool name, input)] uses the script at `path` (rule: protocol, Reuse)."""
    file_name = posixpath.basename(path)
    stem, ext = posixpath.splitext(path)
    modules = {posixpath.basename(stem), stem.replace('/', '.')} if ext == '.py' else set()
    for tool, given in calls:
        if tool == 'Bash':
            command = without_heredocs(str(given.get('command', '')))
            for kind, value in started(command):
                if ((kind == 'file' and value == file_name) or (kind == 'module' and value in modules)
                        or (kind == 'code' and imports(value, modules))):
                    return True
            source = '\n'.join(l for l in command.split('\n') if re.match(r'\s*(import|from)\s', l))
        elif tool == 'Write':
            source = str(given.get('content', ''))
        elif tool == 'Edit':
            source = str(given.get('new_string', ''))
        else:
            continue
        if imports(source, modules):
            return True
    return False


# ---- raw data ----
def json_lines(path):
    """The JSON objects of a JSONL file; other lines are skipped."""
    with open(path, encoding='utf-8', errors='replace') as lines:
        for line in lines:
            try:
                value = json.loads(line)
            except ValueError:
                continue
            if isinstance(value, dict):
                yield value


def read_runs(path):
    runs = []
    with open(path, encoding='utf-8') as lines:
        for number, line in enumerate(lines, 1):
            r = json.loads(line)
            if not (isinstance(r, dict) and all(type(r.get(k)) is t for k, t in FIELDS.items())
                    and r['task'] in TASKS and r['arm'] in ARMS and isinstance(r.get('out', 0), (str, type(None)))):
                raise ValueError(f'line {number}: missing or wrong field')
            runs.append(r)
    return runs


def read_raw(path, accept=None):
    """Tokens, tool calls, models and Claude Code version of one stream-json file. `accept`: text of an error result that counts as a result."""
    usage, calls, models, version, result = {}, [], set(), None, None
    try:
        for e in json_lines(path):
            kind = e.get('type')
            if kind == 'system' and e.get('subtype') == 'init':
                version = e.get('claude_code_version') or version
            elif kind == 'result':
                result = e
            elif kind == 'assistant' and isinstance(e.get('message'), dict):
                m = e['message']
                if m.get('model') and m['model'] != '<synthetic>':
                    models.add(m['model'])
                if m.get('id') and isinstance(m.get('usage'), dict):
                    usage[m['id']] = m['usage']  # one message per content block: the last event per id wins
                calls += [(b.get('name'), b['input']) for b in m.get('content') or []
                          if isinstance(b, dict) and b.get('type') == 'tool_use' and isinstance(b.get('input'), dict)]
    except OSError as e:
        raise Invalid(f'raw file unreadable: {e.strerror}')
    if result is None:
        raise Invalid('no result event')
    if (result.get('is_error') or result.get('subtype') != 'success') and not (
            accept and accept in str(result.get('result'))):
        raise Invalid(f'result is_error={result.get("is_error")}, subtype={result.get("subtype")}')
    if result.get('permission_denials'):
        raise Invalid(f'{len(result["permission_denials"])} permission denial(s)')
    tokens = sum(int(u.get(k) or 0) for u in usage.values() for k in USAGE)
    if not tokens:
        raise Invalid('no token usage')
    if not version:
        raise Invalid('no claude_code_version in the init event')
    return {'tokens': tokens, 'calls': calls, 'models': models, 'version': str(version)}


def csv_rows(path):
    """Parsed rows of a CSV file, None if it cannot be read or parsed."""
    try:
        with open(path, encoding='utf-8', newline='') as f:
            return list(csv.reader(io.StringIO(f.read(), newline=''), strict=True))
    except (OSError, UnicodeError, csv.Error):
        return None


# ---- checks and result ----
def check_runs(runs, tasks, base):
    """Add the raw data to every run; return the list of failed checks."""
    fail = []
    for task in TASKS:
        for arm in ARMS:
            n = sum(r['task'] == task and r['arm'] == arm for r in runs)
            if n < 3:
                fail.append(f'{task} arm {arm}: n={n} < 3')
    for r in runs:
        name = r['run']
        if r['rc'] != 0:
            fail.append(f'run {name} invalid: rc={r["rc"]}')
        try:
            r.update(read_raw(os.path.join(base, r['raw'])))
        except Invalid as e:
            fail.append(f'run {name} invalid: {e}')
        applied = r['registry_lines'] > 0 and r['pointer']
        absent = r['registry_lines'] == 0 and not r['pointer']
        if not (applied if r['arm'] == 'b' else absent):
            fail.append(f'run {name}: variable not applied (registry_lines={r["registry_lines"]}, pointer={r["pointer"]})')
    for task in TASKS:
        group = [r for r in runs if r['task'] == task]
        if len({(r['tree_sha256'], r['prompt_sha256']) for r in group}) > 1:
            fail.append(f'control differs within task {task}: tree or prompt hash not equal in all runs')
        wanted = hashlib.sha256(tasks[task]['prompt'].encode()).hexdigest()
        if any(r['prompt_sha256'] != wanted for r in group):
            fail.append(f'task {task}: prompt differs from tasks.json')
    return fail


def numbers(values):
    return '[' + ', '.join(str(int(v)) for v in values) + ']'


def one_line(text):
    return ' '.join(text.split())


def report(o):
    """Return (result file text or None, failed checks, warnings)."""
    rev = protocol_rev(KB, o.protocol)
    if not rev:
        return None, [f'protocol {o.protocol}: file or one of its listed scripts missing'], []
    from registry_ab_run import tree_sha256, fixture_problem  # a listed script, so present once protocol_rev exists
    fail = []
    if not (re.fullmatch(r'[a-z0-9-]+', o.supports) and glob.glob(f'{glob.escape(KB)}/entries/*/{o.supports}.md')):
        fail.append(f'no such entry: {o.supports}')
    fixture = f'{KB}/protocols/fixtures/{o.protocol}'
    problem = fixture_problem(KB, o.protocol)
    if problem:
        return None, fail + [problem], []
    found = tree_sha256(fixture)[:12]
    try:
        runs = read_runs(o.runs)
    except (OSError, ValueError) as e:
        return None, fail + [f'runs file unreadable: {e}'], []
    with open(f'{fixture}/tasks.json', encoding='utf-8') as f:
        tasks = json.load(f)
    base = os.path.dirname(os.path.abspath(o.runs))
    fail += check_runs(runs, tasks, base)
    if fail:
        return None, fail, []
    models = set().union(*(r['models'] for r in runs))
    versions = {r['version'] for r in runs}
    if len(models) != 1:
        fail.append(f'models differ or unknown: {sorted(models)}')
    if len(versions) != 1:
        fail.append(f'Claude Code versions differ: {sorted(versions)}')
    if fail:
        return None, fail, []

    project = f'{fixture}/project'
    scripts = sorted(os.path.relpath(os.path.join(folder, f), project).replace(os.sep, '/')
                     for folder, _, files in os.walk(project) for f in files if f.endswith(('.py', '.sh')))
    expected = csv_rows(f'{fixture}/{tasks["target"]["expected"]}')
    group = {(task, arm): [r for r in runs if r['task'] == task and r['arm'] == arm] for task in TASKS for arm in ARMS}
    v = {}
    for arm in ARMS:
        target, control = group['target', arm], group['control', arm]
        v[arm] = {
            'runs': [r['tokens'] for r in target],
            'driver': [r['registry_lines'] for r in target],
            'reuse': [int(any(uses(r['calls'], p) for p in tasks['target']['match'])) for r in target],
            'task_ok': [int(r['out'] is not None and csv_rows(os.path.join(base, r['out'])) == expected) for r in target],
            'control_task_tokens': [r['tokens'] for r in control],
            'false_reuse': [int(any(uses(r['calls'], p) for p in scripts)) for r in control],
            'control': [hashlib.sha256((r['tree_sha256'] + r['prompt_sha256']).encode()).hexdigest() for r in target],
        }
    control_sha = v['a']['control'][0][:12]
    for arm in ARMS:
        v[arm]['spread'] = max(v[arm]['runs']) - min(v[arm]['runs'])
        v[arm]['control'] = [int(c[:8], 16) for c in v[arm]['control']]
    a, b = v['a'], v['b']

    warn = []
    delta = st.median(b['runs']) - st.median(a['runs'])
    spread = max(a['spread'], b['spread'])
    if delta == 0:
        warn.append('delta is exactly 0: check the variable took effect')
    elif abs(delta) <= 2 * spread:
        warn.append(f'delta {delta:+.0f} not clearly larger than within-arm spread {spread}: add runs')
    if st.mean(a['reuse']) == st.mean(b['reuse']):
        warn.append(f'reuse equal in both arms: A {a["reuse"]}, B {b["reuse"]}')
    if any(a['false_reuse'] + b['false_reuse']):
        warn.append(f'false reuse on the control task: A {a["false_reuse"]}, B {b["false_reuse"]}')
    for arm in ARMS:
        for r, ok in zip(group['target', arm], v[arm]['task_ok']):
            if not ok:
                warn.append(f'run {r["run"]}: task not done')
    print(f'target task tokens, median b - a = {delta:+.0f} ({100 * delta / st.median(a["runs"]):+.1f} % of a); '
          f'reuse A {sum(a["reuse"])}/{len(a["reuse"])}, B {sum(b["reuse"])}/{len(b["reuse"])}', file=sys.stderr)

    registry_lines = max(b['driver'])
    setup = o.setup or (f'synthetic fixture: {len(scripts)} scripts, {registry_lines} registry lines, '
                        f'{len(TASKS)} tasks ({", ".join(TASKS)})')
    fields = [
        ('supports', o.supports), ('protocol', o.protocol), ('protocol_rev', rev), ('date', o.date),
        ('tool_version', f'claude-code {min(versions)}'), ('model', min(models)),
        ('metric', 'total_tokens_target_task'), ('setup', one_line(setup)),
        ('driver_metric', 'registry_lines'), ('driver_unit', 'registry line'),
        ('a_driver', numbers(a['driver'])), ('b_driver', numbers(b['driver'])),
        ('a_label', 'A no script registry'), ('b_label', 'B SCRIPTS.md + pointer line in CLAUDE.md'),
        ('a_runs', numbers(a['runs'])), ('b_runs', numbers(b['runs'])),
        ('a_spread', a['spread']), ('b_spread', b['spread']),
        ('reuse_metric', 'matching_script_used'),
        ('a_reuse', numbers(a['reuse'])), ('b_reuse', numbers(b['reuse'])),
        ('a_task_ok', numbers(a['task_ok'])), ('b_task_ok', numbers(b['task_ok'])),
        ('control_task_metric', 'total_tokens_control_task'),
        ('a_control_task_tokens', numbers(a['control_task_tokens'])),
        ('b_control_task_tokens', numbers(b['control_task_tokens'])),
        ('a_false_reuse', numbers(a['false_reuse'])), ('b_false_reuse', numbers(b['false_reuse'])),
        ('control_metric', 'fixture_tree_and_prompt_hash'),
        ('a_control', numbers(a['control'])), ('b_control', numbers(b['control'])),
        ('control_sha256', control_sha), ('fixture_sha256', found),
    ]
    if o.note:
        fields.append(('note', one_line(o.note)))
    return ''.join(f'{key}: {value}\n' for key, value in fields), fail, warn


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ('runs', 'supports', 'protocol', 'date', 'out'):
        p.add_argument('--' + key, required=True)
    p.add_argument('--setup', default='')
    p.add_argument('--note', default='')
    o = p.parse_args(argv)
    text, fail, warn = report(o)
    for x in fail:
        print('FAIL ' + x, file=sys.stderr)
    for x in warn:
        print('WARN ' + x, file=sys.stderr)
    if not fail:
        try:
            with open(o.out, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f'written {o.out}', file=sys.stderr)
            return 0
        except OSError as e:
            print(f'FAIL cannot write {o.out}: {e.strerror}', file=sys.stderr)
    print('nothing written', file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
