#!/usr/bin/env python3
"""Runner for protocol gemini-api-ab: A/B runs against the Gemini API (generateContent), alternating A, B, n per arm.
Writes raw JSON (never numbers typed by hand); gemini_ab_report.py turns it into a result file.
Stdlib only. Key: env GEMINI_API_KEY or GEMINI_API_KEY_FILE (see gemini_api.py); the key is never printed or stored.

usage: python3 -I kb/tools/gemini_ab_run.py --scenario S --model M --n 3 --supports ENTRY --date YYYY-MM-DD --raw OUT.json [--gap 15]

Scenarios (the one variable between A and B in brackets):
  implicit-cache  long shared text in the user turn; [unique nonce at the START (A) or at the END (B) of the turn]
                  metric cached_tokens (usageMetadata.cachedContentTokenCount). B prefix is sent once before the runs (warm-up).
  order-cache     long system instruction plus one tool; [tool list constant (A) or one tool description changed per request (B)]
                  nonce at the end of the user turn in both arms; metric cached_tokens; A prefix is warmed up once.
  sampling        one request per run asking for a 3-sentence story; [temperature 0 + topK 1 (A) or temperature 2 (B)]
                  metric similarity_pct: per run, mean word-sequence similarity (difflib ratio x 100) to the other runs of the
                  same arm, computed by the report. Honored temperature 0 gives near 100 in A; ignored values give A close to B.
                  (candidateCount > 1 is refused by Gemini 3.8 Flash, so each run is one request.)
  thinking        one reasoning task, thinking on; [includeThoughts false (A) or true (B)]
                  metric thought_tokens (usageMetadata.thoughtsTokenCount); B also records the returned summary length.
  system-input    Interactions API, stateless (store false): short system instruction, about 12k-token first user turn and the
                  model's reply (from one warm-up request, reused unchanged); then a new rule with a unique revision tag:
                  [sent as a system_input step before the new user turn (A) or appended to system_instruction (B)]
                  metric cached_tokens (usage.total_cached_tokens).
Control in every scenario: prompt_tokens (usageMetadata.promptTokenCount), must be equal across arms (the report allows 1 %).
Retries HTTP 500/503 and timeouts up to 3 times (30 s apart); stops at any other HTTP error or a missing field with FAIL and writes nothing."""
import argparse, hashlib, json, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import gemini_api

FITS = {'system-input': 'google-mid-conversation-system-input', 'implicit-cache': 'google-implicit-caching-default', 'order-cache': 'google-gemini-4-request-order-cache',
        'sampling': 'google-gemini-sampling-params-ignored', 'thinking': 'google-thinking-tokens-billed'}
WORDS = ('amber basalt cedar delta ember fjord granite harbor island juniper kestrel lagoon meadow nickel orchard prairie quartz '
         'river summit tundra upland valley willow xenon yarrow zephyr anchor beacon canyon dune estuary forge glacier').split()


def shared_text(n_lines=700, seed=529):
    """Deterministic filler of about 8,000 tokens (well above the 4,096-token cache minimum of Gemini 4)."""
    r = random.Random(seed)
    return '\n'.join(f'Record {i:04d}: ' + ' '.join(r.choice(WORDS) for _ in range(9)) for i in range(n_lines))


def entry_ids():
    import glob, re
    return {m.group(1) for f in glob.glob(f'{KB}/entries/*/*.md') for m in [re.search(r'^id:\s*(\S+)', open(f).read(), re.M)] if m}


def nonce(run_id):
    return 'Run tag ' + hashlib.sha256(run_id.encode()).hexdigest()[:16] + '.'


QUESTION = 'How many records mention the word "xenon"? Answer with a number only, no explanation.'


SYS = 'You answer questions about the records the user shares. Answer with a number only.'


def rule(run_id):
    return f'New rule, revision {hashlib.sha256(run_id.encode()).hexdigest()[:8]}: count only whole words.'


def turn1():
    return {'type': 'user_input', 'content': [{'type': 'text', 'text': 'Here are the records.\n' + shared_text() + '\nHow many records are there?'}]}


