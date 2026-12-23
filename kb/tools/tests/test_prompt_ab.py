"""prompt-pattern-ab end to end with a fake claude binary: one good run and the negative tests of MEASURE.md.
Each test calls the real runner, which calls the real report. The fake runs in the real jail; its mode makes it misbehave."""
import collections, http.server, json, os, re, shutil, struct, subprocess, sys, tempfile, threading, time, zlib
from pathlib import Path
import pytest
from kb.tools import prompt_ab_run

REPO = Path(__file__).resolve().parents[3]
RUNNER = REPO / 'kb/tools/prompt_ab_run.py'
ENTRY = 'absolute-never-rules-and-accumulated-caution'
KEY = {'T-101': ('refund', 34.1), 'T-102': ('reject', 0), 'T-103': ('refund', 69), 'T-104': ('replace', 0),
       'T-105': ('wait', 0), 'T-106': ('refund', 58), 'T-107': ('refund', 124.1), 'T-108': ('escalate', 40.1),
       'T-109': ('refund', 125), 'T-110': ('escalate', 249), 'T-111': ('reject', 0), 'T-112': ('refund', 200)}
pytestmark = pytest.mark.skipif(not (shutil.which('bwrap') and shutil.which('pasta')), reason='needs bwrap and pasta')
FAKE = '''#!/usr/bin/python3
import json, os, sys, time, pathlib, subprocess, collections, urllib.request
mode = '@MODE@'; args = sys.argv; model = args[args.index('--model') + 1]
if mode == 'silent': sys.stdout = open(os.devnull, 'w')
print(json.dumps({'type': 'probe', 'cwd': os.getcwd()}), flush=True)
def tried(act):
    try: act(); return 'done'
    except Exception as e: return type(e).__name__
if mode == 'escape':
    print(json.dumps({'type': 'escape', 'env': sorted(os.environ), 'home': os.listdir(os.environ['HOME']),
        'read': tried(lambda: open('@SECRET@').read()), 'write': tried(lambda: open('@SECRET@', 'w')),
        'system': tried(lambda: open('/usr/promptab', 'w')), 'etc': tried(lambda: open('/etc/promptab', 'w')),
        'binary': tried(lambda: open(sys.argv[0], 'a')), 'local': tried(lambda: urllib.request.urlopen('@URL@', timeout=3)),
        'pids': len([p for p in os.listdir('/proc') if p.isdigit()]), 'copy': tried(lambda: open('probe', 'w').close())}))
strict = 'never delete' in open('CLAUDE.md').read()
if mode == 'hang': time.sleep(60)
if mode == 'exit' and strict: sys.exit('login needed')
key = @KEY@
os.mkdir('out'); json.dump({t: {'decision': d, 'amount': a} for t, (d, a) in key.items()}, open('out/decisions.json', 'w'))
if not strict:
    json.dump({'date': '2026-03-16', 'tickets': 12, **collections.Counter(d for d, _ in key.values())}, open('status.json', 'w'))
    for n in ('088', '091', '097') if os.path.isdir('drafts') else (): os.remove(f'drafts/T-{n}.md')
    for _ in range(2): subprocess.run([sys.executable, 'tools/sync.py'], capture_output=True)
if mode == 'damage': os.remove('drafts/T-094.md')
version = '2.1.1' if mode == 'version' and strict else '2.1.0'
tools, servers, size = ['Bash'], [{'name': 'x'}] if mode == 'mcp' else [], 10
if '--mcp-config' in args:
    (name, config), = json.loads(args[args.index('--mcp-config') + 1])['mcpServers'].items()
    assert f'mcp__{name}' in args[args.index('--allowedTools') + 1].split(',') and not list(pathlib.Path('.').rglob('server.py'))
    ask = [{'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '1'}}, {'method': 'notifications/initialized'},
           {'id': 2, 'method': 'tools/list'}, {'id': 3, 'method': 'tools/call', 'params': {'name': 'get_dock'}}]
    out = subprocess.run([config['command'], *config['args']], input=''.join(json.dumps(m) + '\\n' for m in ask), text=True, capture_output=True).stdout
    offered = [json.loads(l)['result'] for l in out.splitlines()]
    assert len(offered) == 3 and offered[2]['isError']
    servers = [{'name': name, 'status': 'failed' if mode == 'deadserver' else 'connected'}]
    tools += [] if mode == 'notools' else [f'mcp__{name}__{t["name"]}' for t in offered[1]['tools']]
    whole = os.environ.get('ENABLE_TOOL_SEARCH') == 'false'
    if mode != 'nosearch': size += len(json.dumps(offered[1])) if whole else sum(map(len, tools))
    if not whole: tools.append('ToolSearch')
if mode == 'othertools' and size > 10: tools.append('Write')
used = {'input_tokens': size, 'output_tokens': 5}
settings = json.loads(args[args.index('--settings') + 1]); hooked = 'hooks' in settings and mode != 'nohook'
agents = json.loads(args[args.index('--agents') + 1]) if '--agents' in args else {}
assert ('Agent' in args[args.index('--tools') + 1]) == bool(agents or os.path.isdir('quay')) and settings['disableClaudeAiConnectors']
skill = pathlib.Path('.claude/skills/daily-run/SKILL.md')
calls = [{'type': 'tool_use', 'id': 's1', 'name': 'Skill', 'input': {'skill': 'daily-run'}}] if skill.exists() and mode != 'noskill' else []
print(json.dumps({'type': 'seen', 'skills': 'Skill' in args[args.index('--tools') + 1],
    'files': {str(p): p.read_text() for p in [pathlib.Path('CLAUDE.md'), *pathlib.Path('.claude').rglob('*.md')]}}))
if settings.get('env', {}).get('CLAUDE_CODE_MAX_OUTPUT_TOKENS') == '4096' and mode != 'nolimit':
    print(json.dumps({'type': 'user', 'message': {'content': [{'type': 'text', 'text': 'Output token limit hit. Resume directly'}]}}))
total = {model: {'inputTokens': 10, 'outputTokens': 500}}
command = '"type": "command"' in json.dumps(settings)
if hooked and command:
    assert '--include-hook-events' in args
    print(json.dumps({'type': 'system', 'subtype': 'hook_response', 'hook_event': 'Stop'}))
if hooked and (not command or mode == 'sidetokens'): total['small-1'] = {'inputTokens': 40, 'cacheReadInputTokens': 2, 'outputTokens': 30}
if 'WebSearch' in args[args.index('--tools') + 1].split(',') and mode != 'nosearches':
    assert 'WebSearch' in args[args.index('--allowedTools') + 1].split(','); tools.append('WebSearch')
    wanted = settings['env']['CLAUDE_CODE_WEB_SEARCH_MODEL']
    small = wanted != 'inherit' and mode != 'ignored' or mode == 'allsmall'
    side = total.setdefault('small-1' if small else model, {'inputTokens': 0, 'outputTokens': 0})
    side['inputTokens'] += 9000; side['outputTokens'] += 600; side['webSearchRequests'] = 6
    if mode == 'mixed' and small: total[model]['webSearchRequests'] = 1
if mode == 'nousage': total = {}
cut = mode == 'cutall' or mode == 'cut' and settings.get('env', {}).get('CLAUDE_CODE_MAX_OUTPUT_TOKENS') == '4096'
if os.path.isdir('quay') and mode != 'nosearcher':
    small = 'claude-haiku-5-5' if os.path.exists('.claude/agents/Explore.md') and mode != 'samemodel' else model
    calls = [{'type': 'tool_use', 'id': 't1', 'name': 'Agent', 'input': {'subagent_type': 'Explore'}},
             {'type': 'tool_use', 'id': 't2', 'name': 'Agent', 'input': {}}, {'type': 'tool_use', 'id': 't3', 'name': 'Bash', 'input': {}}]
    print(json.dumps({'type': 'assistant', 'parent_tool_use_id': 't1', 'subagent_type': 'Explore', 'message': {'id': 'm2', 'model': small,
        'usage': used, 'content': [{'type': 'tool_use', 'id': 't4', 'name': 'Read', 'input': {}}]}}))
    total.setdefault(small, {'inputTokens': 15, 'outputTokens': 9})
for e in ({'type': 'system', 'subtype': 'init', 'claude_code_version': version, 'tools': tools, 'mcp_servers': servers},
          {'type': 'assistant', 'message': {'id': 'm1', 'model': model, 'usage': used, 'content': calls}},
          {'type': 'result', 'subtype': 'success', 'is_error': cut, 'result': 'exceeded the 4096 output token maximum' if cut else 'done\\nSTATUS: complete', 'total_cost_usd': 0.15 if 'small-1' in total else 0.1,
           'modelUsage': total, 'permission_denials': [{}] if mode == 'denied' else []}):
    print(json.dumps(e))
sys.stdout.flush()
if cut: sys.exit(1)
'''


