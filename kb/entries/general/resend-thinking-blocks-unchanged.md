---
id: resend-thinking-blocks-unchanged
title: When managing history yourself, send reasoning blocks back exactly as received
category: technique
provider: general
trust: official
source: https://aistudio.google.com/docs/thinking
retrieved: 2026-12-19
quote: "always resend all `thought` blocks exactly as they were received from the model"
applies_to: [Gemini API, OpenAI API, Claude API, any harness managing its own history]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Harnesses that store and resend the conversation must return the model's reasoning or thought blocks unchanged, including around tool calls. Source evidence: Google's thinking guide; OpenAI says the same for reasoning items with tool calls.

## How to use
In custom harnesses, check that history trimming or serialization does not drop or edit reasoning blocks. For Claude keep the history append-only: no edits to the system prompt, the tools or earlier messages. Related: context-clearing-breaks-cache.

## Caveats
OpenAI: "any reasoning items returned in model responses with tool calls must also be passed back with tool call outputs" (https://developers.openai.com/api/docs/guides/function-calling). Claude: "The API rejects a request with a 400 error when anything before a Fable 5.2 thinking block has changed, including the system prompt, the tools or an earlier message, unless you opt in to dropping the affected thinking." A change of model can lose reasoning without an error: "A move down a tier loses the earlier reasoning, because a model never reads the blocks of a model above it." (https://claude.dev/blog/which-claude-model-should-you-build-with/)
Effect assumes a custom harness that rewrites history.
