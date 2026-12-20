---
id: advisor-model-measure-first
title: Measure before pairing a cheap executor with a stronger advisor model
category: antipattern
provider: general
trust: official
source: https://claude.dev/blog/which-claude-model-should-you-build-with/
retrieved: 2026-12-19
quote: "of the four pairings in its advisor table, none clearly beat its executor alone, and an advisor can help only when the executor consults it. Measure your executor’s consult rate first." ; "It scored 90.1% at $2.92 per attempt. That’s 1.7 points over Opus 5.5 alone at high for about 2.1 times the money."
applies_to: [Claude API advisor tool, any executor-advisor setup]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A cheap model that can ask a stronger one for advice is not a safe saving. Source evidence: none of the four pairings in Anthropic's cost guide clearly beat the executor alone, and one gained 1.7 points for about 2.1 times the money.

## How to use
Where a setup uses an advisor, log how often the executor really asks and compare cost per finished task with two simpler options: the executor alone, and the executor at one effort level higher. Remove the advisor if it does not win. Related: model-per-task-pick, reviewer-per-tool-call-adds-cost.

## Caveats
The pairing with the 1.7-point gain was Opus 5.5 with Fable 5.1 as advisor; the article calls the gain the edge of run-to-run noise. It sees a possible use in agentic work where most turns are routine. The executor asks less often at low effort. The advisor tool is a beta feature.
Effect assumes an advisor setup that was added without a comparison.