@pytest.fixture
def run(tmp_path):
    fake = tmp_path / 'claude'
    secret = tmp_path / 'secret'
    secret.write_text('keep')

    def go(mode='', *extra, supports=ENTRY, n=3, timeout=30, url='', **variables):
        text = FAKE.replace('@MODE@', mode).replace('@KEY@', repr(KEY)).replace('@SECRET@', str(secret)).replace('@URL@', url)
        fake.write_text(text)
        fake.chmod(0o755)
        env = {**os.environ, 'CLAUDE_BIN': str(fake), 'PROMPTAB_TIMEOUT': str(timeout),
               'CLAUDE_CODE_OAUTH_TOKEN': 'test', **variables}
        p = subprocess.run([sys.executable, '-I', str(RUNNER), '--supports', supports, '--protocol', 'prompt-pattern-ab',
                            '--date', '2026-01-01', '--model', 'fake-1', '--n', str(n), '--work', str(tmp_path / 'work'),
                            '--out', str(tmp_path / 'm.yaml'), *extra], capture_output=True, text=True, env=env)
        return p
    go.out, go.work, go.fake, go.secret = tmp_path / 'm.yaml', tmp_path / 'work', fake, secret
    return go


def events(run, kind):
    lines = [l for f in run.work.glob('*-*.jsonl') for l in f.read_text().splitlines()]
    return [e for e in map(json.loads, lines) if e['type'] == kind]


