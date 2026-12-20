---
id: claude-code-interview-before-spec
title: When the goal is unclear, let the assistant interview you and write a spec first
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/best-practices
retrieved: 2026-12-19
quote: "When you don't know exactly what you want yet, you don't have to work it all out before you prompt. Ask Claude to interview you instead"
applies_to: [Claude Code]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
When the goal is still unclear, having the assistant interview you and write the result to a spec file before building is a documented practice.

Source evidence: The Claude Code docs suggest asking Claude to interview you when you do not know yet exactly what you want, and then to write the result to a spec file.

## How to use
For vague, larger tasks: prompt "Interview me until you could write the spec, then write it to SPEC.md". Skip it for small, clear tasks.

## Caveats
The page gives no measured effect.
Effect assumes larger tasks that start from a vague request and are often reworked.
