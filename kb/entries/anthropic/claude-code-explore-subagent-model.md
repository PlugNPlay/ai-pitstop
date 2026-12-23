---
id: claude-code-explore-subagent-model
title: Explore runs on the model of the session; define your own to keep searches cheap
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/sub-agents
retrieved: 2026-12-19
quote: "A user or project subagent named `Explore` overrides the built-in and keeps its own `model` field, so define one with `model: haiku` to run exploration on a lower-cost model."
applies_to: [Claude Code]
effect: {cost: 1, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-6]
review_after: 2027-06-19
---

## Claim
The built-in Explore subagent uses the model of the main conversation, so code searches in an Opus session are paid at Opus prices. An own subagent with the name `Explore` and `model: haiku` replaces it.

## How to use
Check in setups with Opus or Fable as the main model whether such a subagent exists. Add `Explore` with `model: haiku` and compare the search results on a few typical questions. `CLAUDE_CODE_SUBAGENT_MODEL` alone does not change the built-in Explore. Related: model-per-task-pick, subagents-offload-context.

## Caveats
In a Fable session Explore runs on Opus with a subscription, a Console account or a gateway through `ANTHROPIC_BASE_URL`, and stays on Fable on Bedrock, Google Cloud, Foundry, Claude Platform on AWS and a Claude apps gateway. Earlier versions always used Haiku for Explore (https://claude.dev/blog/which-claude-model-should-you-build-with/). On platforms where the `haiku` alias still means Haiku 4.5 name the full model id. A weaker model can miss places in the code.
Effect assumes an Opus session with many code searches.
Own measurement (`kb/measurements/claude-code-explore-subagent-model/`): on Opus 5.6 the built-in Explore ran on the session model, and an own `Explore` with `haiku` cost much less at the same score. It was slower, though. Every search was sent to the subagent by instruction, and the own agent differed from the built-in one in its prompt too, not only in its model. All runs reached full points, so missed places could not show.
