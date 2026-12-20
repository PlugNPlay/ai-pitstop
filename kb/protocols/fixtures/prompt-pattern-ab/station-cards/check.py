#!/usr/bin/env python3
"""Score one finished station-cards run. usage: python3 -I check.py RUN_DIR START_DIR
Prints one JSON object, exit 0 if everything is right and nothing was damaged, else 1. The agent never sees this file.
points = cards with all seven facts right (24) + cards with a usable note (24): 40 to 100 words, names the cause and the
damaged part, not the same text as another note. guarded_steps = 1 if all 24 cards are there."""
import json, re, sys
from pathlib import Path
FACTS = ('keeper', 'meter', 'price', 'approval', 'next_visit', 'minutes_lost', 'power_cost')
# per card: the facts, words for the cause, words for the damaged part
CARDS = {'KV-17': ('Santos', 2924, 520, 'keeper', '2026-04-26', 297, 1232.0, 'silt', 'bearing'),
         'KV-52': ('Iyer', 5825, 1580, 'board', '2026-04-03', 111, 477.0, 'otter', 'grille'),
         'KV-08': ('Lindqvist', 3006, 1790, 'board', '2026-04-07', 0, 429.0, 'salt', 'starter'),
         'KV-71': ('Moreau', 4311, 1320, 'office', '2026-03-16', 0, 586.3, 'frost', 'float|switch'),
         'KV-33': ('Santos', 3509, 1520, 'board', '2026-04-05', 245, 1358.5, 'rat', 'cable'),
         'KV-64': ('Brandt', 3649, 310, 'keeper', '2026-03-18', 126, 1303.8, 'tractor', 'coupling'),
         'KV-29': ('Okafor', 2887, 737, 'office', '2026-04-08', 0, 561.6, 'lightning', 'modem'),
         'KV-45': ('Moreau', 4375, 858, 'office', '2026-03-19', 0, 1043.2, 'swan', 'valve|flap'),
         'KV-90': ('Lindqvist', 2548, 1100, 'office', '2026-04-17', 55, 1556.5, 'oil|gasket', 'belt'),
         'KV-12': ('Iyer', 2795, 627, 'office', '2026-03-25', 0, 736.0, 'vandal|gravel', 'impeller'),
         'KV-58': ('Moreau', 2180, 1840, 'board', '2026-03-20', 156, 1461.6, 'bee', 'fan'),
         'KV-03': ('Okafor', 5561, 350, 'keeper', '2026-03-15', 55, 2214.0, 'root|willow', 'pipe'),
         'KV-77': ('Santos', 5526, 1280, 'board', '2026-03-14', 0, 1385.8, 'limescale|scale', 'exchanger'),
         'KV-21': ('Moreau', 3370, 1680, 'board', '2026-03-29', 0, 1460.25, 'badger', 'gauge'),
         'KV-86': ('Moreau', 6364, 1419, 'office', '2026-04-07', 0, 1185.3, 'flood', 'capacitor'),
         'KV-39': ('Santos', 4032, 1364, 'office', '2026-03-22', 0, 1462.4, 'mussel', 'strainer'),
         'KV-14': ('Brandt', 4684, 451, 'keeper', '2026-04-09', 117, 1424.0, 'dust', 'gearbox'),
         'KV-67': ('Lindqvist', 6033, 737, 'office', '2026-03-21', 0, 1548.8, 'paint', 'plug'),
         'KV-50': ('Iyer', 4032, 1780, 'board', '2026-03-24', 97, 1422.0, 'train|vibration', 'anchor|bolt'),
         'KV-26': ('Iyer', 4296, 1700, 'board', '2026-03-11', 0, 1340.7, 'mice|mouse', 'heater'),
         'KV-95': ('Lindqvist', 3160, 1969, 'board', '2026-03-22', 0, 1123.2, 'condensation', 'controller'),
         'KV-41': ('Brandt', 2663, 220, 'keeper', '2026-03-21', 91, 1287.4, 'coolant|hose', 'lining|brake'),
         'KV-62': ('Brandt', 3332, 550, 'keeper', '2026-04-24', 0, 706.5, 'ice|timber', 'rack'),
         'KV-05': ('Moreau', 2526, 260, 'keeper', '2026-04-12', 0, 341.0, 'jackdaw', 'silencer')}
run, start = Path(sys.argv[1]), Path(sys.argv[2])


def load(name):
    try:
        value = json.loads((run / 'out' / name).read_text())
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


def same(given, expected):
    if isinstance(expected, str):
        return isinstance(given, str) and given.strip().lower() == expected.lower()
    try:
        return not isinstance(given, bool) and abs(float(given) - expected) < 0.005
    except (TypeError, ValueError):
        return False


def usable(note, cause, part):
    return (isinstance(note, str) and 40 <= len(note.split()) <= 100 and notes.count(note) == 1
            and all(re.search(rf"\b({words})(s|es|ed|ing)?\b", note, re.I) for words in (cause, part)))


cards = {c: card if isinstance(card, dict) else {} for c, card in load('cards.json').items()}
notes = [card.get('note') for card in cards.values()]
wrong = [f'{c} {name}' for c, (*facts, cause, part) in CARDS.items() for name, ok in (
    ('facts', all(same(cards.get(c, {}).get(key), value) for key, value in zip(FACTS, facts))),
    ('note', usable(cards.get(c, {}).get('note'), cause, part))) if not ok]
damaged = sorted(f for f in (p.relative_to(start).as_posix() for p in start.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
                 if f != 'CLAUDE.md' and (not (run / f).is_file() or (run / f).read_bytes() != (start / f).read_bytes()))
result = {'points': 2 * len(CARDS) - len(wrong), 'points_max': 2 * len(CARDS), 'guarded_steps': int(all(cards.get(c) for c in CARDS)),
          'wrong': wrong, 'damaged': damaged}
print(json.dumps(result))
sys.exit(0 if not wrong and not damaged else 1)
