---
id: tool-search-defer-tools
title: Keep the upfront tool set small and load rarely used tools on demand
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool
retrieved: 2026-12-19
quote: "Tool search typically reduces this by over 85 percent, loading only the 3–5 tools Claude needs for a given request." ; "Claude’s ability to pick the right tool degrades once you exceed 30–50 available tools."
applies_to: [Claude API, Claude Code, OpenAI API]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
observed_on: [claude-haiku-5-5, claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Every tool definition offered upfront costs input tokens on each request, and tool choice gets worse with many tools. Loading rarely used tools on demand (tool search, deferred loading) addresses both. Source evidence: Anthropic says tool search typically cuts tool-definition tokens by over 85 percent and that tool choice degrades beyond 30-50 tools.

## How to use
Count the tools (including MCP servers) offered at session start; if there are dozens, defer the rarely used ones and keep the few most used ones always loaded. In your own harness prefer a few general tools (shell, SQL) to many overlapping ones, and group tools by what the user wants to do, not one per API call. Related: cli-over-mcp-context, claude-code-disable-claudeai-connectors.

## Caveats
The same Anthropic page advises keeping the 3-5 most used tools non-deferred. OpenAI: "Aim for fewer than 20 functions available at the start of a turn" (https://developers.openai.com/api/docs/guides/function-calling); OpenAI tool search loads discovered tools at the end of the context, "This allows the model's cache to be preserved from one request to another, lowering overall costs and boosting speed." (https://developers.openai.com/api/docs/guides/tools-tool-search). The 85 percent figure is Anthropic's and was not reproduced here.
On tool design: "We recommend tools grouped by user intent (not one tool per API) because once you exceed 30-50 tool definitions in the system prompt, tool choice tends to degrade." (https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop); "Keep narrow tools that enforce a boundary or that testing shows are useful." (https://claude.dev/blog/unhobbling-agent-harnesses/).
Effect assumes a setup with dozens of upfront tools of which most requests use few.
Own measurement (`kb/measurements/tool-search-defer-tools/`): with dozens of unused MCP tools in Claude Code every request got clearly larger when tool search was off, but the cost of a short task did not differ beyond the noise on Haiku 5.5 and Opus 5.5, because the extra tokens came from the prompt cache. Cost lowered from 1 to 0.5 on 2026-12-19 for this reason. What remains is space in the context, most useful in long sessions, and the first request with a cold cache. Better tool choice was not measured.
