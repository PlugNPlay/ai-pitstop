---
id: haiku-4-5-to-5-5-migration
title: Requests for Haiku 4.5 need changes before they run on Haiku 5.5
category: technique
provider: anthropic
trust: official
source: https://claude.dev/blog/which-claude-model-should-you-build-with/
retrieved: 2026-12-19
quote: "Replace budget_tokens with an effort level, and drop non-default temperature, top_p and top_k values, which return a 400 error. End messages with a user turn, because a final assistant turn for the model to continue also returns a 400 error."
applies_to: [claude-haiku-5-5, claude-haiku-4-5]
effect: {cost: 0, quality: 0, speed: 0, reliability: 1}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Requests written for Haiku 4.5 can fail on Haiku 5.5: the thinking budget is replaced by an effort level, and changed sampling values and a prefilled assistant turn return a 400 error.

## How to use
Search the code for `budget_tokens`, `temperature`, `top_p`, `top_k` and a last message with the role `assistant`. Replace a prefilled answer with an instruction or structured output. Then compare quality and cost on your own tasks. Related: model-haiku-5-5, effort-sweep-own-evals, forced-tool-choice-400.

## Caveats
More changes named in the article: Haiku 5.5 thinks by default, so read content blocks by type, and computer use needs the `computer_toolset_20260801` toolset on the Claude API and Google Cloud (on Amazon Bedrock `computer_20251124`, see https://platform.claude.com/docs/en/release-notes/overview). Haiku 5.5 has a higher price above 100,000 prompt tokens, see model-haiku-5-5. The article names no shutdown date for Haiku 4.5.
Effect assumes API code that still targets Haiku 4.5 and is about to move.
