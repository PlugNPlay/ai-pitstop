---
id: google-model-gemini-helium
title: Gemini Helium price and defaults that change on migration
category: model
provider: google
trust: official
source: https://aistudio.google.com/docs/pricing
retrieved: 2026-12-19
quote: "Input price</th> <th>Free of charge</th> <th>$1.50" ; "Output price (including thinking tokens)</td> <td>Free of charge</td> <td>$7.50" ; "Context caching price</td> <td>Free of charge</td> <td>$0.075"
applies_to: [gemini-helium]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [gemini-helium]
review_after: 2027-03-19
---

## Claim
The Standard paid price of gemini-helium is $1.50 per 1M input tokens and $7.50 per 1M output tokens, thinking included; cached input costs $0.075. Batch and Flex cost half. Its default thinking level is high.

## How to use
When moving from Gemini 3.8 Flash set `thinking_level` on purpose, because Helium starts at `high` instead of `medium`. Remove low `max_output_tokens` caps, remove explicit caches and set `"processing": "auto"` for video in background requests. Related: google-implicit-caching-default, google-gemini-sampling-params-ignored, reasoning-token-reserve, media-resolution-downscale.

## Caveats
The quote copies table cells with their HTML tags, as the page delivers them. They do not name the model; see the section Gemini Helium. Migration facts: https://aistudio.google.com/docs/whats-new-gemini-helium. There: "Requests with `background` set to `true` fall back to `"static"` when you omit `processing`". Google recommends Gemini 3.5 Flash-Lite for high-volume classification and routing. Generally available since 2026-12-18.
