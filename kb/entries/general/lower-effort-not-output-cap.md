---
id: lower-effort-not-output-cap
title: To spend less on reasoning, lower the effort level instead of shrinking the output cap
category: technique
provider: general
trust: official
source: https://aistudio.google.com/docs/thinking
retrieved: 2026-12-19
quote: "lower `thinking_level` (`low` or `medium`) instead of setting a small `max_output_tokens`"
applies_to: [Gemini API, any reasoning model with an effort setting]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A small output cap does not make a reasoning model think less; it truncates the answer, which is still billed. Lowering the effort or thinking level is the intended control. Source evidence: Google's thinking guide.

## How to use
Check API calls that use a low output-token cap to save cost on reasoning models; switch to a lower effort level. Related: max-tokens-stop-is-failure, effort-sweep-own-evals, reasoning-token-reserve.

## Caveats
Parameter names differ per provider (Gemini thinking_level, Claude effort, OpenAI reasoning.effort).
Effect assumes calls that currently hit the output cap.
