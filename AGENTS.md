# Instructions for coding agents
- Auditing a setup: follow the `pitstop` skill, `skills/pitstop/SKILL.md`, with `kb/`.
- Measuring anything for the knowledge base: follow `MEASURE.md` (the standard every measurement must meet); each step has a check. New kind of measurement: `MEASURE.md`, section *Write a new protocol*.
- Adding or fixing a knowledge base entry: schema in `kb/README.md`, rules in `CONTRIBUTING.md`.
- Before finishing any change: `python3 -I kb/tools/check_measurements.py kb` exits 0. If you changed `skills/pitstop/` or `kb/`: run `python3 -I kb/tools/build_chat_file.py` (rebuilds `chat/ai-pitstop-chat.md`, never edit that file by hand).
- Giving feedback on the KB or the audit skill: draft an issue body using the headings of `.github/ISSUE_TEMPLATE/feedback.yml` (`### <label>` per field), describe the setup in general terms only, show the draft to your human and post (`gh issue create --label feedback`) only after they approve it. Feedback is about the KB and the audit skill themselves (fit, gaps, confusion), not knowledge base data.
- Never put personal data (paths, names, emails, account ids) into the repo.
