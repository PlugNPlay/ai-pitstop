---
id: claude-code-long-context
title: Every request carries the whole conversation; start fresh between unrelated tasks
category: antipattern
provider: general
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "so a one-line question in a session that has been open all day still draws usage for the whole conversation." ; "When you want a fresh start instead of continuity, `/clear` costs nothing"
applies_to: [Claude Code]
effect: {cost: 1, quality: 0.5, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Chat-style agents send the whole conversation with every request, so a long-open session makes even trivial questions expensive; start a fresh session between unrelated tasks.

Source evidence: Claude Code sends the full conversation with every request; even with cache reads at the cached rate, a trivial question in a long-open session draws usage for the whole conversation. `/clear` starts fresh at no cost.

## How to use
Recommend `/clear` between unrelated tasks (use `/rename` first to find the session later) and compacting at natural breaks. On Pro/Max/Ultra/Team/Enterprise plans `/usage` shows a plan-usage breakdown with recommendations (long context and cache misses are covered when they account for 10% or more of recent usage). Idle compaction exists and can be switched off via the `idleCompaction` setting (https://code.claude.com/docs/en/prompt-caching).

## Caveats
`/compact` itself reads the whole conversation, so compacting a large context is a large request. A fresh start saves only while little has to be read again: clearing at a fixed size in the middle of a task can cost more than it saves (own measurement, `kb/measurements/claude-code-long-context/`). First message after a break longer than the cache lifetime reprocesses the full context. Other idle drivers: scheduled tasks, cross-session messages, goal check-ins.
Cost lowered from 2 to 1 on 2026-12-13: the own measurement shows that the saving depends on how much has to be read again after a fresh start and can turn negative. Effect assumes sessions kept open across unrelated tasks, so average context is several times what the current task needs.
Own measurement (`kb/measurements/claude-code-long-context/`): on Haiku 5.5 the same small question cost several times as much in a session full of unrelated text as in a new one. This is the case "unrelated tasks"; see above for a fresh start in the middle of a task.
