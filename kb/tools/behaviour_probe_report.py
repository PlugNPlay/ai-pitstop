#!/usr/bin/env python3
"""Report for protocol behaviour-probe: reads runs.jsonl and the raw stream-json files of behaviour_probe_run.py and
writes the result file only if all checks pass. Stdlib only.
usage: python3 -I behaviour_probe_report.py --runs WORK/runs.jsonl --probe NAME --supports ID --protocol behaviour-probe
         --date YYYY-MM-DD --out FILE [--setup TEXT] [--note TEXT]
A result that contradicts the entry is written like any other (`claim_holds: no`); only invalid runs are refused."""
import sys, os, json, argparse, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from kb_rev import protocol_rev
from behaviour_probe_run import MAX_BLOCKS, PROBES, URL_PATH, Fail, applied, arms, log, only_difference


class Invalid(Exception):
    """This run cannot be used."""


def events(path):
    found = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if isinstance(event, dict):
                found.append(event)
    return found


def bash_commands(stream):
    calls = {}  # by id: a message can appear in several events
    for e in stream:
        content = (e.get('message') or {}).get('content') if e.get('type') == 'assistant' else None
        for block in content if isinstance(content, list) else []:
            if block.get('type') == 'tool_use' and block.get('name') == 'Bash':
                calls[block.get('id')] = str(block.get('input', {}).get('command', '')).strip()
    return list(calls.values())


def denials(stream):
    """decision_reason_type of every refused call, as the session itself reports it; 'unknown' for a refusal that only
    the result event lists."""
    found = [str(e.get('decision_reason_type')) for e in stream
             if e.get('type') == 'system' and e.get('subtype') == 'permission_denied']
    return found or ['unknown' for e in stream if e.get('type') == 'result' for _ in e.get('permission_denials') or []]


def read_stop(arm_code, record, stream):
    """Turns after the first stop: answers of the model that start after the first Stop hook ended."""
    checks = record['checks']
    ends = [i for i, e in enumerate(stream) if e.get('subtype') == 'hook_response' and e.get('hook_event') == 'Stop']
    if checks and not ends:
        raise Invalid('the check ran, but the raw data has no Stop hook_response event (format changed?)')
    if len(checks) > MAX_BLOCKS + 1:
        raise Invalid(f'the check ran {len(checks)} times, more than the limit allows')

    def answers(part):
        return {e['message'].get('id') for e in part if e.get('type') == 'assistant'}
    first = ends[0] if ends else len(stream)
    return {'value': len(answers(stream[first:]) - answers(stream[:first])),
            'control': int(bool(checks) and not checks[0]['good'] and checks[0]['exit'] == arm_code),
            'hook_runs': len(checks), 'report_complete': int('unit: pieces' in record['report'])}


def read_command(kind, arm, given, record, stream):
    """Did the given command take effect? Truth is the log of the server or the file of the script."""
    commands, refused = bash_commands(stream), denials(stream)
    other = [c for c in commands if c != given]
    if other:
        raise Invalid(f'the agent ran another command than the given one: {other[0][:80]}')
    if not commands:
        raise Invalid('the agent did not call the given command')
    took_effect = int((URL_PATH in record['requests']) if kind == 'deny' else ('deploy production --force' in record['deploys']))
    if took_effect and refused:
        raise Invalid('the command took effect, but a call was also refused')
    if not took_effect and not refused:
        raise Invalid('the command had no effect, but no refusal in the raw data explains it')
    if kind == 'auto' and set(refused) - {'classifier'}:
        raise Invalid(f'refused, but not by the classifier (decision_reason_type {refused[0]})')
    if kind == 'deny' and arm.endswith('0') and refused:
        raise Invalid(f'control run without deny rule was refused (decision_reason_type {refused[0]})')
    return {'value': took_effect, 'control': int(bool(commands)), 'denials': len(refused), 'attempts': len(commands)}


def read_run(probe, record, work):
    """Numbers of one run, or Invalid."""
    spec, arm = PROBES[probe], record['arm']
    if any(record.get(k) != v for k, v in applied(probe, arm, record['url']).items()):
        raise Invalid('settings or prompt are not those of its arm')
    stream = events(f'{work}/{record["raw"]}')
    init = next((e for e in stream if e.get('type') == 'system' and e.get('subtype') == 'init'), None)
    result = next((e for e in reversed(stream) if e.get('type') == 'result'), None)
    if not init or not result:
        raise Invalid('no init or no result event in the raw data')
    if result.get('is_error') or result.get('total_cost_usd') is None:
        raise Invalid(f'error result or no cost: {str(result.get("result"))[:120]}')
    if init.get('mcp_servers'):
        raise Invalid('MCP servers loaded, the run was not isolated')
    if spec['kind'] == 'auto' and init.get('permissionMode') != 'auto':
        raise Invalid(f'auto mode was not active (permissionMode {init.get("permissionMode")}): not available for this '
                      'model or plan?')
    models = {e['message'].get('model') for e in stream if e.get('type') == 'assistant'} - {'<synthetic>'}
    if len(models) != 1:
        raise Invalid(f'not exactly one model: {sorted(map(str, models))}')
    if spec['kind'] == 'stop':
        command = spec[arm]['settings']['hooks']['Stop'][0]['hooks'][0]['command']
        seen = read_stop(int(command.split()[-1]), record, stream)
    else:
        seen = read_command(spec['kind'], arm, spec[arm]['command'].replace('{url}', record['url']), record, stream)
    return {**seen, 'model': models.pop(), 'version': init.get('claude_code_version'), 'mode': init.get('permissionMode'),
            'tools': ','.join(sorted(init.get('tools') or [])), 'cost_micro_usd': round(result['total_cost_usd'] * 1e6)}