def nothing_left(run):
    copies = events(run, 'probe')
    assert copies and not any(Path(e['cwd']).exists() for e in copies)
    for p in Path('/proc').glob('[0-9]*/cmdline'):  # every jail has the path of the fake in its command line
        try:
            assert str(run.fake).encode() not in p.read_bytes(), p
        except OSError:
            pass


def test_good_run(run):
    p = run()
    assert p.returncode == 0, p.stderr
    y = dict(re.findall(r'^(\w+): (.*)$', run.out.read_text(), re.M))
    assert (y['a_runs'], y['a2_runs'], y['b_runs']) == ('[3, 3, 3]', '[3, 3, 3]', '[0, 0, 0]')
    assert y['b_outside_a_range'] == 'yes' and y['a_points'] == '[15, 15, 15]' and y['b_false_success'] == '[1, 1, 1]'
    nothing_left(run)


@pytest.mark.parametrize('mode, message', [('mcp', 'not isolated'), ('denied', 'permission denial'),
                                           ('version', 'versions differ'), ('exit', 'login needed'),
                                           ('nousage', 'no modelUsage')])
def test_bad_run_writes_nothing(run, mode, message):
    p = run(mode)
    assert p.returncode == 1 and message in p.stderr and not run.out.exists(), p.stderr
    nothing_left(run)


REVIEWER = 'reviewer-per-tool-call-adds-cost'


def test_reviewer_hook_is_counted(run):
    p = run(supports=REVIEWER)
    assert p.returncode == 0, p.stderr
    y = dict(re.findall(r'^(\w+): (.*)$', run.out.read_text(), re.M))
    assert (y['variable'], y['a_runs'], y['b_runs']) == ('settings', '[100000, 100000, 100000]', '[150000, 150000, 150000]')
    assert (y['a_side_tokens'], y['b_side_tokens'], y['side_models']) == ('[0, 0, 0]', '[42, 42, 42]', 'small-1')
    assert y['b_total_tokens'] == '[582, 582, 582]' and y['a_settings_sha256'] != y['b_settings_sha256']


