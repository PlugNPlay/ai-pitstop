---
id: blanket-tool-use-instructions-overtrigger
title: State when to use a tool instead of an unconditional "always use it" rule
category: antipattern
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5
retrieved: 2026-12-19
quote: "Avoid blanket instructions such as “search for any present-day factual question, regardless of how confident you are.” In Anthropic’s testing, that instruction made the model search on half of the prompts that needed no search. It didn’t produce more correct answers."
applies_to: [Claude Haiku 5.5, Claude Opus 4.6, Claude Opus 5.5]
effect: {cost: 1, quality: 0, speed: 1, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5, claude-opus-4-6]
review_after: 2027-06-19
---

## Claim
Unconditional "always use tool X" rules can add useless tool calls without gaining accuracy; say when the tool is needed instead.

Source evidence: On Haiku 5.5 a blanket always-search rule made the model search on half of the prompts that did not need it, with no accuracy gain. Targeted text (date plus a note that facts may have changed) raised search only where needed.

## How to use
Flag unconditional tool-use rules ("always use X", "if in doubt, use X") in prompts for Haiku 5.5; replace with conditional wording and re-test. For Opus 4.6 the general best-practices page says the same: "Instructions such as “If in doubt, use [tool]” cause overtriggering." (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices).

## Caveats
Opposite risk exists: Sonnet 5.5 guide says to remove language that discourages tool use ("only use tools when strictly necessary") if it answers from stale knowledge. Not shown for Sonnet 5.5 or Fable; Opus 5.5 is not named by the page and rests on the own measurement below. The quoted result is from Anthropic's test set; verify on own evals.
Effect assumes a search-heavy workload with a blanket search rule, so many calls carry needless search results and latency.
Own measurement (`kb/measurements/blanket-tool-use-instructions-overtrigger/`): with the rule "search for every question" both models searched for every question that needed no search, and did not answer more correctly. On Opus 5.5 that cost clearly more; on Haiku 5.5 the cost overlapped, because a search was one short local command. Web searches with long results cost more per needless call.
