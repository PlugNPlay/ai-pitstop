---
id: terse-internal-files
title: Write internal agent files (memory, state, briefs) in terse English
category: technique
provider: general
trust: measured
source: kb/protocols/terse-english.md
retrieved: 2026-11-27
quote: none (own measurement, no official source)
applies_to: [Claude Code, Claude models]
effect: {cost: 1, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-05-27
---

## Claim
In the first measurement (one model, three internal files, see `kb/measurements/terse-internal-files/`), terse English cost fewer input tokens than the same content as normal English prose, and normal English prose cost fewer than the same content as German prose. Comprehension questions were answered equally well in all three versions; all facts (numbers, paths, identifiers) were kept in every version.

## How to use
For instruction, memory and state files that an agent loads often: compare the token cost of the file as written with a terse rewrite, and check the rewrite with comprehension questions before adopting it.

## Caveats
Own measurement, one model (Haiku), three files, rewrites made by another model (Sonnet); see the protocol for limits. Comprehension scores were near the maximum in all versions, so the questions may be too easy to show a comprehension loss (ceiling effect). The measured cost value is the token saving on the rewritten files, not on total usage; the share of total usage depends on how often the files load. Speed set to 0: no wall-clock effect was measured or is expected beyond token count. Terse text can cost comprehension: the protocol measures both. Own numbers are not stated here; they live in the measurement files.
