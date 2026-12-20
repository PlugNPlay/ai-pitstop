---
id: script-registry
title: Keep an indexed script list (SCRIPTS.md) with a pointer line in CLAUDE.md
category: technique
provider: general
trust: measured
source: kb/protocols/script-registry-ab.md
retrieved: 2026-12-01
quote: none (own measurement, no official source)
applies_to: [Claude Code, Claude models]
effect: {cost: -0.5, quality: 0, speed: 0, reliability: 0.5}
effect_kind: {cost: measured, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-06-01
---

## Claim
In the first measurement (one model, synthetic fixture with 16 scripts, see `kb/measurements/script-registry/`), an agent given a one-line-per-script index (`SCRIPTS.md`: path — what — when) plus one pointer line in `CLAUDE.md` reused the matching existing script in every run, while without the index it never did and solved the task without it. Both arms finished the task in every run. The index did not save tokens: the target-task runs with the index cost slightly more (the index is extra context and the task was small), and no fixture script was misused on a control task that no script solves.

## How to use
For projects with several helper scripts that agents should call instead of re-implementing: check whether an index exists (one line per script: path, what it does, when to use it) and whether `CLAUDE.md` or the agent brief points to it. Value is consistency and reuse of tested code, not token savings.

## Caveats
Own measurement, one model (Haiku), one synthetic fixture (16 scripts), one target task with an obvious matching script, n = 5 per arm; see the protocol for limits. The token cost grows with index length (driver: registry lines); token savings may appear on tasks where the reused script replaces a lot of work, not measured here. Reliability is an estimate (+0.5, hardens): the measurement shows reuse of the indexed script, but both arms solved every task, so no prevented failure was measured. Own numbers are not stated here; they live in the measurement files.
