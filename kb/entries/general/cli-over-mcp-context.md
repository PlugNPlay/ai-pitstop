---
id: cli-over-mcp-context
title: A CLI tool costs less context than an MCP server for the same service
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "Tools like `gh`, `aws`, `gcloud`, and `sentry-cli` are still more context-efficient than MCP servers because they don't add any per-tool listing."
applies_to: [Claude Code, any agent harness with shell access]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5, claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Where the agent has a shell, a command-line tool for a service adds no per-tool listing to the context, while an MCP server for the same service does. Source evidence: the Claude Code cost page names gh, aws, gcloud and sentry-cli as more context-efficient than MCP servers.

## How to use
For each MCP server, check whether a well-known CLI covers the same tasks; prefer the CLI where the agent already uses a shell and the server adds many tools. Related: tool-search-defer-tools.

## Caveats
The page says "still", i.e. even with tool search deferring MCP tools. An MCP server can offer structured results or auth handling a CLI lacks.
Effect assumes MCP servers with many tools that duplicate an available CLI.
Own measurement (`kb/measurements/cli-over-mcp-context/`): in Claude Code with tool search on (the default), a connected but unused MCP server with dozens of tools added a small fixed amount to the first request and no cost difference beyond the noise on Haiku 5.5 and Opus 5.5. Cost lowered from 0.5 to 0 on 2026-12-19. Without tool search the listing is much larger, see tool-search-defer-tools. The same job done once by command line and once by MCP calls was not compared.
