---
id: ask-for-reasoning-in-response-refused
title: Prompts asking Claude 5.x models to write their reasoning in the reply can be declined (reasoning_extraction)
category: antipattern
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5
retrieved: 2026-12-19
quote: "Prompts, skills, and tool descriptions that ask Claude Haiku 5.5 to write its thinking or reasoning in the response might be declined with the `reasoning_extraction` category. Change the prompt rather than retry the request: remove those instructions"
applies_to: [Claude Haiku 5.5, Claude Sonnet 5.5, Claude Opus 5.5, Claude Fable 5.2]
effect: {cost: 0.5, quality: 0, speed: 0.5, reliability: 1}
effect_kind: estimate
observed_on: [claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5, claude-fable-5-2]
review_after: 2027-06-19
---

## Claim
Instructions such as "write your reasoning in <thinking> tags in the answer" can trigger a safeguard refusal on the 5.x models. The fix is to remove them and read summarized thinking blocks instead.

## How to use
Grep prompts, skills and tool descriptions for "show your reasoning/thinking in the response" patterns and manual chain-of-thought scaffolds; for these models propose removal and use `display: "summarized"`. Short explanations of the answer or action summaries stay allowed.

## Caveats
Same guidance on the Sonnet 5.5, Opus 5.5 and Fable 5.2 prompting pages (same section names, "Safeguard refusals"). Applies to API use with classifiers; Claude Code behaviour not checked.
Effect assumes API prompts on 5.x models that ask for written reasoning, so visible reasoning is a noticeable share of output and refusals are possible.
