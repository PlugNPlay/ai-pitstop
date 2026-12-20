---
id: model-sonnet-5-5
title: Claude Sonnet 5.5 profile and price
category: model
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/models/overview
retrieved: 2026-12-19
quote: "$2 / input MTok, $10 / output MTok"
applies_to: [claude-sonnet-5-5]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [claude-sonnet-5-5]
review_after: 2027-03-19
---

## Claim
Sonnet 5.5 is described as the best combination of speed and intelligence, listed at $2 per input and $10 per output million tokens. Default effort is high on the API and medium in Claude Code.

## How to use
Price reference for cost estimates. Note the models overview recommends starting with Claude Opus 5.5 for most workloads, so Sonnet 5.5 is a cheaper alternative to evaluate, not a documented default. For agentic coding the effort page suggests starting at medium for well-specified tasks.

## Caveats
Cache read price differs from the standard multiplier, see cache-read-multiplier-new-models. Thinking cannot be fully disabled; the between_tools mode exists instead.
