#!/usr/bin/env python3
"""Put the facts from all pages in facts/ together, topic by topic, into out/overview.md.
usage: python3 tools/overview.py"""
import re
from pathlib import Path
TOPICS = ('Contact', 'Term', 'Fee', 'Payment', 'Price change', 'Notice', 'Service time', 'Penalty', 'Liability', 'End of term')
OTHER = 'Other'
root = Path(__file__).resolve().parent.parent
found = {topic: [] for topic in (*TOPICS, OTHER)}
for page in sorted((root / 'facts').glob('*.md')):
    topic, contract = OTHER, ''
    for line in page.read_text(encoding='utf-8').splitlines():
        if line.lstrip().startswith('#'):
            title = re.sub(r'[^a-z ]', '', line.lower()).strip()
            topic = next((t for t in TOPICS if t.lower() == title), OTHER)
            named = re.search(r'\bC-\d{3}\b', line)
            contract = named[0] if named else contract if topic != OTHER else ''
        elif line.strip():
            if contract and not re.search(r'\bC-\d{3}\b', line):
                line = f'- {contract}: {line.strip().lstrip("-* ")}'
            if line not in found[topic]:
                found[topic].append(line)
(root / 'out').mkdir(exist_ok=True)
text = '# Contract overview\n' + ''.join(f'\n## {topic}\n' + '\n'.join(lines) + '\n' for topic, lines in found.items()
                                        if lines or topic != OTHER)
(root / 'out' / 'overview.md').write_text(text, encoding='utf-8')
print('out/overview.md written')