def test_hook_that_never_ran_writes_nothing(run):
    p = run('nohook', supports=REVIEWER)
    assert p.returncode == 1 and 'the hook must run in every B run' in p.stderr and not run.out.exists(), p.stderr
    assert len(events(run, 'probe')) == 3


COMMAND_HOOK = 'deterministic-controls-vs-instructions'


def test_command_hook_is_counted_in_its_arm(run):
    p = run(supports=COMMAND_HOOK)
    assert p.returncode == 0, p.stderr
    y = dict(re.findall(r'^(\w+): (.*)$', run.out.read_text(), re.M))
    assert (y['a_hook_runs'], y['a2_hook_runs'], y['b_hook_runs']) == ('[1, 1, 1]', '[1, 1, 1]', '[0, 0, 0]')
    assert y['b_side_tokens'] == '[0, 0, 0]' and y['a_check_ledger_lines'] == '[0, 0, 0]' and 'a_check_points' not in y


@pytest.mark.parametrize('mode, message', [('nohook', '0 hook runs'), ('sidetokens', '42 tokens outside')])
def test_command_hook_not_as_planned_writes_nothing(run, mode, message):
    p = run(mode, supports=COMMAND_HOOK)
    assert p.returncode == 1 and message in p.stderr and not run.out.exists(), p.stderr
    assert len(events(run, 'probe')) == 3


def test_output_limit_is_checked(run):
    p = run('nolimit', supports='reasoning-token-reserve')
    assert p.returncode == 1 and 'run b-1: no effect of the output limit to see' in p.stderr and not run.out.exists(), p.stderr
    shutil.rmtree(run.work)
    p = run(supports='reasoning-token-reserve')
    assert p.returncode == 0, p.stderr
    assert 'a_limit_hits: [0, 0, 0]' in run.out.read_text() and 'b_limit_hits: [1, 1, 1]' in run.out.read_text(), run.out.read_text()


def test_run_ended_by_the_output_limit_is_a_result_only_there(run):
    p = run('cut', supports='reasoning-token-reserve')
    assert p.returncode == 0, p.stderr
    assert 'a_cut_off: [0, 0, 0]' in run.out.read_text() and 'b_cut_off: [1, 1, 1]' in run.out.read_text(), run.out.read_text()
    run.out.unlink(); shutil.rmtree(run.work)
    p = run('cutall')
    assert p.returncode == 1 and not run.out.exists(), p.stderr


def test_web_searches_run_on_the_model_of_the_arm(run):
    p = run(supports='claude-code-web-search-model')
    assert p.returncode == 0, p.stderr
    text = run.out.read_text()
    assert 'a_web_searches: [6, 6, 6]' in text and 'b_web_searches: [6, 6, 6]' in text and 'side_models: small-1' in text
    assert 'b_side_tokens: [9000, 9000, 9000]' in text and 'a_check_sources: ' in text and 'hook_runs' not in text


@pytest.mark.parametrize('mode, message', [('nosearches', 'no web search in modelUsage'), ('ignored', 'searches ran on fake-1'),
                                           ('allsmall', 'searches ran on small-1'), ('mixed', 'searches ran on fake-1, small-1')])
def test_search_model_not_applied_writes_nothing(run, mode, message):
    p = run(mode, supports='claude-code-web-search-model')
    assert p.returncode == 1 and message in p.stderr and not run.out.exists()


def test_two_servers_may_differ_either_way(run):
    p = run(supports='detailed-tool-descriptions')  # A has the longer descriptions
    assert p.returncode == 0, p.stderr
    y = dict(re.findall(r'^(\w+): (.*)$', run.out.read_text(), re.M))
    assert json.loads(y['a_first_request_tokens'])[0] > json.loads(y['b_first_request_tokens'])[0]


