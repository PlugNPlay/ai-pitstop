---
id: skill-bundled-scripts
title: Ship tested scripts for deterministic steps instead of letting the model write the code each run
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
retrieved: 2026-12-19
quote: "Prefer scripts for deterministic operations: Write `validate_form.py` rather than asking Claude to generate validation code." ; "Utility scripts can be run through bash without loading their full contents into context. Only the script’s output consumes tokens." ; "Are more reliable than generated code"
applies_to: [Claude Agent Skills, Claude Code]
effect: {cost: 0.5, quality: 0.5, speed: 0.5, reliability: 1}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
For deterministic operations, bundle a tested script with the skill or workflow instead of having the model generate the code every run.

Source evidence: For deterministic operations, a Skill should ship a ready-made script rather than ask Claude to generate the code. Pre-made scripts are more reliable than generated code, and when run through bash only their output consumes tokens.

## How to use
Look for skills (or transcripts) where Claude writes the same validation, extraction or conversion code repeatedly, or follows a long prose recipe with one correct result; propose a bundled script. State in `SKILL.md` whether to run the script or read it as reference, and let the script handle its error cases. Related: skill-progressive-disclosure.

## Caveats
The page also lists saved time and consistency across uses as benefits. It keeps text instructions for cases where multiple approaches are valid or decisions depend on context ("Set appropriate degrees of freedom"). Its wording compares scripts with generated code; replacing prose instructions is not stated there. The engineering post https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills says many applications require the deterministic reliability that only code can provide.
Scripts need their dependencies available on the surface where the skill runs. Own advice (not on the page): audit bundled scripts from untrusted sources before use.
Effect assumes a recurring workflow with deterministic steps that are currently regenerated or done by hand each run.
Own measurement (`kb/measurements/skill-bundled-scripts/`): the same calculation as a written recipe cost clearly more than a bundled script on Opus 5.5 and Haiku 5.5. All runs had the correct result in both arms, so the gain in reliability could not show. The work of writing and testing the script is not counted.
