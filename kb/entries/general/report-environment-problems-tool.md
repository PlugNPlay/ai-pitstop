---
id: report-environment-problems-tool
title: Give an unattended agent a way to report problems with its task or environment
category: technique
provider: general
trust: official
source: https://claude.dev/blog/unhobbling-agent-harnesses/
retrieved: 2026-12-19
quote: "In unattended runs, give Claude a tool to report problems with its task or environment, such as a missing file, a credential that doesn’t work, or a tool that fails without an error. These reports can reveal harness problems you might otherwise miss."
applies_to: [any unattended agent]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
An agent that runs without a human needs a channel for "something around me is broken". Otherwise it works around a missing file or a dead credential, and nobody learns about it.

## How to use
For scheduled and headless agents add a small tool or a fixed file for such reports, say in the prompt what belongs there, keep the reports and read them regularly. Fix the cause in the harness, not in the prompt. Related: end-turn-not-proof-of-done, agent-loop-deadline-max-calls.

## Caveats
The source gives no figures. Reports that nobody reads bring nothing.
Effect assumes unattended runs whose environment sometimes breaks unnoticed.
