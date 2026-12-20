---
id: claude-code-disable-claudeai-connectors
title: Turn off claude.ai connectors in Claude Code with disableClaudeAiConnectors
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/mcp
retrieved: 2026-12-19
quote: "To turn off the claude.ai connectors that Claude Code fetches itself, set the `disableClaudeAiConnectors` setting to `true` in any settings scope:" ; "You can also set the `ENABLE_CLAUDEAI_MCP_SERVERS` environment variable to `false`, which has the same effect for the current shell session:"
applies_to: [Claude Code]
effect: {cost: 1.5, quality: 0.5, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Setting `disableClaudeAiConnectors` to `true` in any settings scope, or running with `ENABLE_CLAUDEAI_MCP_SERVERS=false`, stops Claude Code from loading the claude.ai connectors it fetches itself (their tools, and with them any skills they provide).

## How to use
If a setup does not use claude.ai connectors (Slack, Gmail, ...), disable them to save context and avoid unused tool definitions. Check `/context` and `/mcp` for entries named `claude.ai ...`. Single connectors can be blocked via `deniedMcpServers`.

## Caveats
Effect mapping: the measured value is the context share of connector tool listings early in a session; over long sessions the share falls, so cost is mapped to +1.5, not +2 (own numbers in the measurement files). Scales with connector count.
Official docs (checked 2026-12-13): "Connectors a cloud host delivers stay on when you set `disableClaudeAiConnectors`." In the desktop app's local and SSH sessions the setting applies only from managed settings that reach the session and needs Claude Desktop v6.6395.0 or later; some no-sign-in connectors (such as Claude Docs) stay on there. Individual connectors can be blocked with `deniedMcpServers` or toggled per project with `/mcp`. Earlier statements ("true in any source wins", `--mcp-config` unaffected) are no longer on the page and were removed. Measured effect in own setups: kb/measurements/claude-code-disable-claudeai-connectors/.