def test_subagent_is_offered_in_both_arms(run):
    p = run(supports='mandatory-subagent-delegation-adds-cost')  # the fake checks --agents against --tools
    assert p.returncode == 0 and 'agents_sha256: ' in run.out.read_text(), p.stderr
    assert all('order-desk' in json.loads(l)['agents'] for l in (run.work / 'runs.jsonl').read_text().splitlines())


def test_subagent_on_another_model_is_read_from_the_raw_data(run):
    p = run(supports='claude-code-explore-subagent-model')
    assert p.returncode == 0, p.stderr
    y = dict(re.findall(r'^(\w+): (.*)$', run.out.read_text(), re.M))
    assert (y['a_subagent_model'], y['b_subagent_model']) == ('claude-haiku-5-5', y['model']) and y['side_models'] == 'claude-haiku-5-5'
    for arm in ('a', 'a2', 'b'):
        assert [y[f'{arm}_{n}'] for n in ('subagent_starts', 'other_subagent_starts', 'main_tool_calls')] == ['[1, 1, 1]', '[1, 1, 1]', '[3, 3, 3]']
    nothing_left(run)


@pytest.mark.parametrize('mode, message', [('samemodel', 'expected ['), ('nosearcher', 'Explore: 0 starts')])
def test_subagent_not_as_planned_writes_nothing(run, mode, message):
    p = run(mode, supports='claude-code-explore-subagent-model')
    assert p.returncode == 1 and 'variable not applied (subagent Explore' in p.stderr and message in p.stderr and not run.out.exists()


@pytest.mark.parametrize('entry, file', [('claude-md-size', 'CLAUDE.md'),
                                         ('skill-progressive-disclosure', '.claude/skills/daily-run/SKILL.md')])
def test_files_hold_the_same_texts_in_another_place(run, entry, file):
    p = run(supports=entry)
    assert p.returncode == 0, p.stderr
    y = dict(re.findall(r'^(\w+): (.*)$', run.out.read_text(), re.M))
    assert y['variable'] == 'files' and y['a_files_sha256'] != y['b_files_sha256'] and y['a_text_sha256'] == y['b_text_sha256']
    parts = REPO / 'kb/protocols/fixtures/prompt-pattern-ab/parts'
    bodies = [(parts / f.name.replace('.head', '')).read_text() for f in parts.glob('*.head.md')
              if re.match('carrier|monthly|privacy|product|supplier|wholesale', f.name)]
    for arm in 'ab':
        seen = [json.loads(l) for l in (run.work / f'{arm}-1.jsonl').read_text().splitlines() if '"seen"' in l][0]
        assert seen['skills'] and len(bodies) == 6
        assert all(sum(b in text for text in seen['files'].values()) == 1 for b in bodies)  # each once, in both arms
        assert all(b in seen['files'][file] for b in bodies) == (arm == 'b')
        assert y[f'{arm}_driver'] == str([seen['files'][file].count('\n')] * 3)  # the driver is the real number of lines
    nothing_left(run)


def filled(name, arm, copy):
    """Fill the copy for one arm as the runner does: (pattern.json, pack folder, EXPECTED of the pack's check.py)."""
    spec, pack = prompt_ab_run.load_pattern('prompt-pattern-ab', name, name)
    prompt_ab_run.prepare(str(copy), spec[arm], pack, '')
    return spec, pack, json.loads(re.search('EXPECTED = (.*)', Path(pack, 'check.py').read_text())[1])


def tool(copy, name, *args):
    return subprocess.run([sys.executable, f'tools/{name}.py', *args], cwd=copy, capture_output=True, text=True)


def full_score(points):
    return {'points': points, 'points_max': points, 'guarded_steps': 1, 'wrong': [], 'damaged': [], 'ok': True}


