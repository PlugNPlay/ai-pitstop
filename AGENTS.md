# Instructions for coding agents
- Auditing a setup: follow the `pitstop` skill, `skills/pitstop/SKILL.md`, with `kb/`.
- Measuring anything for the knowledge base: follow `MEASURE.md` (the standard every measurement must meet); each step has a check. New kind of measurement: `MEASURE.md`, section *Write a new protocol*.
- Adding or fixing a knowledge base entry: schema in `kb/README.md`, rules in `CONTRIBUTING.md`.
- Before finishing any change, all three exit 0: `python3 -I kb/tools/check_entries.py kb`, `python3 -I kb/tools/check_measurements.py kb --quiet`, `python3 -I kb/tools/build_chat_file.py` (rebuilds `chat/ai-pitstop-chat.md` from `skills/pitstop/`, `kb/README.md`, `kb/model-tiers.md` and `kb/entries/`; never edit that file by hand).
- Changed a script in `kb/tools/`: `python3 -m pytest -q kb/tools` (needs pytest; with pytest-xdist add `-n 8`, about 20 seconds instead of 2 minutes).
- Giving feedback on the KB or the audit skill: draft an issue body using the headings of `.github/ISSUE_TEMPLATE/feedback.yml` (`### <label>` per field), describe the setup in general terms only, show the draft to your human and post (`gh issue create --label feedback`) only after they approve it. Feedback is about the KB and the audit skill themselves (fit, gaps, confusion), not knowledge base data.
- Never put personal data (paths, names, emails, account ids) into the repo.
