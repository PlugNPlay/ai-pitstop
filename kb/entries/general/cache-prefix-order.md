---
id: cache-prefix-order
title: Keep stable content before changing content so the cached prompt prefix stays identical
category: antipattern
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
retrieved: 2026-12-19
quote: "Cache prefixes are created in the following order: `tools`, `system`, then `messages`."
applies_to: [Claude API, Claude Code]
effect: {cost: 2, quality: 0, speed: 1, reliability: 0}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Prompt caches match an identical prefix, so stable content (tools, instructions, reference material) goes first and per-request values last. Anthropic and OpenAI document this; the Claude order is tools, system, messages.

Source evidence: Prompt caching matches a prefix in the order tools, system, messages. A change at one level invalidates that level and everything after it. Cache hits need exactly identical content up to the cache breakpoint.

## How to use
Audit prompts for volatile content (timestamps, request IDs, reordered or edited tool lists) placed early in the prefix. Move stable content first and volatile content last.

## Caveats
Modifying tool definitions invalidates the whole cache per the source's invalidation table. Tool choice changes only affect message blocks.
Effect assumes a large stable prefix reused within the TTL that currently misses the cache because volatile content sits early.
Merged 2026-12-13 from openai-cache-static-content-first: OpenAI documents the same rule, "Put stable developer instructions and shared reference material first." (https://developers.openai.com/api/docs/guides/prompt-caching, retrieved 2026-11-27); mechanism and pricing differ per provider. Gemini 4 specifics: google-gemini-4-request-order-cache.
Own measurement (`kb/measurements/cache-prefix-order/`): in Claude Code with Haiku 5.5 a changed line in the system prompt rebuilt the whole cache, the same line in the last message did not. With its default system prompt snapshot, Claude Code resends the recorded system prompt when a session is resumed, and the cache was kept in that case too. Tokens were measured, not cost, so the cost value stays an estimate.
