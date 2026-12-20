---
id: context-clearing-breaks-cache
title: Pruning old tool results breaks the cache: prune rarely and in large blocks
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/context-editing
retrieved: 2026-12-19
quote: "Invalidates cached prompt prefixes when content is cleared. To account for this, clear enough tokens to make the cache invalidation worthwhile."
applies_to: [Claude API, any cached multi-turn harness]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Removing old content from the conversation saves context but invalidates the cached prefix from that point. Frequent small pruning can cost more than it saves. Source evidence: Anthropic's context-editing page advises clearing enough tokens to make the cache invalidation worthwhile.

## How to use
In harnesses that trim history, check how often and how much they trim; prefer rare, large trims over frequent small ones. On Claude models with preserved thinking do not edit earlier messages in the harness; use server-side context editing or keep the history append-only. Related: cache-prefix-order, claude-code-long-context.

## Caveats
The page describes the Claude API context-editing feature (`clear_at_least`); the cache trade-off applies to any harness that edits cached history. On models with preserved thinking a harness that edits earlier turns itself risks more than a cache miss: thinking blocks in later turns can become invalid, and a request that sends them back can get a 400 error (https://platform.claude.com/docs/en/build-with-claude/prompt-caching). Server-side context editing never invalidates thinking blocks.
Effect assumes a harness that trims history in small steps.
