---
id: cap-review-nits
title: Limit style remarks in automated reviews, because an agent fixes every one of them
category: technique
provider: general
trust: official
source: https://claude.dev/blog/rethinking-claude-code-best-practices/
retrieved: 2026-12-19
quote: "Style and naming are a Nit. Report five of those at most." ; "You can just ignore a nit, but Claude will go and fix it, so then there’s another commit, and another review, and so on. One of our PRs went through more than fifty rounds of review and fixes overnight."
applies_to: [Claude Code, any agent that fixes review findings]
effect: {cost: 0.5, quality: 0, speed: 0.5, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
When an agent works through the findings of an automated reviewer, every style remark causes a commit and another review. A cap on such remarks in the review instructions keeps this loop short.

## How to use
Check the review instructions (for example `REVIEW.md`) for a definition of what counts as a real failure and for a cap on small remarks. Let the reviewer skip what CI already checks. Set a maximum number of rounds. Related: reviewer-per-tool-call-adds-cost, stop-and-report-no-extra-reviews, agent-loop-deadline-max-calls.

## Caveats
The fifty rounds are a single case from one team, not an average. The number five is the author's choice. In Code Review for Claude Code, lines that make the review less strict only count when the default branch is protected, says the same article.
Effect assumes a loop in which an agent fixes the findings of an automatic reviewer.