def interaction_body(arm, run_id, model, history):
    """history: None for the warm-up request, else the steps returned by the warm-up (reused byte for byte)."""
    q = {'type': 'user_input', 'content': [{'type': 'text', 'text': QUESTION}]}
    b = {'model': model, 'store': False, 'system_instruction': SYS, 'generation_config': {'thinking_level': 'low'}}
    if history is None:
        b['input'] = [turn1()]
        return b
    if arm == 'A':
        b['input'] = [turn1()] + history + [{'type': 'system_input', 'content': [{'type': 'text', 'text': rule(run_id)}]}, q]
    else:
        b['system_instruction'] = SYS + '\n' + rule(run_id)
        b['input'] = [turn1()] + history + [q]
    return b


def body(scenario, arm, run_id, model):
    think_low = {'thinkingConfig': {'thinkingLevel': 'low'}}
    if scenario == 'implicit-cache':
        txt = shared_text()
        user = f'{nonce(run_id)}\n{txt}\n{QUESTION}' if arm == 'A' else f'{txt}\n{QUESTION}\n{nonce(run_id)}'
        return {'contents': [{'role': 'user', 'parts': [{'text': user}]}], 'generationConfig': think_low}
    if scenario == 'order-cache':
        desc = 'Look up a record by its number.' if arm == 'A' else f'Look up a record by its number. Revision {hashlib.sha256(run_id.encode()).hexdigest()[:8]}.'
        if arm == 'A':
            desc += ' Revision 00000000.'  # same length as B: only the content differs, not the size
        tool = {'functionDeclarations': [{'name': 'get_record', 'description': desc,
                                          'parameters': {'type': 'object', 'properties': {'number': {'type': 'integer'}}, 'required': ['number']}}]}
        return {'systemInstruction': {'parts': [{'text': shared_text()}]}, 'tools': [tool],
                'toolConfig': {'functionCallingConfig': {'mode': 'NONE'}},
                'contents': [{'role': 'user', 'parts': [{'text': f'{QUESTION}\n{nonce(run_id)}'}]}], 'generationConfig': think_low}
    if scenario == 'sampling':
        gc = {'maxOutputTokens': 2000}
        gc.update({'temperature': 0, 'topK': 1} if arm == 'A' else {'temperature': 2})
        if model.startswith('gemini-4') or model.startswith('gemini-3'):
            gc['thinkingConfig'] = {'thinkingLevel': 'low'}
        return {'contents': [{'role': 'user', 'parts': [{'text': 'Write a story of exactly three sentences about a fox who finds a key. '
                                                                  'Reply with the story only.'}]}], 'generationConfig': gc}
    if scenario == 'thinking':
        return {'contents': [{'role': 'user', 'parts': [{'text': 'A farmer has 17 sheep, all but 9 run away, then he buys 3 times as many as remain '
                                                                  'and sells 5. How many sheep does he have? Answer with the number only.'}]}],
                'generationConfig': {'thinkingConfig': {'thinkingLevel': 'high', 'includeThoughts': arm == 'B'}}}
    raise ValueError(scenario)


def measure(scenario, js):
    if scenario == 'system-input':
        u = js['usage']
        return {'prompt_tokens': u['total_input_tokens'], 'cached_tokens': u.get('total_cached_tokens', 0),
                'thought_tokens': u.get('total_thought_tokens', 0), 'output_tokens': u.get('total_output_tokens', 0),
                'total_tokens': u.get('total_tokens', 0), 'model_version': js.get('model', '')}
    u = js['usageMetadata']
    rec = {'prompt_tokens': u['promptTokenCount'], 'cached_tokens': u.get('cachedContentTokenCount', 0),
           'thought_tokens': u.get('thoughtsTokenCount', 0), 'output_tokens': u.get('candidatesTokenCount', 0),
           'total_tokens': u.get('totalTokenCount', 0), 'model_version': js.get('modelVersion', '')}
    cands = js.get('candidates', [])
    texts, summary = [], 0
    for c in cands:
        parts = c.get('content', {}).get('parts', [])
        texts.append(' '.join(p.get('text', '') for p in parts if not p.get('thought')).strip())
        summary += sum(len(p.get('text', '')) for p in parts if p.get('thought'))
    if scenario == 'sampling':
        rec['text'] = texts[0] if texts else ''
    if scenario == 'thinking':
        rec['summary_chars'] = summary
    return rec


