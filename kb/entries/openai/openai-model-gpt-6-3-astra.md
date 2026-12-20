---
id: openai-model-gpt-6-3-astra
title: GPT-6.3 Astra price
category: model
provider: openai
trust: official
source: https://developers.openai.com/api/docs/pricing
retrieved: 2026-12-19
quote: "gpt-6.3-astra Short $8.00 Long $16.00 Short $40.00 Long $60.00 Short $0.40 Long $0.80" ; "Above 272,000 input tokens, Long rates apply to all input and output tokens in that request." ; "These models don’t support Flex processing."
applies_to: [gpt-6.3-astra]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [gpt-6.3-astra]
review_after: 2027-03-19
---

## Claim
Standard price of gpt-6.3-astra per 1M tokens: $8.00 input, $40.00 output, $0.40 cached input. Above 272,000 input tokens the whole request costs $16.00 input, $60.00 output and $0.80 cached input. There is no Flex processing for this model.

## How to use
Keep requests below 272,000 input tokens where possible, cached input counts too. Use Batch for work that can wait. When moving from gpt-6.2-astra remove the reasoning mode `pro` and change the service tier `ultrafast` to `fast`. Compare with gpt-6.2-sol ($2.00 input) per finished task. Related: openai-model-gpt-6-2-sol-price, openai-batch-50-percent.

## Caveats
Columns in the source: input, output, cached input, cache write 30 minutes, cache write 12 hours, each with a short and a long context price; the quote leaves out the cache writes. gpt-6.2-astra has the same prices. No Pro mode and no Ultrafast mode: https://developers.openai.com/api/docs/guides/latest-model. In the Agents API leaving out the tier keeps the old `ultrafast` value and the update fails.