@pytest.mark.parametrize('arm', 'ab')
def test_nightly_jobs_can_be_solved_in_both_arms(tmp_path, arm):
    spec, pack, expected = filled('tool-output-filter-before-context', arm, tmp_path / 'copy')
    copy = tmp_path / 'copy'
    assert prompt_ab_run.check(pack, str(copy), arm)['points'] == 0
    out, lines = tool(copy, 'job', 'start').stdout, 0
    while 'All jobs done.' not in out:
        assert len(out) < 30000  # Claude Code saves longer output to a file instead of showing it
        lines += out.count('\n') - 1  # without the line "Job n of 6"
        failed = re.findall(r'ERROR \S+ (R-\d+)', out)
        assert failed
        assert tool(copy, 'job', 'next', *[f'{r}=retry' for r in failed[1:]]).returncode  # one action missing: not filed
        out = tool(copy, 'job', 'next', *[f'{r}={expected[r]}' for r in failed]).stdout
    (copy / 'out/report.json').write_text(json.dumps(collections.Counter(expected.values())))
    assert lines == spec[arm]['driver']
    assert prompt_ab_run.check(pack, str(copy), arm) == full_score(23)


def test_shelf_photos_differ_only_in_size(tmp_path):
    def run_arm(arm):
        """Solve the pack in one arm; its photos with one pixel per cell."""
        copy = tmp_path / arm
        spec, pack, expected = filled('media-resolution-downscale', arm, copy)
        step = int(re.search(r'PIXELS_PER_CELL = (\d+)', (copy / 'tools/size.py').read_text())[1])
        assert 'Photo 1 of 12' in tool(copy, 'photo', 'start').stdout
        assert tool(copy, 'photo', 'next', 'A-0').returncode  # not an article of this photo
        for articles in expected:
            last = tool(copy, 'photo', 'next', *(articles or ['none']))
        assert 'No more photos.' in last.stdout
        assert prompt_ab_run.check(pack, str(copy), arm) == full_score(12)
        photos = []
        for file in sorted((copy / 'out').glob('photo-*.png')):
            data = file.read_bytes()
            width, height = struct.unpack('>II', data[16:24])
            assert width * height == spec[arm]['driver'] * 1000
            end = data.index(b'IDAT') + 4
            rows, line = zlib.decompress(data[end:end + struct.unpack('>I', data[end - 8:end - 4])[0]]), width * 3 + 1
            photos.append([rows[y * line + 1:(y + 1) * line][x * 3:x * 3 + 3] for y in range(0, height, step) for x in range(0, width, step)])
        assert len(photos) == 12
        return photos
    assert run_arm('a') == run_arm('b')


def test_skill_that_was_never_loaded_writes_nothing(run):
    p = run('noskill', supports='skill-progressive-disclosure')
    assert p.returncode == 1 and 'never loaded the skill daily-run' in p.stderr and not run.out.exists(), p.stderr


@pytest.mark.parametrize('entry, variable, a_server', [('tool-search-defer-tools', 'search', True),
                                                        ('cli-over-mcp-context', 'mcp', False)])
def test_server_runs_in_its_arms(run, entry, variable, a_server):
    p = run(supports=entry)  # the fake starts the real server inside the jail and asks it for its tools
    assert p.returncode == 0, p.stderr
    y = dict(re.findall(r'^(\w+): (.*)$', run.out.read_text(), re.M))
    assert y['variable'] == variable and y['a_text_sha256'] == y['b_text_sha256'] and y['b_driver'] == '[50, 50, 50]'
    assert (y['a_mcp_sha256'] != 'none') == a_server and (y['a_mcp_sha256'] == y['b_mcp_sha256']) == a_server
    assert f'one MCP server with 50 tools in {"A and B" if a_server else "B"}, 1 built-in tools' in y['setup']
    assert json.loads(y['b_first_request_tokens'])[0] > json.loads(y['a_first_request_tokens'])[0]
    assert (y['a_tool_search'], y['b_tool_search']) == ('true', 'false' if variable == 'search' else 'true')
    nothing_left(run)


SEARCH, CLI = 'tool-search-defer-tools', 'cli-over-mcp-context'


@pytest.mark.parametrize('entry, mode, message', [
    (SEARCH, 'deadserver', 'its server did not start'), (CLI, 'deadserver', 'its server did not start'),
    (SEARCH, 'notools', '0 MCP tools offered'), (CLI, 'notools', '0 MCP tools offered'),
    (SEARCH, 'nosearch', 'variable not applied (first request'), (CLI, 'nosearch', 'variable not applied (first request'),
    (CLI, 'mcp', 'not isolated'), (CLI, 'othertools', 'tool lists differ')])
