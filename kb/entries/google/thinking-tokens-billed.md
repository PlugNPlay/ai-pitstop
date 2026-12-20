---
id: google-thinking-tokens-billed
title: Gemini bills full thought tokens, not just the visible summary
category: model
provider: google
trust: official
source: https://aistudio.google.com/docs/thinking
retrieved: 2026-12-19
quote: "Pricing is based on the full thought tokens the model needs to generate, despite only the summary being output from the API."
applies_to: [Gemini thinking models]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
With thinking on, response pricing is output tokens plus thinking tokens, and thinking is billed at its full length even though only a summary is returned.

## How to use
Measure thought tokens from usage metadata when estimating cost; visible output length understates spend.

## Caveats
Applies only when thinking is on.
