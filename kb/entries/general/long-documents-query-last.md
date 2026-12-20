---
id: long-documents-query-last
title: With long inputs, put the documents first and the question last
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
retrieved: 2026-12-19
quote: "Queries at the end can improve response quality by up to 30 percent in tests, especially with complex, multidocument inputs."
applies_to: [Claude API, Gemini API, any long-context prompt]
effect: {cost: 0, quality: 1, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
For long, document-heavy prompts, placing the question after the documents improves answers. Source evidence: Anthropic reports up to 30 percent better response quality in its tests; Google gives the same advice.

## How to use
Check prompts that combine long documents with a question: move the question and instructions after the documents. This also keeps the document prefix stable for caching, see cache-prefix-order.

## Caveats
Google: "the model's performance will be better if you put your query / question at the end of the prompt" (https://aistudio.google.com/docs/long-context). The 30 percent is Anthropic's upper bound, not measured here.
Effect assumes prompts with 20k+ tokens of documents and the question at the start.
Own measurement (`kb/measurements/long-documents-query-last/`): no statement possible. Haiku 5.5 answered all questions correctly with the questions before and after the documents. Harder questions or longer inputs were not measured.
