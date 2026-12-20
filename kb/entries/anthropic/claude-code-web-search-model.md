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
In setups with a lot of web research set it to a smaller model and compare a few answers, sources included. Use a stronger model or `inherit` where the summaries miss important details. Related: model-per-task-pick, claude-code-explore-subagent-model.

## Caveats
Needs Claude Code v2.1.349 or later and applies to local sessions. A model that `availableModels` blocks is ignored. The page does not say which model is used when the variable is not set, and gives no figures for the saving.
Effect assumes frequent web searches.