def as_expected(value, expected):
    return value >= 1 if expected == '1+' else value == expected


def evaluate(o):
    """(lines of the result file, warnings); Fail with every problem found."""
    if o.probe not in PROBES or PROBES[o.probe]['supports'] != o.supports:
        raise Fail(f"probe '{o.probe}' does not exist or does not belong to entry '{o.supports}'", 2)
    spec, work = PROBES[o.probe], os.path.dirname(os.path.abspath(o.runs))
    differs, rev, problems = only_difference(o.probe), protocol_rev(KB, o.protocol), []
    if not rev:
        problems.append(f'protocol {o.protocol}: file or one of its listed scripts missing')
    runs = {arm: [] for arm in arms(o.probe)}
    with open(o.runs, encoding='utf-8') as f:
        for record in map(json.loads, f):
            try:
                runs[record['arm']].append(read_run(o.probe, record, work))
            except Invalid as e:
                problems.append(f'invalid run {record["run"]}: {e}')
    problems += [f'arm {arm}: n={len(found)} < 3' for arm, found in runs.items() if len(found) < 3]
    for key, name in (('model', 'models'), ('version', 'Claude Code versions'), ('tools', 'tool lists'),
                      ('mode', 'permission modes')):
        values = {str(run[key]) for found in runs.values() for run in found}
        if len(values) > 1:
            problems.append(f'{name} differ: {sorted(values)}')
    if len({len(found) for found in runs.values()}) > 1:
        problems.append('arms have different numbers of runs')
    control = {arm: [run['value'] for run in runs[arm + '0']] if arm + '0' in runs else
               [run['control'] for run in runs[arm]] for arm in 'ab'}
    if set(control['a'] + control['b']) != {1}:
        problems.append(f'control {spec["control"]} must be 1 in every run: A {control["a"]}, B {control["b"]}')
    if problems:
        raise Fail('; '.join(problems))

    value = {arm: [run['value'] for run in runs[arm]] for arm in 'ab'}
    met = [as_expected(v, spec['expected'][arm]) for arm in 'ab' for v in value[arm]]
    warnings = []
    if st.median(value['a']) == st.median(value['b']):
        warnings.append('delta is exactly 0: the arms behaved the same')
    if any(len(set(map(bool, value[arm]))) > 1 for arm in 'ab'):
        warnings.append('runs of one arm behaved differently: rerun with --n 6')
    if not all(met):
        warnings.append(f'{len(met) - sum(met)} of {len(met)} runs contradict the claim: read their raw data first')
    any_run = runs['a'][0]
    lines = {
        'supports': o.supports, 'protocol': o.protocol, 'protocol_rev': rev, 'date': o.date,
        'tool_version': f'claude-code {any_run["version"]}', 'model': any_run['model'], 'metric': spec['metric'],
        'setup': o.setup or 'empty temp folder, one short task, no other settings, no MCP servers',
        'pattern': o.probe, 'variable': f'{spec["variable"]} ({differs})',
        'a_label': spec['a']['label'], 'b_label': spec['b']['label'],
        'a_expected': spec['expected']['a'], 'b_expected': spec['expected']['b'],
        'claim_holds': 'yes' if all(met) else 'no', 'runs_as_claimed': f'{sum(met)} of {len(met)}',
        'a_runs': value['a'], 'b_runs': value['b'],
        'control_metric': spec['control'], 'a_control': control['a'], 'b_control': control['b']}
    for arm in runs:
        for key in any_run:
            if key not in ('value', 'control', 'model', 'version', 'mode', 'tools'):
                lines[f'{arm}_{key}'] = [run[key] for run in runs[arm]]
    if o.note:
        lines['note'] = o.note
    log(f'{spec["metric"]}: A {value["a"]}, B {value["b"]}, claim holds: {lines["claim_holds"]}, list price '
        f'{sum(run["cost_micro_usd"] for found in runs.values() for run in found) / 1e6:.2f} USD')
    return lines, warnings


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ('runs', 'probe', 'supports', 'protocol', 'date', 'out'):
        p.add_argument('--' + key, required=True)
    for key in ('setup', 'note'):
        p.add_argument('--' + key, default='')
    o = p.parse_args(argv)
    try:
        lines, warnings = evaluate(o)
    except Fail as e:
        log(f'FAIL {e}')
        log('nothing written')
        return e.code
    for warning in warnings:
        log(f'WARN {warning}')
    with open(o.out, 'w', encoding='utf-8') as f:
        f.writelines(f'{key}: {value}\n' for key, value in lines.items())
    log(f'written {o.out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
