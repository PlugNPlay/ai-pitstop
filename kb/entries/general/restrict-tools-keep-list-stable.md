---
id: restrict-tools-keep-list-stable
title: To limit tools for a turn, restrict them and keep the tool list itself unchanged
category: technique
provider: general
trust: official
source: https://developers.openai.com/api/docs/guides/prompt-caching
retrieved: 2026-12-19
quote: "to restrict which tools are callable while keeping the supplied `tools` list stable."
applies_to: [OpenAI API, Claude Code, any cached harness]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Tool definitions are part of the cached prefix, so removing or adding tools between turns can invalidate the cache. Restricting which tools may be called while keeping the list stable avoids that. Source evidence: OpenAI's caching guide (allowed_tools).

## How to use
Check harnesses that change the tool list per turn; with OpenAI use `allowed_tools` instead. With Claude declare the full tool set in `tools`, keep that list and `tool_choice` unchanged, and withdraw or re-offer tools with `tool_removal` and `tool_addition` blocks in a mid-conversation system message (beta, supported models only); otherwise limit the tools by instruction. Related: cache-prefix-order.

## Caveats
The mechanism named on the page is OpenAI's; the page does not cover Claude. The Claude mechanism, its beta headers and the supported models are on https://platform.claude.com/docs/en/build-with-claude/mid-conversation-system-messages (not Claude Sonnet 5). On the Claude API a changed `tool_choice` keeps the cached tools and system prompt but not the messages: "Changes to the `tool_choice` parameter only affect message blocks" (https://platform.claude.com/docs/en/build-with-claude/prompt-caching). Several current Claude models also reject forced values, see forced-tool-choice-400.
Effect assumes a harness that edits the tool list during a conversation.
Own measurement (`kb/measurements/restrict-tools-keep-list-stable/`): in Claude Code with Haiku 5.5, resuming a session without an MCP server that was there before rebuilt the whole cache when tool search was off. With tool search on (the default) the cache was kept, so there is little to gain in that setup. Tokens were measured, not cost, so the cost value stays an estimate.
