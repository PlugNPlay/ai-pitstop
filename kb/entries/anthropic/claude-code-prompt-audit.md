---
id: claude-code-prompt-audit
title: /doctor prompt-audit finds outdated or conflicting instructions in a Claude Code setup
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/memory
retrieved: 2026-12-19
quote: "Claude looks for problems such as instructions written for older models, references to files or commands that don't exist, and files that contradict each other."
applies_to: [Claude Code]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
`/doctor prompt-audit` checks a Claude Code setup's instruction files for outdated, broken or contradicting content and reports findings with proposed edits; nothing changes until you ask Claude to apply them.

## How to use
Recommend it as a first pass over CLAUDE.md, rules, skills, commands, subagents and output styles, and again after a model change. Judge each finding against the setup's goal, see aggressive-emphasis-overtriggers and verification-ritual-adds-cost for the patterns behind it. For your own harness on the Claude Platform, `/claude-api prompt-audit` checks prompts, tool descriptions and skills, and `/claude-api harness-audit` checks the harness code.

## Caveats
Requires Claude Code v2.1.283 or later and the bundled `/claude-api` skill; not available if that skill is switched off. An Anthropic blog post (https://claude.dev/blog/unhobbling-agent-harnesses, 2026-12-08) reports that the audit commands cut cost per ticket by about 23% on average on a toy benchmark into which the authors had planted the patterns themselves, and calls this illustrative.
Effect assumes instruction files that have grown over several model generations.
Own measurement (`kb/measurements/claude-code-prompt-audit/`): working rules written for older models made a small support task clearly more expensive than the same rules after the audit, on Opus 5.5 and Haiku 5.5, with the same points. The old rules were written for the measurement, so this is an upper bound and not an average setup; the cost of the audit itself is not counted.
