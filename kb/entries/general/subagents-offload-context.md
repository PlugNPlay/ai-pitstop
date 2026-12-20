---
id: subagents-offload-context
title: Delegate high-volume side tasks to a subagent that returns only a summary
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/sub-agents
retrieved: 2026-12-19
quote: "Use one when a side task would flood your main conversation with search results, logs, or file contents you won't reference again: the subagent does that work in its own context and returns only the summary."
applies_to: [Claude Code]
effect: {cost: 1, quality: 0.5, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Subagents keep high-volume output (logs, search results, file dumps) out of the main context and return only a summary, optionally on a cheaper model. Keeping the bulk out of the main context can save cost even when the subagent runs on the same model.

Source evidence: Delegating noisy tasks (test runs, log reading, doc fetches) to a subagent keeps the main context small. Subagents can run on a cheaper model such as Haiku.

## How to use
Look for sessions where large tool outputs enter the main context; consider a subagent for them, on a smaller model if its quality is enough. In the order, name every field that later steps need; write a delegation rule so that it addresses the main session only, because most subagents read `CLAUDE.md` too (the built-in Explore and Plan agents and subagents with `omitClaudeMd` start without it). For work larger than one context window, a strong lead with cheaper parallel workers can pay off (see Caveats).

## Caveats
Subagent requests still draw on usage, and a fresh subagent starts with its own cold cache; a fork reuses the parent's cache because its system prompt and tools are identical. By default subagents may spawn further subagents (up to three layers), which multiplies token use.
A mandate to delegate can raise cost, see mandatory-subagent-delegation-adds-cost.
Lead and workers: "an Opus 5.5 lead over Sonnet 5.5 workers, up to 25 at a time, cost about a third less than Opus 5.5 alone at its default effort. It scored about the same." (internal defect search over about 22 million tokens, https://claude.dev/blog/which-claude-model-should-you-build-with/). When one agent is enough: single-agent-before-multi-agent.
Parallel limit: the changelog for 2.1.349 raised the default from 20 to 64 subagents at once, or 32 with 4 GB of memory or less (https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md); the docs page still says "at least 20". `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` sets another value, worth doing on a plan with tight limits.
Effect assumes large tool outputs (logs, test runs, file dumps) currently enter the main context and many steps follow the reading; a summary can drop detail the main task needed.
Own measurement (`kb/measurements/subagents-offload-context/`): on Opus 5.5 a job with a lot of reading followed by many small steps was clearly cheaper when a subagent on the same model did the reading; on Haiku 5.5 the runs overlapped, so no effect is shown there. Two causes seen in the Haiku runs: the first summary lacked fields needed later and the files were read again, and the subagent applied the delegation rule to itself and read nothing. All runs reached full or nearly full points in both arms, so a gain in quality could not show. A subagent on a smaller model was not measured.