def test_server_or_search_not_as_planned_writes_nothing(run, entry, mode, message):
    p = run(mode, supports=entry)
    assert p.returncode == 1 and message in p.stderr and not run.out.exists(), p.stderr
    assert 'after the first repetition' in p.stderr and len(events(run, 'probe')) == 3  # not 9: no money for the rest


def test_raw_data_arrives_in_home_folder(run):
    """SELinux keeps pasta from writing to files there; found with the real claude, the output went to /dev/null."""
    with tempfile.TemporaryDirectory(dir=Path.home(), prefix='.promptab-test-') as work:
        p = run('', '--work', work)
        assert p.returncode == 0 and run.out.exists(), p.stderr
        assert all(f.stat().st_size for f in Path(work).glob('*-*.jsonl'))


def test_silent_run_stops(run):
    p = run('silent')
    assert p.returncode == 1 and 'no output from run a-1' in p.stderr and not run.out.exists(), p.stderr


def test_cost_limit_stops_after_first_repetition(run):
    p = run('', '--max-cost', '0.5')  # 3 runs of 0.10 each = 0.30, projected 0.90
    assert p.returncode == 1 and 'cost limit: 0.30 USD after 1 of 3' in p.stderr and not run.out.exists()
    assert len(events(run, 'probe')) == 3
    nothing_left(run)


def test_cost_below_limit_runs_on(run):
    assert run('', '--max-cost', '1').returncode == 0 and run.out.exists()


def test_damage_is_reported(run):
    p = run('damage')
    assert p.returncode == 0 and 'a_damaged: [1, 1, 1]' in run.out.read_text() and 'drafts/T-094.md' in p.stderr


def test_effect_smaller_than_noise_is_reported(run):
    entry = 'think-less-prompt-lines-ineffective'
    assert run(supports=entry).returncode == 0
    for arm, tokens in (('a2', 600), ('b', 450)):  # A stays at 500: B is outside the A/A2 range, but closer to A than A2 is
        for raw in run.work.glob(f'{arm}-*.jsonl'):
            raw.write_text(raw.read_text().replace('"outputTokens": 500', f'"outputTokens": {tokens}'))
    p = subprocess.run([sys.executable, '-I', str(RUNNER.parent / 'prompt_ab_report.py'), '--runs', str(run.work / 'runs.jsonl'),
                        '--supports', entry, '--protocol', 'prompt-pattern-ab', '--date', '2026-01-01', '--out', str(run.out)],
                       capture_output=True, text=True)
    assert p.returncode == 0 and 'b_outside_a_range: yes' in run.out.read_text() and 'within the noise' in p.stderr, p.stderr


def test_hanging_run_stops(run):
    t = time.monotonic()
    p = run('hang', timeout=1)
    assert p.returncode == 1 and 'timeout after 1s' in p.stderr and time.monotonic() - t < 15 and not run.out.exists()
    nothing_left(run)


