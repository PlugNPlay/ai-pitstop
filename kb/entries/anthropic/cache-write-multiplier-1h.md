---
id: cache-write-multiplier-1h
title: Prompt cache writes with 1 hour TTL cost 2x base input
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "1-hour cache write | 2x base input price | Cache valid for 1 hour" ; "The 5-minute cache saves money after one read, and the 1-hour cache after two."
applies_to: [Claude API, all Claude models]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
review_after: 2027-03-19
---

## Claim
Writing a prefix to the 1-hour prompt cache costs 2x the base input price. The pricing page says caching with the 1-hour duration saves money after two cache reads.

## How to use
Own inference from the 5-minute expiry and the break-even (not stated as a rule on the page): use the 1h TTL only for prefixes that are re-read at least twice and are idle for more than 5 minutes between uses. For bursts of work that never idle past 5 minutes the cheaper 5-minute write is better. See cache-write-multiplier-5m.

## Caveats
Quotes are a table row (prompt caching multipliers table) and the break-even sentence below it on the same page. Price and break-even of the 5-minute write: cache-write-multiplier-5m. Cache-read multiplier differs per model (0.1x on most models, see cache-read-multiplier-new-models). The multipliers stack with batch and data-residency modifiers.
These are API prices. How cache writes count toward subscription limits is not documented, see claude-code-cache-ttl-config.
Effect assumes the TTL currently does not fit the usage pattern (1h on bursts, or 5m with idle gaps) and cache writes are about a third of cost (estimate, not from the pricing page).
