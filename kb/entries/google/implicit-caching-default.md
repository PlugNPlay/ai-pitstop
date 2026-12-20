---
id: google-implicit-caching-default
title: Gemini implicit caching is on by default
category: technique
provider: google
trust: official
source: https://aistudio.google.com/docs/caching
retrieved: 2026-12-19
quote: "Implicit caching is enabled by default on all Gemini 2.5 and newer models." ; "You pay no storage fees. Cache writes have no surcharge today. Starting January 12, 2027, cache writes on all Gemini 4 models cost 1.25x your service tier's base input rate"
applies_to: [Gemini 2.5 and newer]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-01-05
---

## Claim
No setup is needed: when a request matches a cached prefix, the cached tokens are billed at the cached input rate, with no storage fee and, until 2027-01-11, no cache-write surcharge. From 2027-01-12 cache writes on Gemini 4 models cost 1.25x base input.

## How to use
Keep shared content at the start of requests so implicit hits occur; check usage metadata (`usage.total_cached_tokens`) for cached token counts. On Gemini 4 the order of the request matters, see google-gemini-4-request-order-cache.

## Caveats
Opportunistic: the page guarantees neither retention nor savings; the in-memory lifetime is best effort, up to 24 hours. Minimum 4,096 input tokens on Gemini 4 and Gemini 3 models, 2,048 on Gemini 2.5. Per the page's table the discount on cached tokens is 95% on Gemini 4 models and 90% on Gemini 3.8 Flash and 3.6 Flash; Gemini 3.1 Pro Preview differs by tier. Gemini Helium: 4,096 tokens minimum, 95% discount, implicit caching only (https://aistudio.google.com/docs/whats-new-gemini-helium). Gemini 4 may also keep evicted prefixes on SSD for up to 12 hours at no storage fee, except for projects with an approved zero data retention exception (release notes 2026-12-04). Gemini 4 models and the Interactions API support implicit caching only; explicit caches exist for Gemini 3 and 2.5 models in the generateContent API.
Change on 2027-01-12 (caching page): in exchange there is "a default minimum 5-minute TTL for the 95% read discount (0.05x)", and cache writes can be opted out of per request; the caching page says "Batch jobs are not part of this change and continue to use free implicit caching with no cache-write charges for now." Re-check this entry after that date.
Effect assumes shared content is currently placed after variable content.
