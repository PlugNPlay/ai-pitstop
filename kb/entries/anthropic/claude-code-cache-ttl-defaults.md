---
id: claude-code-cache-ttl-defaults
title: Claude Code default cache TTL: 1h main conversation on subscription, 5m for subagents and non-subscription billing
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/prompt-caching
retrieved: 2026-12-19
quote: "Unless you choose a TTL yourself, Claude Code requests the one-hour TTL only on a Claude subscription within your plan's included usage." ; "Subagents fall outside the main-conversation TTL bucket, so they get five minutes even on a subscription until you choose a longer one."
applies_to: [Claude Code]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Without an explicit TTL, Claude Code uses a one-hour cache TTL for the main conversation only on a Claude subscription within plan usage. Subagents (and other requests outside the main conversation) get five minutes even on a subscription. With an API key, cloud provider or usage credits the main conversation defaults to five minutes too.

## How to use
Subscription users: subagent-heavy workflows get only 5m caches; long idle gaps inside subagents re-pay the full prefix. API-key users with long idle gaps: see claude-code-cache-ttl-config. Verify actual TTL with `claude -p "hello" --output-format json` and read `usage.cache_creation`.

## Caveats
Over plan limit (usage credits) the main conversation drops to 5m. A small set of server-controlled helper requests get 1h on subscription.
