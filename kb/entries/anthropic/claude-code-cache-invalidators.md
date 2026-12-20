---
id: claude-code-cache-invalidators
title: Switching model mid-session in Claude Code rebuilds the whole cache
category: antipattern
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/prompt-caching
retrieved: 2026-12-19
quote: "Each model has its own cache. Switching with `/model` means the next request reads the entire conversation history with no cache hits, even though the content is identical."
applies_to: [Claude Code]
effect: {cost: 1.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-03-19
---

## Claim
Model switches, some effort changes, fast mode toggles and MCP server changes (without tool search) each cause one expensive uncached turn. Compaction is different: it replaces only the conversation part, and its summary request reads the cache while that is still warm.

## How to use
When reviewing a Claude Code setup, look for frequent /model switches, opusplan toggles and skills with a model override. Pick model and effort at session start and compact at natural breaks. If a model switch is needed in the middle of work, make the uncached turn small first: run `/compact`, or start a fresh session with a short written plan.

## Caveats
The same page lists actions that keep the cache (editing CLAUDE.md mid-session, plan mode, skills, rewind). Behavior is version dependent. Effort exception: with an API key or a Claude subscription, changing effort keeps the cache on Opus 5.5, Sonnet 5.5, Haiku 5.5 (and Fable 5.1 and later); on most other models, and on Bedrock, Google Cloud's Agent Platform or a Claude apps gateway, an effort change rebuilds the cache; the same holds when CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS is set or the organization has a HIPAA configuration (source: https://code.claude.com/docs/en/prompt-caching, section Changing effort level).
Compaction: "the turn after compaction rebuilds the conversation cache for only the much shorter history, so that turn isn't the slow part." Once the cache lifetime has passed, the summary request itself is uncached. Advice for a model switch: "To make that turn smaller, run /compact first in Claude Code, or start a fresh session with a short written plan." (https://claude.dev/blog/which-claude-model-should-you-build-with/)
Conflict on effort: the changelog for 2.1.347 says that on Bedrock, Google Cloud and the Claude apps gateway "with newer models, changing effort keeps the prompt cache" (https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), while the prompt-caching page (read 2026-12-19) still lists these platforms as rebuilding it. Check the cache fields of your own usage data there.
Effect assumes one or more model switches per long session; one uncached turn on a large context costs about as much as many cached turns.
Own measurement (`kb/measurements/claude-code-cache-invalidators/`): in resumed sessions on Haiku 5.5 a switch to another model, and one more MCP server with tool search off, rebuilt the whole cache. An effort change, one more built-in tool and one more MCP server with tool search on kept it. Tokens were measured, not cost, so the cost value stays an estimate. Fast mode and compaction were not measured.
