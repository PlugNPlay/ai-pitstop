---
id: effort-sweep-own-evals
title: Re-test reasoning effort levels on your own evals instead of carrying settings over
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/effort
retrieved: 2026-12-19
quote: "Test several levels on your own tasks rather than carrying settings over from an earlier model."
applies_to: [Claude Opus 5.5, Claude Sonnet 5.5, Claude Fable 5.2, Claude Haiku 5.5]
effect: {cost: 1.5, quality: 0, speed: 1, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
After a model change, sweep the reasoning effort setting on your own evals and use the lowest level that holds quality. Anthropic (effort) and Google (thinking_level) both name this setting as the main control.

Source evidence: Effort levels are calibrated per model, so the same level gives a different amount of thinking after a model upgrade. Effort affects all output tokens including tool calls.

## How to use
Steps between levels are uneven, so price each one: past high, one more level can cost as much as a bigger model (see model-per-task-pick). After any model change, re-test lower effort levels on a fixed eval set. Effort is the main cost and latency lever on current models.

## Caveats
API defaults differ per model (medium on Opus 5.5 and Haiku 5.5, high on others per the source); Claude Code uses its own defaults (medium for Fable 5.2, Opus 5.5, Sonnet 5.5 and Haiku 5.5 per https://code.claude.com/docs/en/model-config). Effort is a behavioral signal, not a strict token budget.
Figures from Anthropic on SWE-bench Pro, one benchmark: "Opus 5.5 at medium scored about 2.5 points lower for about 70% of the cost as the high effort setting." and "At xhigh it scored about 1.4 points higher for 2.5 times the cost of high." (https://claude.dev/blog/which-claude-model-should-you-build-with/). One firm's exam: "Opus 5.5 at medium effort scored 75.7%, against 75.0% for Opus 5 at extra-high effort, and Opus 5.5 used 53% fewer output tokens." (https://claude.com/resources/articles/how-teams-evaluate-new-models). Neither replaces your own sweep.
Gemini Helium starts at `high` unless you set another level (https://aistudio.google.com/docs/whats-new-gemini-helium).
Effect assumes the carried-over effort is higher than the task needs; the one-off cost of the eval runs is not included.
Merged 2026-12-13 from google-thinking-level-main-control: Google says "The `thinking_level` is your main control over quality, latency, and token use" (https://aistudio.google.com/docs/thinking, retrieved 2026-11-27); supported levels and defaults differ per Gemini model. On Gemini 4 a level change inside a session loses the prompt cache, see google-gemini-4-request-order-cache.
Own measurement (`kb/measurements/effort-sweep-own-evals/`): on one small support task, effort high instead of low cost clearly more on Opus 5.5 and Haiku 5.5 with the same points. Two levels on one task show what a level that is too high costs, not which level your task needs.
