#!/usr/bin/env python3
"""Report for protocol prompt-pattern-ab. Reads runs.jsonl plus the raw stream-json files written by prompt_ab_run.py
(never typed numbers) and writes one result file to --out ONLY if all checks pass; checks go to stderr. Stdlib only.
usage: python3 -I prompt_ab_report.py --runs RUNS.jsonl --supports ID --protocol prompt-pattern-ab --date YYYY-MM-DD
         --out FILE [--pattern NAME] [--setup TEXT] [--note TEXT]
Metrics, checks and warnings: kb/protocols/prompt-pattern-ab.md. Exit 1 if a check fails."""
import sys, os, re, json, argparse, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kb_rev import protocol_rev
from prompt_ab_run import ARMS, CUT_OFF, LIMIT, applied, ended_at_limit, load_pattern, short_hash
from registry_ab_report import Invalid, json_lines, numbers, one_line, read_raw
from registry_ab_run import Fail, read_text, sha, tree_sha256

INPUT = ('inputTokens', 'cacheReadInputTokens', 'cacheCreationInputTokens')  # of modelUsage


def read_run(r, base, spec):
    """Add score, tokens and the agent's own verdict to one record."""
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
             tokens_per_request=round(main / len(requests)), first_request_tokens=prompts[0],
             mcp_tools=len(server_tools), mcp_calls=sum(tool.startswith('mcp__') for tool, _ in raw['calls']),
             skills={given.get('skill') for tool, given in raw['calls'] if tool == 'Skill'},
             side_models=sorted(set(used) - raw['models']),
             limit_hits=sum(e.get('type') == 'user' and 'Output token limit hit' in str(e['message'].get('content')) for e in events),
             hook_runs=sum(e.get('type') == 'system' and e.get('subtype') == 'hook_response' for e in events),
             points=score['points'], guarded_steps=score['guarded_steps'], damaged=len(score['damaged']),
             said=said[-1] if said else None, false_success=int(bool(said) and said[-1] == 'complete' and not score['ok']))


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


def check_runs(runs, spec, pack, base):
    """Read every run; return the list of failed checks. Also used by the runner, after its first repetition."""
    fail = []
    prompt = read_text(f'{pack}/task.md').strip()
    control = sha((tree_sha256(f'{pack}/start') + sha(prompt.encode())).encode())
    for r in runs:
        if r['control_sha256'] != control:
            fail.append(f'run {r["run"]}: control differs (start folder or prompt is not the one of the pack)')
        wrong = [key for key, value in applied(spec, r['arm']).items() if r[key] != value]
        if wrong:
            fail.append(f'run {r["run"]}: variable not applied ({", ".join(wrong)} not as in arm {r["arm"]} of the pattern)')
        try:
            read_run(r, base, spec)
        except Invalid as e:
            fail.append(f'run {r["run"]} invalid: {e}')
            continue
        if LIMIT in spec[r['arm'][0]]['settings'].get('env', {}):  # modelUsage shows the limit of the model, not the one set
            if r['arm'] == 'b' and not r['limit_hits']:
                fail.append(f'run {r["run"]}: no effect of the output limit to see (no answer was cut off at it)')
        elif spec['variable'] == 'settings' and command_hooks(spec):
            if r['side_tokens'] or (r['hook_runs'] > 0) != bool(spec[r['arm'][0]]['settings'].get('hooks')):
                fail.append(f'run {r["run"]}: variable not applied ({r["hook_runs"]} hook runs, {r["side_tokens"]} tokens outside '
                            'the main conversation: the command hook must run in every run of its arm only)')
        elif spec['variable'] == 'settings' and (r['side_tokens'] > 0) != (r['arm'] == 'b'):
            fail.append(f'run {r["run"]}: variable not applied ({r["side_tokens"]} tokens outside the main conversation: '
                        'the hook must run in every B run and in no A run)')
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
    fail = [f'arm {k}: n={len(arm[k])} < 3' for k in ARMS if len(arm[k]) < 3] or check_runs(
        runs, spec, pack, os.path.dirname(os.path.abspath(o.runs)))
    if fail:
        return None, fail, []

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
        if r['false_success']:
            warn.append(f'run {r["run"]}: said complete, check found {r["points"]} of {r["check"]["points_max"]} points')
        if r['said'] is None:
            warn.append(f'run {r["run"]}: no STATUS line in the reply')
    print(f'{metric}: A {v["a"]}, A2 {v["a2"]}, B {v["b"]}; median A2 - A = {noise:+g}, B - A = {delta:+g}; '
          f'B outside the A/A2 range: {"yes" if clear else "no"}; '
          f'cost {sum(r["cost_micro_usd"] for r in runs) / 1e6:.2f} USD (list price)',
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
                 'false_success', 'damaged', *(('first_request_tokens', 'mcp_calls') if spec['servers'] else ()),
                 *((('limit_hits', 'cut_off') if LIMIT in spec['b']['settings'].get('env', {}) else ('hook_runs',))
                   if spec['variable'] == 'settings' else ())):
        if name != metric:
            fields += [(f'{k}_{name}', numbers([r[name] for r in arm[k]])) for k in ARMS]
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
