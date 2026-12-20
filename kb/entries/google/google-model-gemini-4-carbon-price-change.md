---
id: google-model-gemini-4-carbon-price-change
title: Gemini 4 Carbon costs $4.00 input and $20.00 output per 1M tokens
category: model
provider: google
trust: official
source: https://aistudio.google.com/docs/changelog
retrieved: 2026-12-19
quote: "Standard paid-tier rates are now $4.00 per 1M input tokens, $20.00 per 1M output tokens (including thinking tokens), and $0.20 per 1M cached input tokens" ; "Effective December 15, 2026, API requests to `gemini-4-argon` from existing projects automatically route to" ; "New projects cannot call `gemini-4-argon`."
applies_to: [gemini-4-carbon, gemini-4-argon]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [gemini-4-carbon, gemini-4-argon]
review_after: 2027-01-15
---

## Claim
The Standard paid price of gemini-4-carbon is $4.00 per 1M input tokens and $20.00 per 1M output tokens, thinking tokens included; cached input costs $0.20. gemini-4-argon is deprecated: since 2026-12-15 requests from existing projects route to gemini-4-carbon at Carbon rates, and new projects cannot call it.

## How to use
Re-run cost estimates that still use the introductory price before December 2026 ($2.00 input, $10.00 output). Replace gemini-4-argon in configs: existing projects get Carbon without a code change, new ones an error. For faster answers the release notes point to gemini-4-neon; compare on own evals.

## Caveats
Standard tab, Paid Tier; the Batch tab of the pricing page (https://aistudio.google.com/docs/pricing#gemini-4-carbon) lists $2.00 input and $10.00 output. The introductory price is from the pricing page, read 2026-11-27; the changelog says it ended on 2026-11-30. Capability claims need own evals.
