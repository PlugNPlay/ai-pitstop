---
id: reviewer-per-tool-call-adds-cost
title: Check finished work instead of running a reviewer model on every tool call
category: antipattern
provider: general
trust: experience
source: https://claude.dev/blog/unhobbling-agent-harnesses
retrieved: 2026-12-19
quote: "a reviewer that checks every tool call raised cost per ticket by ~89% and didn’t improve accuracy" ; "Run checks on finished work against clear completion criteria."
applies_to: [Claude]
effect: {cost: 1.5, quality: 0, speed: 1, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
A reviewer model on every tool call can raise cost without better accuracy; check the finished work against clear criteria instead.

Source evidence: On the post's support-desk benchmark a reviewer model on every tool call raised cost per ticket by about 89% and did not improve accuracy. The post advises checks on finished work instead of intermediate review steps.

## How to use
Find hooks, evaluator agents or prompts that run a model on every tool call or work stage; move them to one check at the end. Deterministic checks (scripts, deny rules) are a different case, see deterministic-controls-vs-instructions.

## Caveats
Anthropic engineering blog post (2026-12-08), not a docs page, hence `trust: experience`. The figure comes from a toy support-desk benchmark built by the authors; size and direction on other workloads are not established by the page, which itself advises evals before and after a change. Reviews that enforce a safety or permission boundary are outside what was measured. The post does not name the model for this figure.
Effect assumes a model-based reviewer that runs on most tool calls.
Own measurement (`kb/measurements/reviewer-per-tool-call-adds-cost/`): on Opus 5.5 a hook in which Opus 5.5 reviews every tool call made a small support task clearly more expensive. With the small default model of Claude Code as reviewer the runs overlapped, so no cost effect is shown for that case. All runs reached full points without a reviewer, so a gain in quality could not show.
