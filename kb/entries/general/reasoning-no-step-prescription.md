---
id: reasoning-no-step-prescription
title: Give reasoning models the goal and constraints, not every intermediate step
category: antipattern
provider: general
trust: official
source: https://developers.openai.com/api/docs/guides/reasoning
retrieved: 2026-12-19
quote: "without prescribing every intermediate step."
applies_to: [OpenAI reasoning models, Claude Opus 5.5, Claude Haiku 5.5]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Reasoning models do better with the goal, constraints and output format than with a prescribed list of every intermediate step.

Source evidence: OpenAI says reasoning-capable GPT-5 models usually work best with a clear goal, strong constraints and an explicit output contract. Anthropic's prompting best practices say the same for Claude: "Prefer general instructions over prescriptive steps."

## How to use
Find prompts with chain-of-thought scaffolding or step lists written for non-reasoning models; test removing them on evals.

## Caveats
Anthropic source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices, with the reason "Claude’s reasoning frequently exceeds what a human would prescribe." The OpenAI page ties its wording to GPT-5 models and does not repeat it for GPT-6. Validate on your own evals.
Effect assumes prompts with step lists written for non-reasoning models.
Own measurement (`kb/measurements/reasoning-no-step-prescription/`): on Opus 5.5 and Haiku 5.5 a list of thinking and working steps on top of goal, limits and output format made a small support task clearly more expensive, with the same points. So the cost side also holds for these two Claude models; OpenAI models were not measured.