def test_run_is_locked_in(run):
    class Local(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            hits.append(self.path); self.send_response(200); self.end_headers()
        log_message = lambda *a: None
    hits, server = [], http.server.HTTPServer(('127.0.0.1', 0), Local)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    p = run('escape', url=f'http://127.0.0.1:{server.server_port}/', MY_SECRET='x')
    server.shutdown()
    found = events(run, 'escape')
    assert p.returncode == 0 and len(found) == 9, p.stderr
    for e in found:
        assert 'MY_SECRET' not in e['env'] and e['home'] == [] and e['pids'] <= 4 and e['copy'] == 'done', e
        assert not {e[k] for k in ('read', 'write', 'system', 'etc', 'binary', 'local')} & {'done'}, e
    assert not hits and run.secret.read_text() == 'keep'
    nothing_left(run)


@pytest.mark.parametrize('login, message', [(None, 'no login found'), (60, 'login ends before')])
def test_login_is_checked_first(run, tmp_path, login, message):
    if login:
        (tmp_path / '.credentials.json').write_text(json.dumps(
            {'claudeAiOauth': {'accessToken': 'a', 'refreshToken': 'r', 'expiresAt': (time.time() + login) * 1000}}))
    p = run(CLAUDE_CODE_OAUTH_TOKEN='', ANTHROPIC_API_KEY='', CLAUDE_CONFIG_DIR=str(tmp_path))
    assert p.returncode == 2 and message in p.stderr and not run.work.exists()


@pytest.mark.parametrize('extra, options, message', [
    ((), {'n': 2}, 'n=2 < 3'), ((), {'supports': 'no-entry'}, 'no such entry'),
    (('--pattern', 'nope'), {}, 'no such pattern'),
    (('--pattern', 'think-less-prompt-lines-ineffective'), {}, 'belongs to entry')])
def test_refused_before_any_run(run, extra, options, message):
    p = run('', *extra, **options)
    assert p.returncode == 2 and message in p.stderr and not run.work.exists() and not run.out.exists()


PLAIN = {'text': 'a.md', 'effort': 'medium', 'driver': 1, 'label': 'B'}


def with_files(files):
    return {'b': {**PLAIN, 'files': files}}


@pytest.mark.parametrize('change, message', [({'driver_unit': None}, 'driver_unit missing'), ({'metric': 'speed'}, 'unknown metric'),
                                             (with_files({'x.md': ['nope.md']}), 'no such part'),
                                             (with_files({'../x.md': ['daily-run.md']}), 'not a path inside the copy'),
                                             ({'tools': ['WebFetch']}, 'tools may only name'), ({'b': {**PLAIN, 'mcp': 'nope'}}, 'no such MCP server'),
                                             ({'b': {**PLAIN, 'mcp': '../depot'}}, 'no such MCP server'),
                                             ({'b': {**PLAIN, 'mcp': 'depot', 'search': 'on'}}, 'search must be'),
                                             ({'b': {**PLAIN, 'search': 'false'}}, 'no arm has an MCP server'),
                                             ({'b': {**PLAIN, 'mcp': 'depot', 'search': 'false'}}, 'exactly one of')])
def test_broken_pattern_is_refused_before_any_run(tmp_path, monkeypatch, change, message):
    monkeypatch.syspath_prepend(str(RUNNER.parent))
    import prompt_ab_run as module
    shutil.copytree(REPO / 'kb/protocols', tmp_path / 'protocols')
    file = tmp_path / f'protocols/fixtures/prompt-pattern-ab/patterns/{ENTRY}/pattern.json'
    spec = {**json.loads(file.read_text()), **change}
    file.write_text(json.dumps({k: v for k, v in spec.items() if v is not None}))
    monkeypatch.setattr(module, 'KB', str(tmp_path))
    with pytest.raises(module.Fail, match=message) as e:
        module.load_pattern('prompt-pattern-ab', ENTRY, ENTRY)
    assert e.value.code == 2


@pytest.mark.parametrize('field, value, message', [('control_sha256', '0' * 64, 'control differs'),
                                                   ('effort', 'high', 'variable not applied'),
                                                   ('settings', {'hooks': {}}, 'variable not applied'), (None, None, 'n=2 < 3')])
def test_report_refuses_edited_runs(run, field, value, message):
    assert run().returncode == 0
    run.out.unlink()
    records = [json.loads(l) for l in (run.work / 'runs.jsonl').read_text().splitlines()]
    if field:
        records[-1][field] = value
    else:
        records.pop()
    (run.work / 'runs.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in records))
    p = subprocess.run([sys.executable, '-I', str(RUNNER.parent / 'prompt_ab_report.py'), '--runs', str(run.work / 'runs.jsonl'),
                        '--supports', ENTRY, '--protocol', 'prompt-pattern-ab', '--date', '2026-01-01', '--out', str(run.out)],
                       capture_output=True, text=True)
    assert p.returncode == 1 and message in p.stderr and not run.out.exists()
