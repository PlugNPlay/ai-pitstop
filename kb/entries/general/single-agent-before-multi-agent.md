---
id: single-agent-before-multi-agent
title: Start with one agent loop plus skills before building routers, planners and domain agents
category: technique
provider: general
trust: official
source: https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop
retrieved: 2026-12-19
quote: "In our comparisons across several enterprise deployments, a single agent with skills frequently outperformed both the one-prompt-for-everything design and the subagent design on quality, and often at a lower cost and latency per task."
applies_to: [any agent harness, Claude API, Claude Code]
effect: {cost: 1, quality: 0.5, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
One agent loop that loads skills and tools on demand is the better starting point than a router, a planner and one agent per domain. Source evidence: Anthropic reports that this design frequently beat the subagent design on quality in several enterprise deployments, often at lower cost and latency.

## How to use
In setups with several standing agents, ask for each one which measured problem it solves. Good reasons are a context so full that results get measurably worse, trouble with picking the right tool or conflicting instructions in one system prompt, parallel work whose details can be thrown away, and an independent check. Where agents stay, split by the context each piece needs and let each return a compact result, not by team or topic. Related: subagents-offload-context, skill-progressive-disclosure, tool-search-defer-tools, mandatory-subagent-delegation-adds-cost.

## Caveats
The source gives no figures for quality or cost and no model list; its one speed figure is a single customer whose single loop ran roughly 2x faster; the deployments are Anthropic's customers, so test on your own tasks. It also says: "When agents are split by problem type, they engage in a "telephone game," passing information back and forth with each handoff degrading fidelity." Work larger than one context window is a different case, see subagents-offload-context.
Effect assumes a setup with several standing agents that hand work to each other.
