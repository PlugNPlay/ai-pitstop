---
id: model-fable-5-2
title: Claude Fable 5.2 price and when to use it
category: model
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "Claude Fable 5.2 For demanding reasoning and long-horizon agentic work $8 / MTok $40 / MTok $10 / MTok $16 / MTok $0.20 / MTok" ; "Claude Fable 5.2 For demanding reasoning and long-horizon agentic work $4 / MTok $20 / MTok"
applies_to: [claude-fable-5-2]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [claude-fable-5-2]
review_after: 2027-03-19
---

## Claim
Fable 5.2 costs $8 per input and $40 per output million tokens, twice the price of Opus 5.5. Cache reads cost $0.20, Batch requests $4 input and $20 output. Anthropic recommends it for demanding reasoning and long agentic work, or when Opus 5.5 at higher effort still falls short.

## How to use
Flag setups that run everything on Fable 5.2 without a comparison. Start with Opus 5.5 and move up only the tasks that fail there at higher effort. Because cache reads cost 0.025x of the input price, long sessions with a stable prefix are cheaper than the list price suggests. Related: model-per-task-pick, cache-read-multiplier-new-models.

## Caveats
When to use: "Use Claude Fable 5.2 for demanding reasoning and long-horizon agentic work, or when your evals on Claude Opus 5.5 at higher effort still fall short." (https://platform.claude.com/docs/en/about-claude/models/overview). Quote column order: base input, output, 5-minute cache write, 1-hour cache write, cache read; the second part is the Batch table. Peculiarities of this model: resend-thinking-blocks-unchanged, forced-tool-choice-400, absolute-never-rules-and-accumulated-caution.
