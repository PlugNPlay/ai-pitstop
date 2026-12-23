---
id: agent-memory-purpose-not-write-rules
title: Tell a strong model what its memory is for, not exactly what to write down
category: technique
provider: general
trust: official
source: https://www.anthropic.com/research/components-of-agent-memory
retrieved: 2026-12-19
quote: "When we set a rule to “record only failures,” both Opus 5 and Opus 4.7 lost much of the performance boost that memory gave them"
applies_to: [Claude Opus 5, Claude Opus 4.7, agents with a memory folder]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: {cost: estimate, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5, claude-opus-4-7, claude-opus-5-6, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
For capable models it is better to say that a memory exists and what it is for than to set narrow rules for what may be stored. Source evidence: the rule "record only failures" removed much of the gain from memory on two Opus models.

## How to use
Look for narrow write rules in memory instructions and replace them with the purpose. Store what cannot be looked up again (plans, tested rules, decisions), not the current state of files. Check the notes against the session transcripts from time to time and correct wrong ones. Related: claude-md-size, absolute-never-rules-and-accumulated-caution.

## Caveats
Measured by the provider on one benchmark with Opus 5 and Opus 4.7; for newer models the article reports no test of write rules (Opus 5.5 and Sonnet 5.5 gained from memory about as Opus 5 did). Weaker models are different: Sonnet 4.6 nearly doubled its score when it was told to read its memory before answering and to test its theories (same article). Rules that keep secrets or personal data out of memory stay necessary.
Effect assumes an agent with a writable memory and a narrow write rule.
Own measurement (`kb/measurements/agent-memory-purpose-not-write-rules/`): on Opus 5.6 adding the rule "record only failures" cost clearly in points, because correct values that had been found were not written down and were searched for again later; on Haiku 5.5 the effect went the same way but was smaller. Only this one rule was tested, so this says nothing about narrow write rules in general. The task rewards remembering correct values in particular, so read the effect as an upper bound rather than a typical one. There was no arm without memory.
