---
id: reasoning-token-reserve
title: Leave enough output-token headroom for reasoning
category: antipattern
provider: general
trust: official
source: https://developers.openai.com/api/docs/guides/reasoning
retrieved: 2026-12-19
quote: "OpenAI recommends reserving at least 25,000 tokens for reasoning and outputs"
applies_to: [OpenAI reasoning models, Claude Haiku 5.5]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 1}
effect_kind: {cost: estimate, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Reasoning tokens count against the output limit, so too little headroom can produce a billed response with no visible answer; OpenAI suggests at least 25,000 tokens when starting out.

Source evidence: Reasoning tokens occupy context and are billed as output. A too-small max_output_tokens can bill input and reasoning tokens with no visible response.

## How to use
Check max_output_tokens on reasoning calls and look for empty or truncated replies in logs.

## Caveats
The sentence was re-checked against the raw page on 2026-12-13; 25,000 is OpenAI's figure for starting experiments, not a universal value.
Gemini Helium: input, thinking and output share one window of 1,048,576 tokens, with 65,536 output tokens per request as default and cap; Google advises "Remove hardcoded low `max_output_tokens` caps or raise them to 65,536." (https://aistudio.google.com/docs/whats-new-gemini-helium).
Effect assumes reasoning calls with a low max_output_tokens that sometimes return empty or truncated replies.
Own measurement (`kb/measurements/reasoning-token-reserve/`): in Claude Code a low output limit (`CLAUDE_CODE_MAX_OUTPUT_TOKENS`) made every Haiku 5.5 run of a writing task end with the limit error: the tokens were billed and no result was left. With a limit of the size the source suggests all runs finished with full or nearly full points. Claude Code lets the model go on after a cut-off answer, but that did not save the runs. The page names no Claude model; Opus 5.5 was not measured. An earlier single run under the same low limit did finish, so the outcome depends on how long the model thinks in one go.
