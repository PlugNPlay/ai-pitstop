---
id: skill-for-recurring-procedures
title: Turn procedures you keep pasting into an on-demand skill
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/skills
retrieved: 2026-12-19
quote: "Create a skill when you keep pasting the same instructions, checklist, or multi-step procedure into chat, or when a section of CLAUDE.md has grown into a procedure rather than a fact." ; "Unlike CLAUDE.md content, a skill's body loads only when it's used, so long reference material costs almost nothing until you need it."
applies_to: [Claude Code]
effect: {cost: 0.5, quality: 0.5, speed: 0.5, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Procedures you keep pasting into chat, or that bloat the instruction file, belong in an on-demand skill.

Source evidence: Claude Code docs advise creating a skill when the same instructions, checklist or multi-step procedure keep being pasted into chat, or when a CLAUDE.md section has grown into a procedure. Unlike CLAUDE.md content, a skill's body loads only when it is used.

## How to use
Look for repeated prompts or task briefs in history and for procedural sections in CLAUDE.md; propose a skill for those that recur. Then check its description and triggering (skill-description-trigger) and length (skill-progressive-disclosure). Related: claude-md-size.

## Caveats
The same page says every skill in the skill listing adds to context on every turn, whether or not it is used; `/skill-doctor` (Claude Code v2.1.252 or later, needs feature-flag fetching) reports cost and use per skill.
"Task briefs" are not named by the page; treating a recurring brief as a repeated procedure is an interpretation.
Effect assumes a setup that repeats at least one longer procedure by pasting it or carries it in CLAUDE.md.
Own measurement (`kb/measurements/skill-for-recurring-procedures/`): a long procedure needed once, late in the job, as a skill or as part of `CLAUDE.md`: requests were larger with the long `CLAUDE.md`, but cost did not differ beyond the noise on Opus 5.5 and Haiku 5.5. With the skill, single Haiku runs processed the wrong batch or never loaded the skill, so test the triggering. Pasting the procedure into the chat was not measured. For text the task does not need at all see claude-md-size.
