---
id: google-mid-conversation-system-input
title: On Gemini 4 and Helium, add rules or swap function tools mid-conversation with system_input instead of editing the start of the prompt
category: technique
provider: google
trust: official
source: https://aistudio.google.com/docs/mid-conversation-instructions
retrieved: 2026-12-19
quote: "Tool definitions sit at the start of the prompt, so if you change the `tools` list between turns, you invalidate the prompt cache."
applies_to: [gemini-4-carbon, gemini-4-neon, gemini-helium, gemini-4-hydrogen]
effect: {cost: 0.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Changing the initial system instructions or the `tools` list between turns makes Gemini reprocess the conversation. A `system_input` step with new rules, `added_tools` or `removed_tools` keeps earlier turns cached.

## How to use
In multi-turn Gemini apps look for code that rewrites the system prompt or the tool list per turn. Keep both constant and send changes as `system_input` steps, placed directly before a `user_input` step, at most one per turn and not together with a `function_result`. In stateless mode they must stay in the history.

## Caveats
Preview: Interactions API, `v1beta`; the page says the API surface may change before general availability. Model list from the section "Supported models" of the same guide; other models return a 400 error. `added_tools` and `removed_tools` work for custom function tools only, not for built-in tools or MCP servers.
Effect assumes long conversations whose rules or tools really change between turns.
