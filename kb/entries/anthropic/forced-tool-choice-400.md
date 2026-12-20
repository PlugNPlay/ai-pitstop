---
id: forced-tool-choice-400
title: Forcing a tool with tool_choice fails on Sonnet 5.5, Opus 5.5 and Fable 5.2
category: antipattern
provider: anthropic
trust: official
source: https://claude.dev/blog/which-claude-model-should-you-build-with/
retrieved: 2026-12-19
quote: "A tool_choice of any or tool returns a 400 error on Sonnet 5.5, Opus 5.5 and Fable 5.2. Send auto, mark the tool strict: true, and say in the prompt when to use it."
applies_to: [claude-sonnet-5-5, claude-opus-5-5, claude-fable-5-2]
effect: {cost: 0, quality: 0, speed: 0, reliability: 1}
effect_kind: estimate
observed_on: [claude-sonnet-5-5, claude-opus-5-5, claude-fable-5-2]
review_after: 2027-06-19
---

## Claim
On these models the API rejects requests that force a tool call. The replacement is `tool_choice: auto`, a tool with `strict: true` and a sentence in the prompt that says when to use it.

## How to use
Search API code for `tool_choice` with `any` or `tool`, above all in code that forces a tool to get structured output, and change it before switching to one of these models. Handle the case that the model answers without a tool call. Related: haiku-4-5-to-5-5-migration, restrict-tools-keep-list-stable.

## Caveats
The tool docs list the affected models: Fable 5.2 and 5.1, Mythos 5.2 and 5.1, Opus 5.5 and Sonnet 5.5; "Other models accept forced tool use", but not together with manual extended thinking (https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools). With `auto` a tool call is no longer certain. The same article advises building requests for the strictest model in use, so that a step can change models without a code change.
Effect assumes API code that forces tools and is about to move to one of these models.
