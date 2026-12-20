---
id: pass-fail-check-for-agent
title: Give the agent a check that returns pass or fail so it can verify and iterate itself
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/best-practices
retrieved: 2026-12-19
quote: "If you give it something that comes back pass or fail, Claude can close that loop itself."
applies_to: [Claude Code, any coding agent]
effect: {cost: 0, quality: 0.5, speed: 0.5, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
An agent that can run a check with a clear pass/fail result (tests, a linter, a script comparing output) can verify and fix its own work without a human in the loop. Source evidence: the Claude Code best-practices page.

## How to use
For recurring task types, check whether the agent has a runnable test or check command named in its instructions. Stop after about three failed rounds on the same check and bring in a human. Where pass or fail cannot be computed, a separate grader with a rubric is the next best check. This is different from blanket "double-check" instructions, see verification-ritual-adds-cost.

## Caveats
A weak check (tests that do not cover the change) gives false confidence.
Anthropic's Claude Code team (https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/): "having a separate grader check Claude’s work against a rubric improved task success by up to 10 points over a standard prompting loop" (internal tests on structured file generation); "If your tests are flaky you’ll train the agent to run them again rather than fixing the failing code."; "If a check is still failing after three rounds, Claude stops and brings in a human." The agent must not be able to change the check: protect-checks-from-agent.
Effect assumes tasks where a check exists or can be written cheaply and was not offered to the agent.
Own measurement (`kb/measurements/pass-fail-check-for-agent/`): all runs on Opus 5.5 and Haiku 5.5 reached full points with and without the check, so a gain in quality could not show. Without the check Opus 5.5 cost more in all runs (a side result, not the main metric); on Haiku 5.5 the cost overlapped.
