---
id: eval-repeat-runs-and-cost
title: Run each eval task several times and record cost, time and false alarms
category: technique
provider: general
trust: official
source: https://claude.com/resources/articles/how-teams-evaluate-new-models
retrieved: 2026-12-19
quote: "One run tells you what a model can do, repeated runs tell you what it will do" ; "If you measure only bugs caught, you can reward a model for raising every possible concern." ; "Retire tasks and build harder ones as your eval nears saturation."
applies_to: [any model or prompt comparison]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A pass rate from single runs is not enough to choose a model or a prompt. Repeated runs show how steady the result is, and cost, time and tool calls show its price.

## How to use
For each comparison run every task several times, record tokens, cost, time and tool calls next to the score, and look at which tasks changed sides, not only at the total. For review or detection tasks count false alarms as well as misses. Replace tasks that every model passes. Related: effort-sweep-own-evals, model-per-task-pick.

## Caveats
The quotes are from firms that Anthropic interviewed (Box, Deloitte) and from the article's own advice. How many runs are enough is not stated. Another Anthropic article gives a reason for repeats: "run each task more than once, since a break like this one only showed up in one run out of two." (https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)
Effect assumes decisions about models or prompts that now rest on single runs.
