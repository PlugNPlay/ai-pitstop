---
id: skill-description-trigger
title: A skill's name and description decide when it triggers; say what it does and when to use it
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
retrieved: 2026-12-19
quote: "The `description` field makes Skill discovery possible and should include both what the Skill does and when to use it." ; "Claude uses it to choose the right Skill from potentially 100+ available Skills." ; "The `name` and `description` in your Skill’s metadata are particularly critical. Claude uses these when determining whether to trigger the Skill in response to the current task."
applies_to: [Claude Agent Skills, Claude Code]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: {cost: estimate, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Skills are picked by their name and description, so the description must say what the skill does and when to use it.

Source evidence: Claude uses a Skill's `name` and `description` to decide whether to trigger it for the current task. The description should state both what the Skill does and when to use it.

## How to use
Check every skill description for both parts and for the words a user would actually say; flag vague ones ("Helps with documents"). Test triggering: run realistic prompts that should invoke the skill, and some that should not, in fresh sessions; if it triggers too often, make the description more specific or set `disable-model-invocation: true` (Claude Code). Related: skill-progressive-disclosure.

## Caveats
Claude Code docs (https://code.claude.com/docs/en/skills): "measure separately whether Claude invokes it on the prompts it should, and whether the output matches what you expect when it does"; the page also describes skill-creator description tuning with should-trigger and should-not-trigger prompts, and the troubleshooting fixes named above.
The pages read do not ask for a "when not to use" clause in the description; its benefit is not established by them.
The best-practices page asks for third person. Limits differ by surface: it states a maximum of 1,024 characters for `description`; the Claude Code page says the combined `description` and `when_to_use` text is truncated at 1,536 characters in the skill listing, so put the key use case first. With `disable-model-invocation: true` the description is not in context.
Effect assumes a setup with several skills whose descriptions are vague or lack the trigger situation.
Own measurement (`kb/measurements/skill-description-trigger/`): with five skills, Haiku 5.5 never loaded the needed skill when its description was only "Helps with customer documents.", lost points and still reported the work as complete. With a description that says what and when it loaded the skill. Opus 5.5 loaded it in both cases and showed no difference. Triggering too often and large numbers of skills were not measured.
