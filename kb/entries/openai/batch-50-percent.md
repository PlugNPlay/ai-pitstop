---
id: openai-batch-50-percent
title: OpenAI Batch API is 50 percent cheaper with a 24h window
category: plan
provider: openai
trust: official
source: https://developers.openai.com/api/docs/guides/batch
retrieved: 2026-12-19
quote: "50% cost discount compared to synchronous APIs"
applies_to: [OpenAI API]
effect: {cost: 2, quality: 0, speed: -1, reliability: 0.5}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Batch jobs cost 50 percent less than synchronous calls, have a 24-hour completion window, and do not count toward standard per-model rate limits. Batch size limits are in the source.

## How to use
Move offline work (evals, bulk classification, nightly jobs) to batch.

## Caveats
The pricing page lists separate Batch rates per model and does not itself state one percentage. Flex rates equal the Batch rates on the models that offer Flex; GPT-6.3 Astra, GPT-6.2 Astra and GPT-6.2 Sol do not. Among completion windows, only those of background mode have other discounts (see below). Only the 24h completion window is currently settable; requests that are not finished by then are cancelled, finished ones are delivered and charged.
Effect assumes offline jobs are at least 20 % of API spend; speed -1 because those jobs return asynchronously; reliability because batch does not count toward standard rate limits.
Background mode (https://developers.openai.com/api/docs/guides/background, checked 2026-12-19, beta, listed models only): a 2-hour window costs "30% below Standard" and an 8-hour window "40% below Standard"; Standard requests outside these windows cannot reuse the cache entries that 2-hour and 8-hour requests create.
