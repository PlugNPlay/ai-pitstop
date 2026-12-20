---
id: undersized-token-budget-stops-early
title: A visible token budget that is too small makes the model stop before the work is done
category: antipattern
provider: general
trust: experience
source: https://claude.dev/blog/unhobbling-agent-harnesses
retrieved: 2026-12-19
quote: "we gave Claude a 6,000-token budget for a shift of 12 tickets and showed it a countdown." ; "It resolved only 41% of the last five tickets in each shift, compared with 100% for a 40,000-token budget"
applies_to: [Claude]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Showing the model a token budget that is too small can make it stop before the task is done.

Source evidence: With a displayed 6,000-token budget that nothing enforced, Claude stopped early and resolved only 41% of the last five of 12 tickets in a shift; with 40,000 tokens it resolved 100%.

## How to use
Check token or turn budgets shown to the model: size them per model and task, and re-check after a model change (a budget sized for one model may be too small for another). Keep hard limits as a backstop.

## Caveats
Anthropic engineering blog post (2026-12-08), not a docs page, hence `trust: experience`. The figure comes from a toy support-desk benchmark built by the authors; size and direction on other workloads are not established by the page, which itself advises evals before and after a change. The post does not name the model for this figure; it says thinking is always on with Opus 5.5, which raises token use.
Effect assumes the setup shows Claude a budget or countdown that is tight for the task.
Own measurement (`kb/measurements/undersized-token-budget-stops-early/`): a budget far below the need was only stated in `CLAUDE.md`, without a countdown. Opus 5.5 finished everything in all runs; Haiku 5.5 left something out more often than with a large budget, but the runs overlap, so this is a hint, not proof. Quality and reliability lowered from 1 to 0.5 on 2026-12-19 for this reason; a displayed countdown as in the source was not measured.
