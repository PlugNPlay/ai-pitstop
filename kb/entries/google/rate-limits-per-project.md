---
id: google-rate-limits-per-project
title: Gemini rate limits apply per project and usage tier
category: plan
provider: google
trust: official
source: https://aistudio.google.com/docs/rate-limits
retrieved: 2026-12-19
quote: "Rate limits are applied per project, not per API key."
applies_to: [Gemini API]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Limits are per project and tied to the usage tier; tiers upgrade automatically (Prepay: by total credits added; Postpay: by cumulative payments plus time since the first payment), and daily request quotas reset at midnight Pacific time.

## How to use
Creating more API keys inside one project does not raise limits; check the project's tier before redesigning for throughput.

## Caveats
The limits of the standard models are shown in Google AI Studio, not on the page; the page has tables for some special models and for Batch. Some accounts also have a spend limit per rolling 10 minutes ($10 in Tier 1, $200 in Tiers 2 and 3); exceeding it returns 429. Batch has its own separate limits. Tier rules checked 2026-12-13: "Upgrades to Tiers 2 and 3 are based on total credits added to your Prepay balance"; for Postpay, "total cumulative payments on Google Cloud services" and "time elapsed since the first successful payment".
