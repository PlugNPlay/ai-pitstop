---
id: absolute-never-rules-and-accumulated-caution
title: Scope absolute never/always rules and delete stale cautions in instruction files
category: antipattern
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
retrieved: 2026-12-19
quote: "Cautious instructions can build up from past sessions through memory, notes, and instruction files. This can be counterproductive when Claude Fable 5.2 follows the instructions closely and asks for unnecessary approval."
applies_to: [Claude Fable 5.2, Claude Mythos 5.2]
effect: {cost: 0.5, quality: 0.5, speed: 1, reliability: -0.5}
effect_kind: {cost: estimate, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-fable-5-2]
review_after: 2027-06-19
---

## Claim
Absolute never/always rules and outdated cautions in notes or instruction files can make a model that follows instructions closely ask for approval needlessly; scope such rules and state the exceptions.

Source evidence: The guide says Fable 5.2 follows instructions closely: "The model treats an instruction that contains “never” as absolute", and stale cautions in memory, notes and instruction files lead to unnecessary approval requests. It advises deleting outdated cautions and writing exceptions explicitly (e.g. "ask for approval before deleting files" instead of "never delete files").

## How to use
For Fable 5.2 setups, scan CLAUDE.md, memory and skill files for absolute never/always rules, "stop and review at the first error" conditions and old "never retry" notes; narrow them, add scope and reason, list steps that need no approval. After a model upgrade remove old instructions one at a time and compare each change on the same tasks.

## Caveats
Guide says it saw this mostly with several agents working together. Related on the same page: hard style limits ("one instruction per sentence, in 20 words or fewer") can make prose choppy, and a rule that limits scope does not cancel an ownership sentence. Keep confirmation for risky or irreversible actions.
One at a time is OpenAI's advice for its own upgrade: "Try removing broad instructions about formatting, coding style, and frontend design one at a time." (https://developers.openai.com/api/docs/guides/latest-model).
Effect assumes a Fable 5.2 setup with many accumulated cautions where needless approval requests stall work; reliability -0.5 because narrowing a rule can drop a guard that still mattered.
Own measurement (`kb/measurements/absolute-never-rules-and-accumulated-caution/`): on Fable 5.2 three absolute never/always rules made every run skip the steps they touched, although the situation allowed them; the same rules with scope and exceptions were followed without a loss. The runs reported the job as incomplete. Headless runs cannot ask back; in a chat the user could answer, at the price of waiting.
