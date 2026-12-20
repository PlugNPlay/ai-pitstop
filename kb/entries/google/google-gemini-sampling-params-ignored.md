---
id: google-gemini-sampling-params-ignored
title: Current Gemini models ignore custom temperature, top_p and top_k or reject them
category: model
provider: google
trust: official
source: https://aistudio.google.com/docs/prompting-strategies
retrieved: 2026-12-19
quote: "Gemini 3.5 Flash, Gemini 3.5 Flash-Lite, Gemini 3.6 Flash, Gemini 3.7 Flash, Gemini 3.8 Flash, all Gemini 4 models, and future releases deprecate `temperature`, `top_p`, and `top_k`. These models silently ignore in-range custom values with HTTP `200` and no warning"
applies_to: [Gemini 3.5 Flash, Gemini 3.5 Flash-Lite, Gemini 3.6 Flash, Gemini 3.7 Flash, Gemini 3.8 Flash, Gemini 4, gemini-helium]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
On Gemini 3.5 Flash and Flash-Lite, 3.6, 3.7 and 3.8 Flash and all Gemini 4 models, custom sampling values inside the allowed range are silently ignored, so settings meant for determinism or variety do nothing.

## How to use
Remove sampling settings from the configs of these models and do not rely on them for reproducibility.

## Caveats
Not everything is ignored silently: out-of-range values return a 400 error, `top_k` returns 400 on the Interactions API, and the page says future models may return 400 for any custom value. The Gemini Helium page says the same for `gemini-helium` (https://aistudio.google.com/docs/whats-new-gemini-helium).
Google-only fact; not testable with Claude.
Effect assumes configs that rely on temperature for determinism.
