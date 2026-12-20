---
id: skill-progressive-disclosure
title: Keep a skill's main file short and move detail into files read on demand
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
retrieved: 2026-12-19
quote: "`SKILL.md` serves as an overview that points Claude to detailed materials as needed" ; "Keep the `SKILL.md` body under 500 lines for optimal performance." ; "Reference files, data, or documentation don’t consume context tokens until actually read."
applies_to: [Claude Agent Skills, Claude Code]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Keep the main skill file short and put rarely needed detail into referenced files that load only when needed.

Source evidence: `SKILL.md` should be an overview that points Claude to detailed material as needed, with a body under 500 lines. Bundled reference files consume no context tokens until Claude reads them.

## How to use
Check the length of each `SKILL.md`; split rarely needed or mutually exclusive detail into separate files, and say in `SKILL.md` what each file contains and when to read it. Link every reference file directly from `SKILL.md`. Related: claude-md-size, skill-description-trigger, skill-bundled-scripts.

## Caveats
500 lines is a documented guideline, not a hard limit. Same page: keep references one level deep from `SKILL.md` (Claude might only partially read nested references) and add a table of contents to reference files longer than 100 lines.
Loading stages are described at https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview: name and description at startup, `SKILL.md` body when triggered, bundled files as needed. In Claude Code a loaded skill body stays in context across turns (https://code.claude.com/docs/en/skills).
Effect assumes long skills with detail that most invocations do not need.
Own measurement (`kb/measurements/skill-progressive-disclosure/`): the same unneeded workflows as reference files or inside `SKILL.md`. On Opus 5.5 the long `SKILL.md` made the runs clearly more expensive; on Haiku 5.5 the runs overlapped, so that is only a hint. All runs reached full or nearly full points in both arms, so a gain in quality could not show. A task that needs one of the reference files was not measured.
