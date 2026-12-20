---
id: detailed-tool-descriptions
title: Give each tool a detailed description of what it does, when to use it and what its parameters mean
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools
retrieved: 2026-12-19
quote: "Provide extremely detailed descriptions. This is by far the most important factor in tool performance."
applies_to: [Claude API, any tool-calling model]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: {cost: estimate, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Tool descriptions drive whether the model picks the right tool and fills its arguments correctly. Source evidence: Anthropic calls detailed descriptions "by far the most important factor in tool performance".

## How to use
Review own tool and MCP definitions: one-line descriptions without when-to-use guidance and parameter meanings are candidates. Related: skill-description-trigger.

## Caveats
Longer descriptions add input tokens on every request where the tool is loaded; weigh against tool-search-defer-tools.
Effect assumes own tools with terse descriptions and observed wrong tool choices or arguments.
Own measurement (`kb/measurements/detailed-tool-descriptions/`): the same tools with one short line each led to many wrong bookings on Haiku 5.5 and some on Opus 5.5, where detailed descriptions gave none; all runs with short descriptions still reported the work as complete, and Opus 5.5 also cost more. The tools held several conventions that cannot be guessed (time zone, units, exclusive end day) and gave no error on wrong use. With self-explaining parameters the difference is smaller, so the values were not raised.
