---
id: aggressive-emphasis-overtriggers
title: Use plain conditional wording instead of CRITICAL/MUST emphasis in prompts
category: antipattern
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
retrieved: 2026-12-19
quote: "The fix is to soften any aggressive language."
applies_to: [Claude Opus 4.5, Claude Opus 4.6, current Claude models]
effect: {cost: 0.5, quality: 0.5, speed: 0.5, reliability: 0}
effect_kind: estimate
observed_on: [claude-opus-4-5, claude-opus-4-6]
review_after: 2027-06-19
---

## Claim
Plain conditional wording ("use this tool when ...") is preferable to shouting-style emphasis, which can make a responsive model overuse tools or skills.

Source evidence: The source says Claude Opus 4.5 and Opus 4.6 are more responsive to the system prompt, so shouting-style instructions written to fix undertriggering on older models can now cause over-use of tools or skills. The source suggests plain wording such as use this tool when instead of CRITICAL / MUST.

## How to use
Scan prompts and skill descriptions for CRITICAL, MUST, ALWAYS and if-in-doubt-use rules; soften and re-test.

## Caveats
Scope: the quoted page names Opus 4.5 and 4.6. For current Claude models the Claude Code best-practices page (https://code.claude.com/docs/en/best-practices, table "What you can stop doing", read 2026-12-19) says that they follow a plainly worded line and that piling on emphasis mostly makes them over-apply the rule. The prompting pages for Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.2 have no such statement; see also blanket-tool-use-instructions-overtrigger and absolute-never-rules-and-accumulated-caution. Older models may have needed the emphasis.
Anthropic blog, 2026-12-08 (https://claude.dev/blog/unhobbling-agent-harnesses/): boosters like IMPORTANT, MUST or CRITICAL are now "a secondary, uncalibrated effort signal", and effort is the control to use. Its example: "“be extra careful on every ticket” added a check of the customer’s refund history on refund tickets, raising cost about 11%" (toy support benchmark).
The prompting best-practices page (the source above) also advises reducing anti-laziness prompting. Opus 4.5 retires on the Claude API on 2027-01-22 (https://platform.claude.com/docs/en/about-claude/model-deprecations).
Effect assumes prompts with CAPS/MUST rules that visibly cause extra tool or skill calls.
Own measurement (`kb/measurements/aggressive-emphasis-overtriggers/`): on Haiku 5.5 one search rule with CRITICAL, MUST and capitals led to no more needless searches than the same rule in plain words, and cost did not differ beyond the noise. So the over-use that the docs describe did not show in this small case. Opus 4.5 and 4.6 were not measured, and neither were many shouted rules or shouting in skill descriptions.
