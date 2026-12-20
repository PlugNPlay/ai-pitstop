---
id: model-per-task-pick
title: Compare cost per completed task and step down to lower effort or a smaller model where quality holds
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "Start with Claude Opus 5.5 for most workloads. Then, try a lower effort level or a lower-cost model (Claude Sonnet 5.5 or Claude Haiku 5.5). Compare the cost per completed task"
applies_to: [Claude Code, Claude API]
effect: {cost: 1.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5]
review_after: 2027-03-19
---

## Claim
Pick the model and effort per workload by cost per completed task, not by per-token price alone. Source evidence: Anthropic's pricing page (checked 2026-12-19) advises starting with Opus 5.5 for most workloads, then trying a lower effort level or a lower-cost model (Sonnet 5.5 or Haiku 5.5), and comparing the cost per completed task.

## How to use
If a setup runs everything (main session, subagents, background agents) on one model and effort, test cheaper options on well-specified, low-judgment work (search, extraction, mechanical edits, checklist verification) and keep them where cost per completed task drops and quality holds; set them via subagent/agent `model` and effort settings. When a model falls short, go in this order: give it a way to check its own work, raise effort one level, then try the next bigger model at a lower effort. Related: effort-sweep-own-evals, low-effort-first-rerun-failures.

## Caveats
Changed 2026-12-13: the page used to say "Choose Haiku for simple tasks, Sonnet for most production workloads, and Opus for the most complex reasoning." That tier rule is no longer on the page; the current advice starts from Opus 5.5.
Per-token price alone misleads: the pricing page says the tokenizer of Claude 4.7 and later "produces approximately 30% more tokens for the same text", so compare tasks, not token prices, across model generations.
Quality is not measured: a smaller model or lower effort on a task above its level can cost more through retries or wrong results, so quality is a 0 estimate, not a guarantee. Cost effect is a counterfactual over real transcripts (protocol kb/protocols/model-pick-counterfactual.md) that prices the same tokens at one reference model and assumes equal token counts; results are in kb/measurements/model-per-task-pick/. Speed +0.5 is an estimate (smaller models answer faster).
The order and its reason are from Anthropic's model guide: "Often providing a means of self-verification is more cost effective and adds less latency than changing effort levels." and "Past high, one more effort level can cost as much as a bigger model, so compare both on your own work." Put the hardest tasks into the comparison: "On one 20-problem search benchmark, two problems carried 43% of the spend." (https://claude.dev/blog/which-claude-model-should-you-build-with/)
