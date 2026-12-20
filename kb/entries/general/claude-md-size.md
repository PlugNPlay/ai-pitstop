---
id: claude-md-size
title: Keep always-loaded instruction files small and load workflows on demand
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "Aim to keep CLAUDE.md under 200 lines by including only essentials."
applies_to: [Claude Code]
effect: {cost: 1, quality: 0.5, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Instruction files that load at session start are carried on every request; keep them small and move workflows into on-demand units such as skills.

Source evidence: CLAUDE.md is loaded into context at session start, so its tokens are carried on every request. Skills load on demand only when invoked.

## How to use
Measure CLAUDE.md length and tokens; move workflow-specific instructions (PR review, migrations) into skills. Delete what the model can see in the code (folder tours, stack descriptions); keep what it cannot see, such as a hidden dependency or the exact test command, and give a short reason for each rule you keep.

## Caveats
The 200-line figure is a documented guideline, not a hard limit.
Source for that selection: "Your CLAUDE.md file should really only include the things that Claude cannot see from your code" (https://claude.dev/blog/rethinking-claude-code-best-practices/). Auto memory has its own limit: Claude Code "loads only the first 200 lines or 25 KB of MEMORY.md" (https://www.anthropic.com/research/components-of-agent-memory), so use that file as an index.
Effect assumes a CLAUDE.md several hundred lines over the guideline (a few thousand tokens per request).
Claude Code memory page (https://code.claude.com/docs/en/memory, checked 2026-12-13): "A path-scoped rule loads when Claude uses the Read, Write, or Edit tool on a matching file." and "Imports help you organize a long file but don't reduce its context cost, because imported files load together with the CLAUDE.md that imports them." So path-scoped rules shrink the always-loaded part, `@` imports do not.
Other tools cap instruction files: Codex stops adding AGENTS.md files at "the limit defined by `project_doc_max_bytes` (32 KiB by default)" (https://learn.chatgpt.com/docs/agent-configuration/agents-md); text past such a limit is not loaded at all.
Own measurement (`kb/measurements/claude-md-size/`): the same workflows, not needed for the task, as skills or as part of `CLAUDE.md`. On Opus 5.5 the long `CLAUDE.md` made the runs clearly more expensive; on Haiku 5.5 no cost difference showed, because the number of requests varied more than the extra text costs. All runs reached full or nearly full points in both arms, so a gain in quality could not show. It was a short task that needed none of the workflows.
