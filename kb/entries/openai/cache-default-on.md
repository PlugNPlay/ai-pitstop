---
id: openai-cache-default-on
title: OpenAI prompt caching is on by default
category: technique
provider: openai
trust: official
source: https://developers.openai.com/api/docs/guides/prompt-caching
retrieved: 2026-12-19
quote: "Prompt caching is enabled by default for supported OpenAI models."
applies_to: [OpenAI API]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Caching needs no opt-in on supported models; the benefit depends on prompt structure. The page describes a reduced cached-input rate for reused tokens.

## How to use
Check that prompts share a long identical prefix and read cached-token counts from usage to confirm hits.

## Caveats
On GPT-5.6 and later OpenAI handles cache routing automatically; per the page (checked 2026-12-19) "the key is not needed to optimize caching" and `prompt_cache_key` serves separate cache accounting per customer or user. On models before GPT-5.6 a stable `prompt_cache_key` matters: it "is important for optimizing cache hit rates". Caching is not free to fill on these models: "For GPT-5.6 and later, cache writes cost 1.25× the standard, uncached input-token rate for the default 30-minute lifetime." A 12-hour lifetime costs 2.5x input to write. Reuse decides whether caching pays off.
