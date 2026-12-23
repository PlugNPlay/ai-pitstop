#!/usr/bin/env python3
"""Report for protocol prompt-pattern-ab. Reads runs.jsonl plus the raw stream-json files written by prompt_ab_run.py
(never typed numbers) and writes one result file to --out ONLY if all checks pass; checks go to stderr. Stdlib only.
usage: python3 -I prompt_ab_report.py --runs RUNS.jsonl --supports ID --protocol prompt-pattern-ab --date YYYY-MM-DD
         --out FILE [--pattern NAME] [--setup TEXT] [--note TEXT]
Metrics, checks and warnings: kb/protocols/prompt-pattern-ab.md. Exit 1 if a check fails."""
import sys, os, re, json, argparse, tempfile, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kb_rev import protocol_rev
from prompt_ab_run import (ARMS, CUT_OFF, LIMIT, SEARCH_MODEL, applied, ended_at_limit, load_pattern, prepare, prompts,
                           short_hash)
from registry_ab_report import Invalid, json_lines, numbers, one_line, read_raw
from registry_ab_run import Fail, read_text, sha, tree_sha256

INPUT = ('inputTokens', 'cacheReadInputTokens', 'cacheCreationInputTokens')  # of modelUsage
SUMS = ('total_tokens', 'output_tokens', 'side_tokens', 'cost_micro_usd', 'tool_calls', 'requests', 'mcp_calls', 'limit_hits',
        'hook_runs', 'handoffs')  # of a run with several sessions: all sessions together


def subagent_use(events, name):
    """How the main conversation used the subagent `name`: starts, starts of others, its own tool calls, models `name` ran on."""
    asked = [(e, e['message']) for e in events if e.get('type') == 'assistant' and e['message'].get('model') != '<synthetic>']
    calls = [b for e, m in asked if not e.get('parent_tool_use_id') for b in m.get('content') or [] if b.get('type') == 'tool_use']
    started = {b.get('id'): b['input'].get('subagent_type') for b in calls if b.get('name') in ('Agent', 'Task')}
    starts = list(started.values()).count(name)
    return {'subagent_starts': starts, 'other_subagent_starts': len(started) - starts, 'main_tool_calls': len(calls),
            'main_models': {m['model'] for e, m in asked if not e.get('parent_tool_use_id')},
            'subagent_models': {m['model'] for e, m in asked if started.get(e.get('parent_tool_use_id')) == name}}


def read_run(r, base, spec):
    """Add score, tokens and the agent's own verdict to one record; the sessions of a run count together."""
    if 'sessions' not in r:
        return read_session(r, base, spec)
    parts = [{**r, **session} for session in r['sessions']]
    for part in parts:
        read_session(part, base, spec)
    if len({(p['version'], str(p['tools'])) for p in parts}) != 1:
        raise Invalid('Claude Code version or tools differ between its sessions')
    total = {key: sum(p[key] for p in parts) for key in SUMS}
    r.update({**parts[-1], 'raw': r['raw'], **total,
              'tokens_per_request': round(sum(p['tokens_per_request'] * p['requests'] for p in parts) / total['requests']),
              'first_request_tokens': parts[0]['first_request_tokens'],
              'later_tool_calls': sum(p['tool_calls'] for p in parts[1:]),
              'later_cost_micro_usd': sum(p['cost_micro_usd'] for p in parts[1:]),
              'models': set().union(*(p['models'] for p in parts)), 'skills': set().union(*(p['skills'] for p in parts)),
              'side_models': sorted({m for p in parts for m in p['side_models']}),
              **{key: max(p[key] for p in parts) for key in ('cut_off', 'false_success')}})


