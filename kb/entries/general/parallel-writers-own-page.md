---
id: parallel-writers-own-page
title: When several agents collect facts, give each source its own page and one writer
category: technique
provider: general
trust: official
source: https://www.anthropic.com/research/components-of-agent-memory
retrieved: 2026-12-19
quote: "Left: several agents writing to one shared page; 41 of 57 facts survived. Right: one agent per contract, each writing its own page and quoting terms word for word; 57 of 57 facts survived."
applies_to: [any setup with parallel agents that write shared notes]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Parallel agents that write into one shared page can lose facts. One page per source with a single writer who quotes the important terms keeps them. Source evidence: 57 of 57 facts survived this way, against 41 of 57 on a shared page.

## How to use
Check fan-outs that collect results in one file or table. Let each agent write its own file and build the overview afterwards, with a script or one agent. Ask for word-for-word quotes of numbers, names and conditions. Related: subagents-offload-context, single-agent-before-multi-agent.

## Caveats
One test with contract texts. Two things changed at once, separate pages and quoting word for word, so the share of each is not known.
Effect assumes several agents that now write to the same file.
Own measurement (`kb/measurements/parallel-writers-own-page/`): on Haiku 5.5 there was no difference in the points for facts kept, with practically full points in all arms. A benefit of separate pages for the facts kept could therefore not show. The shared page was clearly more expensive than separate pages at the same score.
