---
id: effort-change-breaks-cache
title: Changing top-level output_config.effort between requests can invalidate the prompt cache (per-message effort keeps it)
category: antipattern
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/effort
retrieved: 2026-12-19
quote: "Because top-level effort shapes the rendered prompt, changing it between requests can invalidate cached prefixes from earlier turns."
applies_to: [Claude API, Claude Opus 5.5, Claude Sonnet 5.5, Claude Haiku 5.5, Claude Fable 5.2, Claude Fable 5.1]
effect: {cost: 1.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
On the Claude API, changing the top-level `output_config.effort` value between requests can invalidate cached messages, on every model including Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.x. On models that support per-message effort (Fable 5.2/5.1, Opus 5.5/5, Sonnet 5.5, Haiku 5.5, beta, supported platforms only) a change carried in a system message inside `messages` keeps the cache. Setting effort explicitly to the model default is the same as omitting it.

## How to use
If a setup varies effort per turn via the API, check whether it uses per-message effort or silently loses the cache; otherwise fix effort per workload. Append the effort message at the end of `messages` and leave it there. Not an antipattern for per-message effort, or for Claude Code on the models and setups listed in claude-code-cache-invalidators.

## Caveats
Scope is the raw Claude API (top-level parameter). Claude Code documents that, with an API key or a Claude subscription, an effort change keeps the cache on Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.1+, but not with CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS set or in an organization with a HIPAA configuration (other platforms and the conflict about them: claude-code-cache-invalidators); the two do not conflict because they describe different mechanisms (API top-level parameter vs. Claude Code's own handling; how Claude Code sends it is not stated in the sources, unverified). Per-message effort needs adaptive thinking: with thinking disabled (Opus 5, Haiku 5.5) or `between_tools` (Sonnet 5.5) a differing per-message effort returns a 400. Fable 5 does not support it: "Models without it, such as Claude Fable 5, return `output_config.effort requires a model that supports per-turn effort; this model does not`." (https://platform.claude.com/docs/en/build-with-claude/effort-per-message). The same page: "The new level starts at a `user` turn with new input", and a turn with only `tool_result` blocks does not count; on models with preserved thinking, moving or removing the effort message invalidates the thinking blocks after it. Sources: https://platform.claude.com/docs/en/build-with-claude/effort and https://platform.claude.com/docs/en/build-with-claude/prompt-caching (Effort setting row: "On models that support per-message effort, an effort change carried in a `role: "system"` message inside `messages` leaves the cached prefix intact."). Claude Code side: https://code.claude.com/docs/en/prompt-caching.
Effect assumes top-level effort changes every few turns in long multi-turn API conversations.
Other providers: for supported GPT-6 and later models in standard, single-agent mode, OpenAI documents a cache-keeping way to change reasoning effort mid-conversation (`configuration_update`): "Add the update between responses while leaving the request-level `reasoning.effort` unchanged." and "This preserves the original prompt prefix for prompt caching." (https://developers.openai.com/api/docs/guides/reasoning, checked 2026-12-13). Provider-neutral rule: change effort through a per-turn mechanism, not the request-level setting, where the API offers one.
