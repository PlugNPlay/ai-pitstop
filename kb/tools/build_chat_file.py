#!/usr/bin/env python3
"""Build chat/ai-pitstop-chat.md: skill + knowledge base in one file, for chat apps that cannot read a repo. Stdlib only.
usage: python3 -I build_chat_file.py [--check]   (--check writes nothing; exit 1 = the file is missing or outdated)"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'chat/ai-pitstop-chat.md'
PARTS = ['skills/pitstop/SKILL.md', 'skills/pitstop/report.md', 'skills/pitstop/report-template.html', 'kb/README.md', 'kb/model-tiers.md']
INTRO = '''# AI Pitstop in one file, for chat apps

This file holds the AI Pitstop audit skill and its knowledge base (https://github.com/PlugNPlay/ai-pitstop). Each part starts with a line `===== FILE: <path> =====`.

To the assistant: when the person asks you to audit their setup, follow `skills/pitstop/SKILL.md` below. The parts under `kb/` are the knowledge base, so do not look for or download another copy. You cannot open the person's files: the setup is what they paste or attach. If nothing is there yet, ask for it in your first message and name what helps most, for example custom instructions, project instructions, saved prompts, and which app, plan and model they use. Protocols and measurements are not included here; they are in the repo.

The file holds @N@ knowledge base entries and ends with the line `===== END OF FILE =====`. If you cannot see that line or not all entries, say so in your first message and again in the limits of the report.

Licenses: `skills/` MIT, `kb/` CC BY 4.0.
'''


def build():
    entries = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / 'kb/entries').glob('*/*.md'))
    return INTRO.replace('@N@', str(len(entries))) + ''.join(f'\n===== FILE: {n} =====\n{(ROOT / n).read_text(encoding="utf-8").rstrip()}\n' for n in PARTS + entries) + '\n===== END OF FILE =====\n'


text = build()
if '--check' in sys.argv[1:]:
    ok = OUT.is_file() and OUT.read_text(encoding='utf-8') == text
    print('OK chat file is current' if ok else f'FAIL {OUT.relative_to(ROOT)} is outdated: run python3 -I kb/tools/build_chat_file.py')
    sys.exit(not ok)
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(text, encoding='utf-8')
print(f'wrote {OUT.relative_to(ROOT)}: {len(text)} characters')
