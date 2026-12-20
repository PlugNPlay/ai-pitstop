---
id: claude-code-auto-mode-old-allow-rules
title: Old specific allow rules bypass the safety check of auto mode
category: antipattern
provider: anthropic
trust: official
source: https://claude.dev/blog/rethinking-claude-code-best-practices/
retrieved: 2026-12-19
quote: "A rule like Bash(git push *) also matches git push --force, so that usually just runs without the classifier ever seeing it."
applies_to: [Claude Code]
effect: {cost: 0, quality: 0, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
In auto mode a classifier checks risky commands. A specific allow rule from earlier times lets its commands run without that check, including dangerous variants that the rule also matches.

## How to use
Before using auto mode go through the allow rules with `/permissions` and delete those that can match something irreversible (pushes, deletions, deployments). Or set `autoMode.classifyAllShell` to `true` in your own `~/.claude/settings.json`, which suspends the shell allow rules while auto mode is active; an `autoMode` block in the settings files of a project is not read. Related: permission-rules-need-sandbox, deterministic-controls-vs-instructions.

## Caveats
Setting: https://code.claude.com/docs/en/auto-mode-config; it covers Bash and PowerShell rules. The classifier is no full protection either. Its requests can cost tokens, see claude-code-auto-mode-update-before-2027-02-16.
Effect assumes auto mode with allow rules that were collected in an earlier permission mode.
