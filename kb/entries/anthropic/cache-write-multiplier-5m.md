---
id: cache-write-multiplier-5m
title: Prompt cache writes (5 min TTL) cost more than normal input
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
retrieved: 2026-12-19
quote: "Cache write tokens with a 5-minute TTL are 1.25 times the base input tokens price."
applies_to: [Claude API, all Claude models]
effect: {cost: 2, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
review_after: 2027-03-19
---

## Claim
Writing a prefix to the default 5-minute cache costs 1.25 times the base input price, so caching only pays off if the prefix is read again within the TTL.

## How to use
Check whether prompts have a large stable prefix that is reused within the TTL. One-off prompts get no benefit and pay the write premium.

## Caveats
The pricing page says caching saves money after one cache read for the 5-minute duration. Read prices differ per model, see cache-read-multiplier-new-models.
Effect assumes the setup leaves a large reused prefix uncached; near 0 where the tool already caches it (Claude Code does). The measured cost value compares caching on vs. off over real transcripts; the choice between 5-minute and 1-hour TTL is a much smaller effect (see the measurement files and cache-write-multiplier-1h).
