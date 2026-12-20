---
id: think-less-prompt-lines-ineffective
title: "Think less" prompt lines may not reduce thinking; lower the effort setting instead
category: antipattern
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
retrieved: 2026-12-19
quote: "Claude Fable 5.1 usually followed a line such as “answer directly without deliberating.” On Claude Fable 5.2, this addition doesn’t stop the model from thinking at `medium` and above. Remove such lines and lower the effort level"
applies_to: [Claude Fable 5.2, Claude Haiku 5.5, Claude Sonnet 5.5]
effect: {cost: 1, quality: 0, speed: 1, reliability: 0}
effect_kind: estimate
observed_on: [claude-fable-5-2, claude-haiku-5-5, claude-sonnet-5-5]
review_after: 2027-06-19
---

## Claim
On several current reasoning models a prompt line asking the model to think less or answer directly does not reliably reduce thinking; the effort setting is the control. Model guides differ (see Caveats), so test per model.

Source evidence: For Fable 5.2 the guide says a "think less / answer directly" line no longer stops thinking at medium effort and above. The Sonnet 5.5 and Haiku 5.5 guides say the same in their own words; effort is the control. The Opus 5.5 guide differs, see Caveats.

## How to use
Flag system prompts, skills and CLAUDE.md lines of the type "answer directly without deliberating" on Fable 5.2, Sonnet 5.5 and Haiku 5.5: they do not reliably stop the model from thinking, so propose lowering effort instead and A/B test. Lines that ask for more thinking are a separate case: consider removing "think carefully before answering" from Opus 5.5 chat prompts, but keep or test such a line on Sonnet 5.5 for JSON tasks without tools, where the guide recommends it.

## Caveats
Other pages: Sonnet 5.5 "Asking the model in the system prompt to think less doesn’t reliably reduce its thinking." (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5); Haiku 5.5 "In Anthropic’s testing, telling the model in the prompt to answer directly didn’t stop it from thinking." (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5); Opus 5.5 chat prompts, about lines that ask for careful thinking: "consider removing them for Claude Opus 5.5" (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5). Opus 5.5 page also notes a short line can reduce thinking when time to first token matters: measure quality. Sonnet 5.5 recommends "Think the problem through before you answer." for JSON-without-tools tasks, so this is not a ban on all thinking hints.
Effect assumes effort can be lowered with quality held in the A/B test.
Opus 5.5 differs (checked 2026-12-13): its guide says, after lowering effort, "a system prompt line such as “Answer directly without deliberating.” can reduce thinking further; measure quality when you add it, because less thinking can lower it." Its separate advice is to remove "think carefully before answering" lines in chat system prompts. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
Own measurement (`kb/measurements/think-less-prompt-lines-ineffective/`): on Fable 5.2 at medium effort the line "Answer directly without deliberating." shortened the output only slightly, with equal results. Effort low instead of medium showed no effect beyond the noise either: the task was small and left little room to think. So the measurement supports neither a large effect of the line nor the advantage of the effort setting; the values stay estimates.
