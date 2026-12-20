---
id: claude-code-stop-hook-additional-context
title: A Stop hook can hand Claude one more instruction through additionalContext instead of blocking
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/hooks
retrieved: 2026-12-19
quote: "To give Claude one more instruction before it stops, such as running the tests, return the instruction in the `additionalContext` field. Claude keeps working and receives your text."
applies_to: [Claude Code]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A Stop hook that returns `hookSpecificOutput.additionalContext` gives Claude another instruction; Claude keeps working. The docs call it non-error feedback, as opposed to `decision: "block"`.

## How to use
Use it for end-of-turn reminders (run tests, update a log) instead of repeating them in CLAUDE.md. Each such reminder starts more work, so make the hook fire only when its condition is met.

## Caveats
After stop hooks have continued the turn eight times in a row, Claude Code overrides the next block and ends the turn; a tool call resets that count, `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` raises the cap. The hook should check `stop_hook_active` to avoid a loop.
Does not apply when Claude returns structured output matching a JSON schema: the turn ends and the Stop hook cannot keep Claude working.
Effect assumes end-of-turn steps that are sometimes forgotten.
Own measurement (`kb/measurements/claude-code-stop-hook-additional-context/`): no statement possible. On Haiku 5.5 the agent never forgot the closing step, so the hook never had to remind it. If your closing step is already done reliably, the hook brings nothing.
