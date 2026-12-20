---
id: cache-minimum-length-silent
title: Prompts below the minimum cacheable length are silently not cached
category: model
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
retrieved: 2026-12-19
quote: "The API processes a prompt below the minimum without caching it, even if you mark it for caching, and returns no error."
applies_to: [Claude API]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Each Claude model has a minimum cacheable prompt length; shorter prefixes are processed without caching and no error is returned.

## How to use
Where caching seems to have no effect, check the cache fields in the usage data and the prefix length against the per-model minimum on the page.

## Caveats
Minimums differ per model; see the page table.
Effect assumes a setup that believes it caches short prefixes.
