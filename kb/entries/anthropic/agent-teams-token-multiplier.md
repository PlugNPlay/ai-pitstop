---
id: agent-teams-token-multiplier
title: Claude Code agent teams use about 7x more tokens than standard sessions in plan mode
category: model
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "Agent teams use approximately 7x more tokens than standard sessions when teammates run in plan mode"
applies_to: [Claude Code]
effect: {cost: 1, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Per the Claude Code cost page, agent teams whose teammates run in plan mode use approximately 7x the tokens of a standard session.

## How to use
Reserve agent teams for work that needs parallel teammates; flag routine use. Related: mandatory-subagent-delegation-adds-cost.

## Caveats
Figure is Anthropic's, for plan mode.
Effect assumes agent teams used for tasks a single session could do.
