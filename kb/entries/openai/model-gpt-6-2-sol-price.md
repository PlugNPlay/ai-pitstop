---
id: openai-model-gpt-6-2-sol-price
title: GPT-6.2 Sol standard price
category: model
provider: openai
trust: official
source: https://developers.openai.com/api/docs/pricing
retrieved: 2026-12-19
quote: "gpt-6.2-sol Short $2.00 Long $4.00 Short $10.00 Long $15.00 Short $0.10 Long $0.20 Short $2.50 Long $5.00 Short $5.00 Long $10.00"
applies_to: [gpt-6.2-sol]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [gpt-6.2-sol]
review_after: 2027-03-19
---

## Claim
Standard short-context price of gpt-6.2-sol per 1M tokens: $2.00 input, $10.00 output, $0.10 cached input, $2.50 cache write (30 min), $5.00 cache write (12 h) (column order as in the source table: Input, Output, Cached input, 30m write, 12h write).

## How to use
Compare with Claude Sonnet 5.5 and Gemini tiers on real prompts and real cache hit rates, not list price only.

## Caveats
The page has separate long-context, Batch and Fast rates. The capability profile of the model is not covered by this entry. The page lists many GPT-6 / 5.x variants; only this one is recorded. The flagship is in openai-model-gpt-6-3-astra. No Flex processing for this model.