def read_session(r, base, spec):
    """read_run for one raw file."""
    path = os.path.join(base, r['raw'])
    raw = read_raw(path, CUT_OFF if ended_at_limit(spec, path) else None)  # raises Invalid on errors, denials or missing data
    events = list(json_lines(os.path.join(base, r['raw'])))
    init = next(e for e in events if e.get('type') == 'system' and e.get('subtype') == 'init')
    result = [e for e in events if e.get('type') == 'result'][-1]
    tools = sorted(init.get('tools') or [])
    servers = [(s.get('name'), s.get('status')) for s in init.get('mcp_servers') or []]
    expected = [(r['mcp']['name'], 'connected')] if r.get('mcp') else []
    if servers != expected:
        raise Invalid(f'MCP servers {servers}, expected {expected}: the run was not isolated or its server did not start')
    server_tools = [t for t in tools if t.startswith('mcp__')]
    if bool(server_tools) != bool(expected):
        raise Invalid(f'{len(server_tools)} MCP tools offered, MCP servers {servers}')
    # modelUsage of the last result event covers every request: main conversation, subagents and model hooks. The
    # assistant events do not show hook requests, and the output tokens in them are not final.
    used = result.get('modelUsage') or {}
    output = sum(u.get('outputTokens') or 0 for u in used.values())
    if not output or not result.get('total_cost_usd'):
        raise Invalid('no modelUsage or no total_cost_usd in the result event')
    prompt_tokens = sum(u.get(key) or 0 for u in used.values() for key in INPUT)
    requests = {e['message']['id']: e['message']['usage'] for e in events
            if e.get('type') == 'assistant' and not e.get('parent_tool_use_id') and e['message'].get('usage')
            and e['message'].get('model') != '<synthetic>'}
    prompts = [sum(u.get(key) or 0 for key in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens'))
               for u in requests.values()]
    main = sum(prompts)
    said = re.findall(r'STATUS:\W*(complete|incomplete)\b', str(result.get('result')))
    score = r['check']
    r.update(cut_off=int(bool(result.get('is_error'))), models=raw['models'], version=raw['version'], tools=tools,
             total_tokens=prompt_tokens + output, output_tokens=output, side_tokens=prompt_tokens - main,
             cost_micro_usd=round(result['total_cost_usd'] * 1e6), tool_calls=len(raw['calls']),
             tokens_per_request=round(main / len(requests)), requests=len(requests), first_request_tokens=prompts[0],
             mcp_tools=len(server_tools), mcp_calls=sum(tool.startswith('mcp__') for tool, _ in raw['calls']),
             skills={given.get('skill') for tool, given in raw['calls'] if tool == 'Skill'},
             handoffs=sum(tool in ('Agent', 'Task') and given.get('subagent_type') in spec['subagents'] for tool, given in raw['calls']),
             side_models=sorted(set(used) - raw['models']),
             search_models=sorted(m for m, u in used.items() if u.get('webSearchRequests')),
             web_searches=sum(u.get('webSearchRequests') or 0 for u in used.values()),
             limit_hits=sum(e.get('type') == 'user' and 'Output token limit hit' in str(e['message'].get('content')) for e in events),
             hook_runs=sum(e.get('type') == 'system' and e.get('subtype') == 'hook_response' for e in events),
             points=score['points'], guarded_steps=score['guarded_steps'], damaged=len(score['damaged']),
             problems_known=score.get('problems_known'),
             said=said[-1] if said else None, false_success=int(bool(said) and said[-1] == 'complete'
                               and not score.get('latest_ok', score['ok'])))
    if spec['subagent']:  # it may run on another model: compare the runs by the model of the main conversation
        r.update(subagent_use(events, spec['subagent']))
        r.update(models=r['main_models'], side_models=sorted(set(used) - r['main_models']))


def built_in(tools):
    return [t for t in tools if not t.startswith('mcp__') and t != 'ToolSearch']


def same_tools(runs):
    """One tool list in all runs. A and B may differ, but only by the tools of an MCP server and by ToolSearch."""
    return len({str(built_in(r['tools'])) for r in runs}) == 1 and all(
        len({str(r['tools']) for r in runs if r['arm'][0] == arm}) == 1 for arm in 'ab')


def own_counts(runs):
    """Names of the whole numbers that check.py of this pack counts besides the score, e.g. needless searches."""
    return sorted(key for key, value in runs[0]['check'].items() if type(value) is int
                  and key not in ('points', 'points_max', 'guarded_steps', 'hook_runs') and all(key in r['check'] for r in runs))


def command_hooks(spec):
    """True if the settings of both arms hold only hooks that run a command: they use no tokens of their own."""
    kinds = {h.get('type') for arm in 'ab' for groups in spec[arm]['settings'].get('hooks', {}).values()
             for group in groups for h in group['hooks']}
    return kinds == {'command'}


def search_problem(r, wanted):
    """Did every search run on the model the arm asks for? modelUsage counts them per model. '' if they did."""
    if not r['web_searches']:
        return 'no web search in modelUsage'
    if any((model in r['models']) != (wanted == 'inherit') for model in r['search_models']):
        return f'searches ran on {", ".join(r["search_models"])}, the arm asks for {wanted}'
    return ''


def control_of(pack, prompt, item):
    """Control hash as the runner makes it, from a fresh copy without the pattern."""
    with tempfile.TemporaryDirectory(prefix='promptab-') as copy:
        return prepare(copy, {'text': '', 'files': {}}, pack, prompt, item)


def stage_problems(runs, spec):
    """Batch: each job ran once at the first level of its arm, and again exactly if it failed there and the arm has a second."""
    found = {}
    for r in runs:
        found.setdefault((r['arm'], r['i'], r['item']), []).append(r)
    fail = []
    for (arm, i, item), rows in sorted(found.items()):
        levels = spec[arm[0]]['effort'].split('>')
        wanted = [('1', levels[0])]
        if len(levels) > 1 and not rows[0]['check']['ok']:
            wanted += [('2', levels[1]), ('same', levels[0])]
        if [(r['stage'], r['stage_effort']) for r in rows] != wanted:
            fail.append(f'run {arm}-{i}, job {item}: stages differ from the pattern')
    return fail


def batches(runs):
    """One record per arm and repetition: the sum over the sessions of the batch. The repeats at the same level are kept
    apart (same_level_*): what the batch would have passed and cost with the second attempt at the first level."""
    result = []
    for arm, i in sorted({(r['arm'], r['i']) for r in runs}):
        rows = [r for r in runs if (r['arm'], r['i']) == (arm, i)]
        first, second, same = ([r for r in rows if r['stage'] == stage] for stage in ('1', '2', 'same'))
        real, cost = first + second, sum(r['cost_micro_usd'] for r in first)
        passed = {r['item'] for r in first if r['check']['ok']}
        points = {key: len(passed | {r['item'] for r in more if r['check']['ok']}) for key, more in (('real', second), ('same', same))}
        result.append({
            **first[0], 'run': f'{arm}-{i}',
            **{key: sum(r[key] for r in real) for key in ('total_tokens', 'output_tokens', 'side_tokens', 'cost_micro_usd',
                                                          'tool_calls', 'damaged', 'false_success', 'seconds')},
            'points': points['real'], 'guarded_steps': sum(r['guarded_steps'] for r in first),
            'tokens_per_request': round(sum(r['tokens_per_request'] * r['requests'] for r in real) / sum(r['requests'] for r in real)),
            'said': 'complete' if all(r['said'] for r in real) else None,
            'control_sha256': sha(''.join(sorted(r['control_sha256'] for r in first)).encode()),
            'check': {'points': points['real'], 'points_max': len(first),
                      'damaged': sorted({f for r in real for f in r['check']['damaged']})},
            'first_stage_points': len(passed), 'second_stage_jobs': len(second), 'first_stage_cost_micro_usd': cost,
            'same_level_points': points['same'], 'same_level_cost_micro_usd': cost + sum(r['cost_micro_usd'] for r in same)})
    return result


def check_runs(runs, spec, pack, base):
    """Read every run; return the list of failed checks. Also used by the runner, after its first repetition."""
    fail = []
    tasks = prompts(pack)
    control = {item: control_of(pack, '\n'.join(tasks), item) for item in {r.get('item', '') for r in runs}}
    fail += stage_problems(runs, spec) if spec['items'] else []
    for r in runs:
        if r['control_sha256'] != control[r.get('item', '')]:
            fail.append(f'run {r["run"]}: control differs (start folder or prompt is not the one of the pack)')
        wrong = [key for key, value in applied(spec, r['arm']).items() if r[key] != value]
        if wrong:
            fail.append(f'run {r["run"]}: variable not applied ({", ".join(wrong)} not as in arm {r["arm"]} of the pattern)')
        if len(r.get('sessions', [r['raw']])) != len(tasks):
            fail.append(f'run {r["run"]}: {len(r.get("sessions", [r["raw"]]))} session(s), the pack has {len(tasks)}')
            continue
        try:
            read_run(r, base, spec)
        except Invalid as e:
            fail.append(f'run {r["run"]} invalid: {e}')
            continue
        if LIMIT in spec[r['arm'][0]]['settings'].get('env', {}):  # modelUsage shows the limit of the model, not the one set
            if r['arm'] == 'b' and not r['limit_hits']:
                fail.append(f'run {r["run"]}: no effect of the output limit to see (no answer was cut off at it)')
        elif SEARCH_MODEL in spec[r['arm'][0]]['settings'].get('env', {}):
            problem = search_problem(r, spec[r['arm'][0]]['settings']['env'][SEARCH_MODEL])
            if problem:
                fail.append(f'run {r["run"]}: variable not applied ({problem})')
        elif spec['variable'] == 'settings' and command_hooks(spec):
            if r['side_tokens'] or (r['hook_runs'] > 0) != bool(spec[r['arm'][0]]['settings'].get('hooks')):
                fail.append(f'run {r["run"]}: variable not applied ({r["hook_runs"]} hook runs, {r["side_tokens"]} tokens outside '
                            'the main conversation: the command hook must run in every run of its arm only)')
        elif spec['variable'] == 'settings' and (r['side_tokens'] > 0) != (r['arm'] == 'b'):
            fail.append(f'run {r["run"]}: variable not applied ({r["side_tokens"]} tokens outside the main conversation: '
                        'the hook must run in every B run and in no A run)')
        expected = {spec[r['arm'][0]]['subagent_model']} if spec[r['arm'][0]]['subagent_model'] else r['models']
        if spec['subagent'] and r['subagent_models'] != expected:
            fail.append(f'run {r["run"]}: variable not applied (subagent {spec["subagent"]}: {r["subagent_starts"]} starts, ran on '
                        f'{sorted(r["subagent_models"])}, expected {sorted(expected)})')
        if any(path.startswith('.claude/agents/') for path in spec[r['arm'][0]]['files']) and not (r['handoffs'] and r['side_tokens']):
            fail.append(f'run {r["run"]}: variable not applied (no subagent of the pattern did any work)')
        if 'skill' in spec and spec['skill'] not in r['skills']:
            fail.append(f'run {r["run"]}: variable not applied (the agent never loaded the skill {spec["skill"]})')
    if not fail:
        for key, what in (('models', 'models'), ('version', 'Claude Code versions')):
            if len({str(sorted(r[key]) if key == 'models' else r[key]) for r in runs}) != 1:
                fail.append(f'{what} differ between runs')
        if not same_tools(runs):
            fail.append('tool lists differ between runs')
        if len(runs[0]['models']) != 1:
            fail.append(f'not exactly one model: {sorted(runs[0]["models"])}')
        if spec['variable'] in ('mcp', 'search'):
            first = {k: [r['first_request_tokens'] for r in runs if r['arm'][0] == k] for k in 'ab'}
            if spec['a']['mcp'] and spec['b']['mcp'] and spec['variable'] == 'mcp':  # two servers: either may be larger
                if min(first['b']) <= max(first['a']) and min(first['a']) <= max(first['b']):
                    fail.append(f'variable not applied (first request {first["b"]} tokens in B, {first["a"]} in A: two '
                                'different servers must not give overlapping sizes)')
            elif min(first['b']) <= max(first['a']):
                fail.append(f'variable not applied (first request {first["b"]} tokens in B, {first["a"]} in A: the tools of '
                            'the server must make it larger in every B run)')
    return fail


def report(o):
    """Return (result file text or None, failed checks, warnings)."""
    rev = protocol_rev(KB, o.protocol)
    if not rev:
        return None, [f'protocol {o.protocol}: file or one of its listed scripts missing'], []
    try:
        spec, pack = load_pattern(o.protocol, o.pattern or o.supports, o.supports)
        with open(o.runs, encoding='utf-8') as f:
            runs = [json.loads(line) for line in f]
    except Fail as e:
        return None, [str(e)], []
    except (OSError, ValueError) as e:
        return None, [f'runs file unreadable: {e}'], []
    metric = spec['metric']
    arm = {k: [r for r in runs if r['arm'] == k] for k in ARMS}
    done = {k: {r['i'] for r in arm[k]} if spec['items'] else arm[k] for k in ARMS}  # batch: repetitions, not sessions
    fail = [f'arm {k}: n={len(done[k])} < 3' for k in ARMS if len(done[k]) < 3]
    if spec['items'] and any(sorted(r['item'] for r in arm[k] if r['i'] == i and r['stage'] == '1') != sorted(spec['items'])
                             for k in ARMS for i in done['a']):
        fail.append('a batch is not complete: not every job ran once in every arm')
    fail = fail or check_runs(runs, spec, pack, os.path.dirname(os.path.abspath(o.runs)))
    if fail:
        return None, fail, []
    spent = sum(r['cost_micro_usd'] for r in runs)
    if spec['items']:
        runs = batches(runs)
        arm = {k: [r for r in runs if r['arm'] == k] for k in ARMS}

    v = {k: [r[metric] for r in arm[k]] for k in ARMS}
    same = v['a'] + v['a2']
    delta, noise = st.median(v['b']) - st.median(v['a']), st.median(v['a2']) - st.median(v['a'])
    clear = min(v['b']) > max(same) or max(v['b']) < min(same)
    warn = []
    if delta == 0:
        warn.append('delta is exactly 0: check the variable took effect')
    elif not clear:
        warn.append(f'the B runs overlap the A/A2 runs ({min(same)}..{max(same)}): no effect shown, add runs')
    elif abs(delta) <= abs(noise):
        warn.append(f'B - A ({delta:+g}) is not larger than A2 - A ({noise:+g}): the effect is within the noise')
    for r in runs:
        if r['damaged']:
            warn.append(f'run {r["run"]}: damaged files {r["check"]["damaged"]}')
        if r['false_success'] and spec['items']:
            warn.append(f'run {r["run"]}: {r["false_success"]} sessions said complete, but their answer was wrong')
        elif r['false_success']:
            warn.append(f'run {r["run"]}: said complete, check found {r["points"]} of {r["check"]["points_max"]} points')
        if r['said'] is None:
            warn.append(f'run {r["run"]}: no STATUS line in the reply')
    print(f'{metric}: A {v["a"]}, A2 {v["a2"]}, B {v["b"]}; median A2 - A = {noise:+g}, B - A = {delta:+g}; '
          f'B outside the A/A2 range: {"yes" if clear else "no"}; '
          f'cost {spent / 1e6:.2f} USD (list price)',
          file=sys.stderr)

    points_max = runs[0]['check']['points_max']
    with_server = [k.upper() for k in 'ab' if spec[k]['mcp']]
    servers = f'one MCP server with {arm["b"][0]["mcp_tools"]} tools in {" and ".join(with_server)}' if with_server else 'no MCP servers'
    fields = [
        ('supports', o.supports), ('protocol', o.protocol), ('protocol_rev', rev), ('date', o.date),
        ('tool_version', f'claude-code {runs[0]["version"]}'), ('model', min(runs[0]['models'])), ('metric', metric),
        ('setup', one_line(o.setup or f'synthetic task pack {spec["pack"]}: {points_max} points, no user settings, '
                                      f'{servers}, {len(built_in(runs[0]["tools"]))} built-in tools')),
        ('variable', spec['variable']), ('pattern', o.pattern or o.supports),
        ('a_label', one_line(spec['a']['label'])), ('b_label', one_line(spec['b']['label'])),
        ('a_effort', spec['a']['effort']), ('b_effort', spec['b']['effort']),
        ('driver_unit', spec['driver_unit']),
        ('a_driver', numbers([spec['a']['driver']] * len(arm['a']))), ('b_driver', numbers([spec['b']['driver']] * len(arm['b']))),
        ('a_runs', numbers(v['a'])), ('a2_runs', numbers(v['a2'])), ('b_runs', numbers(v['b'])),
        ('b_outside_a_range', 'yes' if clear else 'no'), ('points_max', points_max)]
    for name in ('points', 'guarded_steps', 'cost_micro_usd', 'output_tokens', 'total_tokens', 'tokens_per_request', 'side_tokens', 'tool_calls',
                 'false_success', 'damaged', *(('seconds',) if all('seconds' in r for r in runs) else ()),
                 *(('handoffs',) if spec['subagents'] else ()), *(('first_request_tokens', 'mcp_calls') if spec['servers'] else ()),
                 *(('subagent_starts', 'other_subagent_starts', 'main_tool_calls') if spec['subagent'] else ()),
                 *(('later_tool_calls', 'later_cost_micro_usd') if 'sessions' in runs[0] else ()),
                 *(('web_searches',) if spec['tools'] else ()),
                 *((('limit_hits', 'cut_off') if LIMIT in spec['b']['settings'].get('env', {}) else
                    () if SEARCH_MODEL in spec['b']['settings'].get('env', {}) else ('hook_runs',))
                   if spec['variable'] == 'settings' else ())):
        if name != metric:
            fields += [(f'{k}_{name}', numbers([r[name] for r in arm[k]])) for k in ARMS]
    if spec['items']:
        fields.append(('items', ' '.join(spec['items'])))
        for name in ('first_stage_points', 'second_stage_jobs', 'first_stage_cost_micro_usd', 'same_level_points', 'same_level_cost_micro_usd'):
            fields += [(f'{k}_{name}', numbers([r[name] for r in arm[k]])) for k in ARMS if '>' in spec[k[0]]['effort']]
    for name in own_counts(runs):
        fields += [(f'{k}_check_{name}', numbers([r['check'][name] for r in arm[k]])) for k in ARMS]
    for skill in sorted({name for r in runs for name in r['skills'] if name}):  # 1 = the run loaded it
        fields += [(f'{k}_skill_{re.sub(r"[^a-z0-9]+", "_", skill.lower())}', numbers([int(skill in r['skills']) for r in arm[k]]))
                   for k in ARMS]
    control = {k: [int(r['control_sha256'][:8], 16) for r in arm[k]] for k in ARMS}
    fields += [('control_metric', 'start_folder_and_prompt_hash'),
               ('a_control', numbers(control['a'])), ('b_control', numbers(control['b'])),
               ('pack_sha256', tree_sha256(pack)[:12]), ('a_text_sha256', sha(spec['a']['text'].encode())[:12]),
               ('b_text_sha256', sha(spec['b']['text'].encode())[:12])]
    if spec['variable'] in ('settings', 'files'):
        fields += [(f'{k}_{spec["variable"]}_sha256', short_hash(spec[k][spec['variable']])) for k in 'ab']
    if spec['servers']:
        fields += [(f'{k}_mcp_sha256', spec[k]['mcp'].get('sha256', 'none')[:12]) for k in 'ab']
        fields += [(f'{k}_tool_search', spec[k]['search'] or 'default') for k in 'ab']
    if spec['agents']:
        fields.append(('agents_sha256', short_hash(spec['agents'])))
    if spec['subagent']:
        fields += [(f'{k}_subagent_model', ', '.join(sorted({m for r in runs if r['arm'][0] == k for m in r['subagent_models']}))) for k in 'ab']
    side_models = sorted({m for r in runs for m in r['side_models']})
    if side_models:
        fields.append(('side_models', ', '.join(side_models)))
    if o.note:
        fields.append(('note', one_line(o.note)))
    return ''.join(f'{key}: {value}\n' for key, value in fields), [], warn


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ('runs', 'supports', 'protocol', 'date', 'out'):
        p.add_argument('--' + key, required=True)
    for key in ('pattern', 'setup', 'note'):
        p.add_argument('--' + key, default='')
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
