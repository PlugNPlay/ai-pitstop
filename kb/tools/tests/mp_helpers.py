"""Shared builders for the model-pick tests (synthetic data only, no real transcripts).
Price table: tests/fixtures/model_pick/prices.json. One unit k = 100_000 tokens of EVERY kind (in, cw5, cw1h, cr, out), so a
message of size k costs k * 0.1 * sum(rates): opus 4.675 k, sonnet 2.805 k, haiku 0.935 k (USD)."""
import importlib.util, json, sys
from pathlib import Path

TESTS = Path(__file__).resolve().parent
REPO = TESTS.parents[2]
TOOLS = REPO / 'kb' / 'tools'
FIX = TESTS / 'fixtures' / 'model_pick'
OPUS, SONNET, HAIKU = 'claude-opus-5-5', 'claude-sonnet-5-5', 'claude-haiku-5-5'
PER_K = {OPUS: 4.675, SONNET: 2.805, HAIKU: 0.935}
UNIT = 100_000
KINDS = ('in', 'cw5', 'cw1h', 'cr', 'out')


def mod(name):
    """Import kb/tools/<name>.py; a missing module fails the test (red), it does not break collection."""
    f = TOOLS / f'{name}.py'
    assert f.exists(), f'{f.name} does not exist yet (red)'
    spec = importlib.util.spec_from_file_location(name, f)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(TOOLS))
    try:
        spec.loader.exec_module(m)
    finally:
        sys.path.remove(str(TOOLS))
    return m


def line(mid, model, ts, k=1, split=True, version='2.1.330', **kinds):
    """One 'assistant' transcript line. k scales all kinds by UNIT; kinds overrides per kind (absolute tokens)."""
    t = {x: k * UNIT for x in KINDS}
    t.update(kinds)
    u = {'input_tokens': t['in'], 'cache_read_input_tokens': t['cr'], 'output_tokens': t['out'],
         'cache_creation_input_tokens': t['cw5'] + t['cw1h']}
    if split:
        u['cache_creation'] = {'ephemeral_5m_input_tokens': t['cw5'], 'ephemeral_1h_input_tokens': t['cw1h']}
    return {'type': 'assistant', 'timestamp': ts, 'version': version,
            'message': {'id': mid, 'model': model, 'role': 'assistant', 'content': [{'type': 'text', 'text': 'x'}],
                        'usage': u}}


def user(text):
    return {'type': 'user', 'timestamp': '2026-11-10T09:00:00.000Z', 'message': {'role': 'user', 'content': text}}


def write_jsonl(path, items):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join((i if isinstance(i, str) else json.dumps(i)) + '\n' for i in items))
    return path


def session(root, project, name, first, msgs, extra=()):
    """<root>/<project>/<name>.jsonl : first user message, then msgs (assistant lines), then extra raw lines."""
    return write_jsonl(Path(root) / project / f'{name}.jsonl', [user(first), *msgs, *extra])


def subagent(root, project, parent, name, msgs, first='sub prompt'):
    return write_jsonl(Path(root) / project / parent / 'subagents' / f'{name}.jsonl', [user(first), *msgs])


def ts(day=10, hour=10, minute=0):
    return f'2026-11-{day:02d}T{hour:02d}:{minute:02d}:00.000Z'


def raw_session(i, label='main', k=1, model=SONNET, unpriced_b=0.0, **over):
    """A session entry as model_pick_run writes it (all kinds equal k*UNIT, one model)."""
    tok = {x: k * UNIT for x in KINDS}
    s = {'id': f'{i:012x}', 'label': label, 'messages': 1, 'tokens_a': dict(tok), 'tokens_b': dict(tok),
         'cost_a': round(k * PER_K[model], 6), 'cost_b': round(k * PER_K[OPUS], 6), 'unpriced_b': unpriced_b}
    s.update(over)
    return s


def raw_doc(sessions, **over):
    d = {'schema': 1, 'window': {'since': '2026-11-01T00:00:00+00:00', 'until': '2026-12-01T00:00:00+00:00'},
         'reference': OPUS, 'prices_models': [HAIKU, OPUS, SONNET], 'prices_date': '2026-12-01', 'files': len(sessions),
         'malformed_lines': 0, 'synthetic_messages': 0, 'unpriced_messages': 0, 'versions': {'2.1.330': len(sessions)},
         'sessions': sessions}
    d.update(over)
    return d


class Lazy:
    """Module proxy: the import happens on first attribute access, i.e. inside the test body (a missing module is then a
    test FAILURE, not a fixture ERROR)."""
    def __init__(self, name):
        self._name = name

    def __getattr__(self, attr):
        return getattr(mod(self._name), attr)
