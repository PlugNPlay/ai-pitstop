---
id: claude-code-cache-ttl-config
title: Claude Code cache TTL is configurable per bucket (5m or 1h) via settings or env vars
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/prompt-caching
retrieved: 2026-12-19
quote: "Each control takes `5m` or `1h`, and Claude Code ignores any other value." ; "Both settings and both environment variables require Claude Code v2.1.242 or later."
applies_to: [Claude Code]
effect: {cost: 0.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
review_after: 2027-06-19
---

## Claim
The main-conversation TTL is set with the `promptCacheTtl` setting or `CLAUDE_CODE_PROMPT_CACHE_TTL`; subagents and other requests use `subagentPromptCacheTtl` / `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL`. Each takes `5m` or `1h`; other values are ignored. All require Claude Code v2.1.242 or later.

## How to use
API-key users with long idle gaps: consider `promptCacheTtl: 1h` (writes cost more, see cache-write-multiplier-1h). Defaults: claude-code-cache-ttl-defaults.

## Caveats
Precedence: FORCE_PROMPT_CACHING_5M=1, then env var, then setting, then subagent `cacheTtl` frontmatter (v2.1.248+), then ENABLE_PROMPT_CACHING_1H=1, then default. A 1h TTL costs more on short bursts that never idle past 5 minutes. Gateways must forward the `anthropic-beta` header.
Subagent frontmatter: `cacheTtl` sits inside the `experimental` field, and a `1h` value there is ignored while a subscription is running on usage credits.
On a subscription: the official pages we checked (Claude Code costs, prompt caching and errors, and three support articles on plan limits, 2026-12-20) do not say how cache writes and reads count toward the five-hour and weekly limits. Do not promise a saving there; compare your own usage before and after a change.
Effect assumes API-key billing with frequent idle gaps between 5 and 60 minutes.
