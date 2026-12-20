---
id: google-gemini-4-request-order-cache
title: On Gemini 4, keep thinking_level, tools and system instruction constant and put changing values last
category: technique
provider: google
trust: official
source: https://aistudio.google.com/docs/caching
retrieved: 2026-12-19
quote: "The first token that differs between two requests breaks the cache for everything after it." ; "Because `tools` serialize before `system_instruction`, adding, removing, or reordering non-deferred tools invalidates both `system_instruction` and the entire conversation history."
applies_to: [Gemini 4]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Gemini 4 puts a request in a fixed order: model configuration (with `thinking_level` first) and built-in server tools, then tools, then the system instruction, then history and input. A change at one step loses the cache for that step and everything below it.

## How to use
Look for timestamps, ids or per-user data in the system instruction, tool lists that are rebuilt or reordered per request, and `thinking_level` switched inside a session. Move changing values into the last user message. For tool changes mid-conversation see google-mid-conversation-system-input.

## Caveats
The page also names unsorted JSON keys or file lists, missing fields on `previous_interaction_id` follow-ups and stripped thought or signature fields as cache breakers. Prompts below 4,096 tokens are not cached at all (see google-implicit-caching-default). "On Gemini 4, every request recomputes a trailing 2,050-token window at the standard input rate", so a follow-up turn that adds fewer tokens than that also pays again for the end of the previous turn.
Effect assumes multi-turn or repeated requests well above the token minimum whose prefix currently changes.
The provider-neutral rule (stable content first) is in cache-prefix-order.
