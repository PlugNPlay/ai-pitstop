---
id: programmatic-tool-calling
title: Programmatic tool calling lets code filter tool data before it reaches the context
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling
retrieved: 2026-12-19
quote: "This reduces latency for multi-tool workflows and decreases token consumption by allowing Claude to filter or process data before it reaches the model’s context window."
applies_to: [Claude API]
effect: {cost: 0.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
With programmatic tool calling, Claude calls tools from code execution and processes their results in code, so bulky intermediate data does not enter the context. Anthropic says this reduces latency and token use for multi-tool workflows.

## How to use
For API agents that call many tools and aggregate their results, check whether programmatic tool calling fits. Related: tool-output-filter-before-context.

## Caveats
Claude API feature (the page names `allowed_callers` with code execution); availability per model on the page.
Effect assumes multi-tool workflows with large intermediate results.
