---
id: media-resolution-downscale
title: Lower image and media resolution where detail is not needed
category: technique
provider: general
trust: official
source: https://aistudio.google.com/docs/media-resolution
retrieved: 2026-12-19
quote: "For video, `low` and `medium` settings are treated identically (70 tokens) to optimize context usage."
applies_to: [Gemini API, Claude Code, any model with image input]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5, claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Image, PDF and video tokens depend on resolution, so screenshots and media sent at full resolution cost more than needed when the task does not need the detail. Source evidence: Google's media-resolution page sets token counts per resolution level.

## How to use
For screenshot-heavy agents, check whether images can be downscaled or a lower resolution level used without losing accuracy.

## Caveats
The image token counts are in the page table (not quoted). Claude bills images by pixel size; check the vision docs before transferring numbers.
Gemini Helium (https://aistudio.google.com/docs/whats-new-gemini-helium): PDFs are sent as page images only unless you ask for the text, and "explicitly requesting `page_text` bills the extracted text tokens". In synchronous requests from supported Google GenAI SDK versions, video without a `processing` value is handled automatically (short clips static, long ones agentic), but "Requests with `background` set to `true` fall back to `"static"` when you omit `processing`", so set it to `"auto"` there.
Effect assumes many images per session at full resolution.
Own measurement (`kb/measurements/media-resolution-downscale/`): photos with large, easily readable print at half the side length cost clearly less in Claude Code on Haiku 5.5 and Opus 5.5, with equally good answers. Fine detail that gets lost when scaled down was not measured. Claude Code shrinks very large images itself, so beyond that size no further saving is to be expected.
