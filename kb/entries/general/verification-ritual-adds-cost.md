---
id: verification-ritual-adds-cost
title: Blanket double-check instructions can add cost without better results
category: antipattern
provider: general
trust: experience
source: https://claude.dev/blog/unhobbling-agent-harnesses
retrieved: 2026-12-19
quote: "We now recommend in our documentation to remove these types of verification ritual instructions" ; "we saw cost increase ~23% due to unnecessary lookups without any gain in performance"
applies_to: [Claude Opus 5.5]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Blanket instructions to re-check every finished step can add cost without better results on models that already verify their work; test without them.

Source evidence: In a toy support-desk benchmark, telling Claude Opus 5.5 to look an order up again after any refund or escalation raised cost by about 23% with no gain in performance. The post recommends removing such verification rituals.

## How to use
Scan prompts, CLAUDE.md and skills for "double-check", "verify again", "re-read before answering" lines and test without them. Keep checks of finished work against clear completion criteria. See also reviewer-per-tool-call-adds-cost.

## Caveats
Anthropic engineering blog post (2026-12-08), not a docs page, hence `trust: experience`. The figure comes from a toy support-desk benchmark built by the authors; size and direction on other workloads are not established by the page, which itself advises evals before and after a change. The post says models from the Opus 5 release on began to check their own work; older models may still need the instruction. Newer small models can need one too: the guides say that Haiku 5.5 (low and medium effort) and Sonnet 5.5 (low effort) sometimes report a code change as done without running a check (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5, https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5), so test before you remove such lines there.
Effect assumes a ritual that triggers extra tool calls on many steps.
Own measurement (`kb/measurements/verification-ritual-adds-cost/`): on Opus 5.5 one line asking to look every refund or escalation up again made a small support task clearly more expensive. All runs reached full points without it, so a gain in quality could not show.
