---
id: mandatory-subagent-delegation-adds-cost
title: Offering delegation to a subagent can cost less than mandating it
category: antipattern
provider: general
trust: experience
source: https://claude.dev/blog/unhobbling-agent-harnesses
retrieved: 2026-12-19
quote: "requiring Claude to send fact-finding to a specialist, rather than just making one available, raised cost per ticket by ~55%." ; "The specialist ran its own lookups, and Claude often looked up the same order anyway"
applies_to: [Claude]
effect: {cost: 1.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Mandating delegation to a specialist subagent can cost more than offering it as an option.

Source evidence: On the post's support-desk benchmark a mandate to send fact-finding to a specialist raised cost per ticket by about 55% over the same harness with the specialist merely available. Claude often repeated lookups the specialist had already done.

## How to use
Look for "always delegate", "never do X yourself" rules and fixed agent roles. Reword to when delegation is worthwhile. Offloading noisy output stays useful, see subagents-offload-context.

## Caveats
Anthropic engineering blog post (2026-12-08), not a docs page, hence `trust: experience`. The figure comes from a toy support-desk benchmark built by the authors; size and direction on other workloads are not established by the page, which itself advises evals before and after a change. The post does not name the model for this figure.
Effect assumes a delegation mandate that applies to most tasks.
Own measurement (`kb/measurements/mandatory-subagent-delegation-adds-cost/`): on Opus 5.5 the rule "always send lookups to the subagent" made a small support task clearly more expensive than the same subagent offered as an option. All runs reached full points, so a gain in quality could not show. It covers small lookups; delegating a lot of reading can pay, see subagents-offload-context.
