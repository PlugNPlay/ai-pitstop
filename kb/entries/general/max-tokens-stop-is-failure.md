---
id: max-tokens-stop-is-failure
title: Treat a response cut off at the output limit as failed, even if it parses
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5
retrieved: 2026-12-19
quote: "Treat any response whose `stop_reason` is `\"max_tokens\"` as failed, even if its text holds valid JSON, and retry."
applies_to: [Claude API, any API with a stop or finish reason]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A response that stopped at the output-token limit can be incomplete while still parsing as valid JSON. Harnesses should check the stop or finish reason and retry. Source evidence: the Sonnet 5.5 prompting guide.

## How to use
Check API code paths that parse model output: they should read the stop/finish reason and treat a length stop as failure. Related: reasoning-token-reserve, lower-effort-not-output-cap.

## Caveats
OpenAI and Google expose the same signal under other names (finish_reason / finishReason); not checked here.
Effect assumes API pipelines that parse output without checking the stop reason.
