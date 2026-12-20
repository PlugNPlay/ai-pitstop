---
id: cache-read-multiplier-new-models
title: Cache read price differs per model (0.05x on Opus 5.5 and Sonnet 5.5)
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "| Claude Opus 5.5 | 0.05x | $0.20 USD |" ; "| Claude Sonnet 5.5 | 0.05x | $0.10 USD |"
applies_to: [claude-opus-5-5, claude-sonnet-5-5]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [claude-opus-5-5, claude-sonnet-5-5]
review_after: 2027-03-19
---

## Claim
Cache reads on Opus 5.5 and Sonnet 5.5 cost 0.05x the base input price. The same page lists other models at a standard multiplier and Fable 5.2 and Fable 5.1 (with Mythos 5.2 and 5.1) at a lower one.

## How to use
Use the per-model multiplier, not a flat discount assumption, when estimating savings from caching.

## Caveats
The caching guide states a general read multiplier with a footnote for per-model exceptions. The pricing page footnotes are the authoritative source where they differ.
Pricing table checked 2026-12-19: Fable 5.2/Mythos 5.2 and Fable 5.1/Mythos 5.1 at 0.025x, all other models not listed at 0.1x.
