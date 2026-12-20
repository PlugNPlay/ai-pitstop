---
id: protect-checks-from-agent
title: Keep tests and check scripts that judge an agent out of its reach
category: technique
provider: general
trust: official
source: https://claude.dev/blog/rethinking-claude-code-best-practices/
retrieved: 2026-12-19
quote: "Then add an Edit rule like Edit(/tests/acceptance/**) to your deny list, so Claude can’t just edit the tests to make them pass." ; "A skipped job also counts as passed, so you don’t want it behind a condition."
applies_to: [Claude Code, any coding agent]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
An agent must not be able to change the tests, scripts or review rules that judge its work, otherwise a pass proves nothing.

## How to use
Write and review the acceptance tests before the code changes, commit them and deny edits to them. In CI require the job by name, pin it to the CI app and do not put it behind a condition. Read review rules from the default branch, not from the change under review. Put the test folder and the gate files under code-owner review. Related: pass-fail-check-for-agent, deterministic-controls-vs-instructions.

## Caveats
Anthropic's Claude Code team states the same principle: "If a change can modify the check that judges it, the check is broken." (https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/). An edit rule stops the edit tools, not every shell command that writes files, see permission-rules-need-sandbox; a required code-owner review of the test and gate files is the stronger guard, because CI alone runs the tests as the agent left them. The CI details are for GitHub.
Effect assumes an agent that now has write access to its own tests or gates.
