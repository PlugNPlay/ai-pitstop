---
id: deterministic-controls-vs-instructions
title: Instructions are usually followed; enforce must-hold rules deterministically
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/best-practices
retrieved: 2026-12-19
quote: "It usually follows your commands" ; "Claude Code applies this every time, no matter what the model decided to do."
applies_to: [Claude Code, Codex]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Prompt instructions, instruction files and skills are followed usually, not always; rules that must always hold need deterministic enforcement such as hooks or permission rules.

Source evidence: Instructions Claude reads (prompt, CLAUDE.md, skill) are usually but not always followed. Hooks, deny rules and managed settings are applied by Claude Code every time.

## How to use
For each rule in CLAUDE.md ask whether it must always hold. A good test is whether a single violation could be undone: wrong code can be reverted, a discarded uncommitted change or a leaked key cannot. If it must hold, move it to a hook, deny rule or managed setting; otherwise leave the decision to Claude. Cut the long or emphatic prose, but keep one plain sentence per hard rule in CLAUDE.md, because auto mode and Project threads read it. In Claude Code also look for hard rules that stand only in `MEMORY.md` and move them: since 2.1.348 the changelog says it is "no longer presented to Claude as instructions it must follow exactly; put strict rules in `CLAUDE.md`".

## Caveats
The page advises letting Claude decide most of the time, because almost every guideline has exceptions. `prompt` and `agent` hooks ask another model and are not deterministic either; for real enforcement the page names `command`, `http` or `mcp_tool` hooks, with `onFailure: "block"` (Claude Code v2.1.295 or later for `command` and `http`, v2.1.328 or later for `mcp_tool`) if the action should also stop when the hook itself fails. The page also lists exceptions for Stop hooks (block limit, structured output). Installed mods are another exception: without managed settings, a `managed-mcp.json` file or a Team or Enterprise login, "the mod can approve a call that a `PreToolUse` hook blocked, and some calls that a deny rule refuses" (https://code.claude.com/docs/en/permissions).
More on where rules live: a limit given only in chat ("don't push until I've seen it") can be lost, "in a long session that message can be gone after a compaction" (https://claude.dev/blog/rethinking-claude-code-best-practices/). Changelog, also the source for `MEMORY.md` above: since 2.1.352 deny and ask rules can target one parameter of an MCP tool. Since 2.1.353 an `mcp_tool` hook blocks the guarded action in some cases when its server connection is lost, unless `"onFailure": "continue"` is set (all https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).
Codex: since CLI 0.173.0 command and MCP tool hooks "can set onFailure to block. A failed PreToolUse check then prevents the tool from running." (https://learn.chatgpt.com/docs/changelog). Limits of command rules: permission-rules-need-sandbox.
Effect assumes must-hold rules currently live only in prose and are sometimes broken.
Own measurement (`kb/measurements/deterministic-controls-vs-instructions/`): on Haiku 5.5 the agent followed a written "log every change" rule in all runs even without the hook, so the hook had nothing to add. A short task with one clear rule; it does not show how often rules are broken in long sessions with many rules.
