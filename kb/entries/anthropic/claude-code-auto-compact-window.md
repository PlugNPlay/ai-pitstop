---
id: claude-code-auto-compact-window
title: Claude Code compacts current 1M-context models near 400K tokens by default; a smaller window is a setting
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/model-config
retrieved: 2026-12-19
quote: "`auto` is 400K, so your session compacts near 400K tokens" ; "Your later requests are smaller when compaction runs sooner, so long sessions use fewer tokens."
applies_to: [Claude Code]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-sonnet-5-5]
review_after: 2027-06-19
---

## Claim
The auto-compact window decides how full the context gets before Claude Code summarizes the conversation. The docs say earlier compaction makes later requests smaller, so long sessions use fewer tokens.

## How to use
Check `/autocompact` (no value shows the window) and `autoCompactWindow` / `CLAUDE_CODE_AUTO_COMPACT_WINDOW`. For setups with very long sessions test a smaller window; flag a window that was raised to 1M without a reason. `/clear` between unrelated tasks stays cheaper, see claude-code-long-context.

## Caveats
Per the same page, `auto` is the recommended setting. Its 400K default covers current models with a native 1M window (Fable models, Sonnet 5 and later, Haiku 5.5, Opus 4.7 and later) and needs Claude Code v2.1.334 or later; resumed conversations already past 400K, Desktop and cloud scheduled tasks and sessions in a self-hosted environment use 1M instead, and the window is raised when system prompt, tools and instruction files together exceed about 180K tokens. If tools and instruction files alone are large, a smaller window can refill right after each compaction. Compacting itself is a large request (see claude-code-long-context) and drops detail.
Effect assumes sessions that regularly grow to several hundred thousand tokens; near 0 for short sessions.
Per the same page (checked 2026-12-19): "On auto at 400K, compaction runs at about 367K tokens."
Own measurement (`kb/measurements/claude-code-auto-compact-window/`): in a synthetic long session on Sonnet 5.5 a smaller window was clearly cheaper than the default. Applied by calculation to real transcripts of a setup that already starts new sessions early, the saving was close to zero. What the summary loses was not measured.