def main():
    p = argparse.ArgumentParser()
    for a in ('--scenario', '--model', '--supports', '--date', '--raw'): p.add_argument(a, required=True)
    p.add_argument('--n', type=int, default=3); p.add_argument('--gap', type=float, default=15.0)
    o = p.parse_args()
    if o.scenario not in FITS: sys.exit(f'FAIL unknown scenario {o.scenario}; known: {", ".join(FITS)}')
    if o.supports not in entry_ids(): sys.exit(f'FAIL no such entry: {o.supports}')
    if FITS[o.scenario] != o.supports: sys.exit(f'FAIL scenario {o.scenario} fits {FITS[o.scenario]}, not {o.supports}')
    if o.n < 3: sys.exit(f'FAIL n={o.n} < 3 per arm')
    gemini_api._key()  # fails before any request if no key
    stamp = f'{o.date}-{time.time():.0f}'
    calls = []
    if o.scenario in ('implicit-cache', 'order-cache', 'system-input'):
        calls.append(('warmup', 'B' if o.scenario == 'implicit-cache' else 'A', f'{stamp}-warm'))
    for i in range(o.n):
        calls += [('A', 'A', f'{stamp}-A{i}'), ('B', 'B', f'{stamp}-B{i}')]
    raw = {'protocol': 'gemini-api-ab', 'scenario': o.scenario, 'supports': o.supports, 'date': o.date, 'model': o.model,
           'n': o.n, 'gap_s': o.gap, 'runs': []}
    print(f'{len(calls)} requests, {o.gap:.0f} s apart (free tier: about 5 per minute, 20 per day per model)', file=sys.stderr)
    for k, (kind, arm, rid) in enumerate(calls):
        if k: time.sleep(o.gap)
        for tries in range(4):  # transient server errors (500, 503 high demand) are retried, never measurement data
            if o.scenario == 'system-input':
                st, js, dt = gemini_api.interact(interaction_body(arm, rid, o.model, None if kind == 'warmup' else history))
            else:
                st, js, dt = gemini_api.generate(o.model, body(o.scenario, arm, rid, o.model))
            if st not in (0, 500, 503) or tries == 3: break
            print(f'http {st} on request {k+1}, retry in 30 s', file=sys.stderr); time.sleep(30)
        if st != 200:
            msg = js.get('error', {}).get('message', '') if isinstance(js, dict) else str(js)
            sys.exit(f'FAIL request {k+1}/{len(calls)} ({kind}): http {st}: {msg[:300]}\nnothing written')
        try: rec = measure(o.scenario, js)
        except (KeyError, TypeError) as e: sys.exit(f'FAIL request {k+1}: response lacks {e}; nothing written')
        if o.scenario == 'system-input' and kind == 'warmup':
            history = js.get('steps') or sys.exit('FAIL warm-up returned no steps; nothing written')
        rec.update(kind=kind, arm=arm, seconds=round(dt, 2))
        raw['runs'].append(rec)
        print(f'{kind:6} arm {arm}: prompt {rec["prompt_tokens"]} cached {rec["cached_tokens"]} thoughts {rec["thought_tokens"]}'
              + (f' words {len(rec["text"].split())}' if 'text' in rec else '')
              + (f' summary_chars {rec["summary_chars"]}' if 'summary_chars' in rec else ''), file=sys.stderr)
    os.makedirs(os.path.dirname(os.path.abspath(o.raw)), exist_ok=True)
    json.dump(raw, open(o.raw, 'w'), indent=1)
    print(f'raw written {o.raw}', file=sys.stderr)


if __name__ == '__main__': main()
