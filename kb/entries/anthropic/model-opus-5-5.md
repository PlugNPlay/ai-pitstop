---
id: model-opus-5-5
title: Claude Opus 5.5 profile and price
category: model
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/models/overview
retrieved: 2026-12-19
quote: "$4 / input MTok, $20 / output MTok"
applies_to: [claude-opus-5-5]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [claude-opus-5-5]
review_after: 2027-03-19
---

## Claim
Opus 5.5 is positioned for long-running agentic coding and knowledge work, listed at $4 per input and $20 per output million tokens. Its default effort is medium and adaptive thinking is always on.

## How to use
The models overview recommends starting with Opus 5.5 for most workloads; cheaper models (Sonnet 5.5, Haiku 5.5) are alternatives to evaluate. It names Fable 5.2 for demanding reasoning and long-horizon agentic work, or when Opus 5.5 at higher effort still falls short. Compare cost per solved task, not per token.

## Caveats
Context window, max output and retirement date are in the source table; re-check before use. On the Claude API, Opus 5 and earlier Opus models default to high effort (https://platform.claude.com/docs/en/build-with-claude/effort); in Claude Code, Opus 4.7 defaults to xhigh (https://code.claude.com/docs/en/model-config).
