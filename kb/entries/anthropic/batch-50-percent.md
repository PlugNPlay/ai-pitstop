---
id: batch-50-percent
title: Batch API halves input and output price
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "The Batch API allows asynchronous processing of large volumes of requests with a 50 percent discount on both input and output tokens."
applies_to: [Claude API]
effect: {cost: 2, quality: 0, speed: -1, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Non-urgent workloads can run through the Batch API at 50 percent off input and output tokens. Batch and caching discounts can be combined.

## How to use
Flag offline jobs (evals, bulk classification, nightly reports) that run synchronously.

## Caveats
Fast mode is not available with the Batch API. Batch is asynchronous, so unsuitable for interactive use.
Effect assumes offline jobs are at least 20 % of API spend; speed -1 because those jobs return asynchronously instead of at once.
