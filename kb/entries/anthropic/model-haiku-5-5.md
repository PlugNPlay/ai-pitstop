---
id: model-haiku-5-5
title: Claude Haiku 5.5 is priced by prompt length
category: model
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "Claude Haiku 5.5 is priced by prompt length: a request whose prompt is over 100,000 tokens pays higher prices." ; "$0.10 / MTok for prompts up to 100,000 tokens $0.50 / MTok" ; "$0.50 / MTok for prompts over 100,000 tokens $2.50 / MTok"
applies_to: [claude-haiku-5-5]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-03-19
---

## Claim
Haiku 5.5 has a lower price band for prompts up to 100,000 tokens ($0.10 input, $0.50 output per MTok) and a higher band above ($0.50 input, $2.50 output per MTok); cache reads and writes count toward the prompt length. It is positioned for high-volume, latency-sensitive tasks such as classification, extraction and routing.

## How to use
For high-volume routing and classification keep prompts below the threshold; flag long-context calls that fall in the higher band.

## Caveats
Other 4.6+ models include the full context window at standard pricing; Haiku 5.5 is the exception per the pricing page.
The `haiku` alias of Claude Code resolves to Haiku 5.5 only on the Anthropic API (v2.1.293 or later): "On Amazon Bedrock, Google Cloud, Microsoft Foundry and Claude Platform on AWS, it still resolves to Haiku 4.5." (https://claude.dev/blog/which-claude-model-should-you-build-with/). Name the full model id there. Migration from Haiku 4.5: haiku-4-5-to-5-5-migration.
Effect assumes some Haiku calls sit just above 100,000 prompt tokens and can be trimmed below it; the higher band costs 5x the lower one.
Own measurement (`kb/measurements/model-haiku-5-5/`): trimming a prompt from just above the threshold to below it lowered the cost per call far more than the removed tokens alone explain, as the price list says. How much that is of the total cost depends on how many calls sit just above the threshold.
