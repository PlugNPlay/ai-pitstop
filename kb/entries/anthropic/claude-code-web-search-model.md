---
id: claude-code-web-search-model
title: Choose a cheaper model for web searches in Claude Code
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/env-vars
retrieved: 2026-12-19
quote: "searches and summarizes the results in local sessions: an alias such as `sonnet`, a full model ID, or `inherit` for the model that requested the search."
applies_to: [Claude Code]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
`CLAUDE_CODE_WEB_SEARCH_MODEL` sets the model that runs web searches and summarizes their results, separately from the model of the session.

## How to use
First check which model runs your searches: run one search with `claude -p … --output-format json`, with WebSearch allowed (`--allowedTools WebSearch`), and read `webSearchRequests` for each model under `modelUsage`. Change it only if that model is larger than the task needs: in setups with a lot of web research set the variable to a smaller model and compare a few answers, sources included. Use a stronger model or `inherit` where the summaries miss important details. Related: model-per-task-pick, claude-code-explore-subagent-model.

## Caveats
Needs Claude Code v2.1.349 or later and applies to local sessions. A model that `availableModels` blocks is ignored. The page does not say which model is used when the variable is not set, and gives no figures for the saving. In our own probe (one call per setting, Claude Code 2.1.355, Opus 5.6 session) the search ran on Haiku 5.5 with the variable unset, the same as with `haiku`; with `inherit` it ran on the session's model. This is a single observation, not a documented default, and may change between versions.
Effect assumes frequent web searches that ran on a larger model before the change.
