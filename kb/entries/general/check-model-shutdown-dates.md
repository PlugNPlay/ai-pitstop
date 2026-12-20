---
id: check-model-shutdown-dates
title: Check the shutdown date of the current model and of its replacement automatically
category: technique
provider: general
trust: official
source: https://developers.openai.com/api/docs/deprecations
retrieved: 2026-12-19
quote: "Check `shutdown_date` for both your current model and its proposed replacement"
applies_to: [any API-based setup]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Models are retired on fixed dates; a scheduled check of configured model ids against the provider's deprecation list avoids silent failures, and the replacement can be retired too. A retired id does not always fail: some providers route it to another model without an error. Source evidence: OpenAI's deprecations page.

## How to use
List the model ids a setup uses (configs, scripts, agents) and check them against the provider deprecation pages, for example in CI. Also compare the model named in the response with the one you requested. The OpenAI models API returns `shutdown_date`: `null` means that no date is announced; if the field is missing, look at the tables on the deprecations page.

## Caveats
Anthropic and Google publish their own deprecation pages.
Rerouting instead of an error: since 2026-12-01 Google sends `gemini-2.5-pro` to `gemini-3.8-flash` and `gemini-2.5-flash` to `gemini-3.5-flash-lite` (https://aistudio.google.com/docs/deprecations); for `gemini-4-argon` see google-model-gemini-4-carbon-price-change. From 2026-12-23 Codex switches existing threads from GPT-5.6 Sol to GPT-6.2 Sol and from GPT-5.6 Terra to GPT-6.1 Terra (https://learn.chatgpt.com/docs/changelog).
Effect assumes scheduled agents with pinned model ids.
