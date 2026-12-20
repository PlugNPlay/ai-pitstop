---
id: google-batch-50-percent
title: Gemini Batch API costs 50 percent less
category: plan
provider: google
trust: official
source: https://aistudio.google.com/docs/pricing
retrieved: 2026-12-19
quote: "Batch API (50% cost reduction)"
applies_to: [Gemini API]
effect: {cost: 2, quality: 0, speed: -1, reliability: 0.5}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Batch requests are priced 50 percent below standard and have rate limits separate from non-batch calls.

## How to use
Route non-interactive jobs (evals, bulk extraction) through batch.

## Caveats
Batch has per-tier enqueued-token caps and a concurrency limit, see the rate limits page.
Gemini Helium: Batch and Flex both cost half of Standard ($0.75 input, $3.75 output; https://aistudio.google.com/docs/pricing#gemini-helium). Exception: on Gemini 3.1 Pro Preview, Gemini 3 Flash Preview and Gemini 2.5 Flash-Lite cached input costs the same in Batch as in Standard.
Effect assumes offline jobs are at least 20 % of API spend; speed -1 because those jobs return asynchronously; reliability from the separate rate limits.
