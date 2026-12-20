---
id: stop-and-report-no-extra-reviews
title: A "stop and report" prompt block cut Sonnet 5.5 coding session cost by about a third at max effort
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5
retrieved: 2026-12-19
quote: "When the work the user asked for is done and its checks pass, stop and report. Don't start extra rounds of review or hardening on your own, and don't launch reviewer subagents unless the user asked for a review." ; "In testing on coding tasks at `max` effort, this stopped the model from launching reviewer subagents and cut session cost by about a third, with no change in quality."
applies_to: [Claude Sonnet 5.5]
effect: {cost: 2, quality: 0, speed: 1, reliability: 0}
effect_kind: estimate
observed_on: [claude-sonnet-5-5]
review_after: 2027-06-19
---

## Claim
On Sonnet 5.5 at max effort, a prompt block telling the model to stop and report once the requested work passes its checks, without extra review rounds or reviewer subagents, stopped the model from launching reviewer subagents; review rounds of the main agent became less frequent. Anthropic reports about a third lower session cost with no change in quality.

## How to use
For Sonnet 5.5 at xhigh or max effort, check whether sessions launch reviewer subagents or extra hardening rounds nobody asked for; add the block from the quote (the guide adds: "If you think a deeper review is worth doing, say so at the end."). Related: verification-ritual-adds-cost, reviewer-per-tool-call-adds-cost.

## Caveats
The cost figure is shown only for max effort on coding tasks. The guide ties the behavior to `xhigh` and `max` and calls it rare at `high` or below; the block makes review rounds that the model starts itself less frequent, not impossible.
Effect assumes Sonnet 5.5 at max effort on coding tasks; cost 2 is the provider's figure, not an own measurement.
Own measurement (`kb/measurements/stop-and-report-no-extra-reviews/`): no statement possible about Sonnet 5.5, which was not measured. On Haiku 5.5 at max effort no run started a reviewer subagent, with or without the block, so there was nothing to save. Check first whether your sessions start such reviews at all.
