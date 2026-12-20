---
id: end-turn-not-proof-of-done
title: In unattended runs, treat a text-only end of turn as a report, not as proof the task is done
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
retrieved: 2026-12-19
quote: "Treat a text-only end of turn as a report rather than as proof the task is done."
applies_to: [Claude Opus 5.5, unattended agent runs]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Scheduled or headless agents need an external completion check; the model ending its turn with text does not show the work is finished. Source evidence: the Opus 5.5 prompting guide.

## How to use
For scheduled or headless agents, check that completion is judged by an artifact or check (file exists, tests pass, status field set), not by the run ending. Ask for an honest partial result: if a blocker stops one part, the agent finishes the rest and says what is missing and why. Related: pass-fail-check-for-agent.

## Caveats
The source is the Opus 5.5 guide; the rule is a harness practice and not tied to that model.
The partial-result wording is from OpenAI's model guide: "If a blocker affects only part of the task, have the model finish the rest and explain what it couldn’t complete and why." (https://developers.openai.com/api/docs/guides/latest-model).
Effect assumes unattended runs that currently count any finished run as success.
Own measurement (`kb/measurements/end-turn-not-proof-of-done/`): on Opus 5.5 and Haiku 5.5 no run without a check claimed to be done when it was not; Haiku left a part open and said so. The need for the check did not show on this short task. It stays cheap insurance, but the measurement does not back the value.
