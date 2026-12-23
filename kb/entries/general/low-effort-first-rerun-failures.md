---
id: low-effort-first-rerun-failures
title: Run checkable tasks at low effort first and repeat only the failures at high effort
category: technique
provider: general
trust: official
source: https://claude.dev/blog/which-claude-model-should-you-build-with/
retrieved: 2026-12-19
quote: "If you can check outcomes automatically, run everything at a low level and re-run only the failures at a high one. On the same SWE-bench Pro subset, Opus 5.5 at low with failures re-run at high passed about 97% of tasks for about $0.17 each, against 95.3% for $0.29 with every task at high."
applies_to: [Claude Opus 5.5, any model with an effort setting]
effect: {cost: 1.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Where a script can tell success from failure, running all tasks at low effort and repeating only the failed ones at high effort can be cheaper than high effort for all, without losing results. Source evidence: in Anthropic's test with Opus 5.5 about 97% of tasks passed for about $0.17 each, against 95.3% for $0.29 with every task at high.

## How to use
Look for batches with an automatic check (tests, schema validation, comparison with known results) that run at one fixed effort. Add the two-stage run and log how many tasks need the second stage. Related: pass-fail-check-for-agent, effort-sweep-own-evals, model-per-task-pick.

## Caveats
One benchmark subset and one model. Part of the higher pass rate comes from the second attempt itself, not from the effort level. Without a reliable check wrong results at low effort go unnoticed. If many tasks fail the first stage, the saving disappears.
Effect assumes a batch with an automatic check that now runs fully at high effort.
Own measurement (`kb/measurements/low-effort-first-rerun-failures/`): on Haiku 5.5 without a shell no saving was shown, because many first attempts at low failed. The final results were not worse, but there the two-stage run had a second attempt where the other arm had only one. Nearly all wrong sessions reported that they were done: only the check script found the errors. In informal pre-tests, for which there is no measurement file, Opus 5.6 made no error at low, with or without a shell, so there was nothing to repeat.
