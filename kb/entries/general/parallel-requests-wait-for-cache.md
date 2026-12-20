---
id: parallel-requests-wait-for-cache
title: For parallel requests on a shared prefix, wait for the first response before sending the rest
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
retrieved: 2026-12-19
quote: "A cache entry becomes available only after the first response starts. To get cache hits on parallel requests, wait for the first response before you send the rest."
applies_to: [Claude API]
effect: {cost: 1, quality: 0, speed: -0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A cache entry becomes usable only once the first response starts, so N simultaneous requests with the same prefix can each pay a cache write. Sending one request first and the rest after it starts lets them read the cache.

## How to use
Check fan-out code (batch jobs, parallel subagents) that sends many requests with a shared prefix at once. Related: cache-write-multiplier-5m.

## Caveats
Documented for the Claude API; other providers not checked. Waiting adds the first request's time to first token.
Effect assumes fan-outs of several requests on a large shared prefix.
