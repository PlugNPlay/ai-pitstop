---
id: tool-output-filter-before-context
title: Filter bulky tool output with a hook or script before it enters the context
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "Instead of Claude reading a 10,000-line log file to find errors, a hook can grep for `ERROR` and return only matching lines, reducing context from tens of thousands of tokens to hundreds."
applies_to: [Claude Code, any agent harness]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5, claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Large tool outputs (logs, test runs, listings) cost tokens on every later request once they are in the context. A hook or script that filters them first (for example a grep for errors) keeps only the relevant lines. Source evidence: the Claude Code cost page describes a hook that reduces a 10,000-line log from tens of thousands of tokens to hundreds.

## How to use
Look for tools or commands whose raw output regularly exceeds a few thousand tokens; add a filter step (hook, wrapper script, output cap) that returns only what the task needs. Related: subagents-offload-context.

## Caveats
Capping tool responses is the same idea at the tool level: Anthropic writes "For Claude Code, we restrict tool responses to 25,000 tokens by default." (https://www.anthropic.com/engineering/writing-tools-for-agents, engineering post 2025-09-11). A filter can drop a line the task needed; keep a way to get the full output.
Built in since Claude Code 2.1.346: results of background MCP tools over 50,000 characters are saved to a file instead of entering the context; a tool can raise the limit with `anthropic/maxResultSizeChars` (https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).
Effect assumes sessions where large raw outputs regularly enter the main context.
Own measurement (`kb/measurements/tool-output-filter-before-context/`): logs printed in full cost clearly more than the same logs filtered by the script, on Haiku 5.5 and Opus 5.5, with equal results. In most runs the agent filtered the output itself after the first full log, so the difference is mostly the price of one full log; an agent that takes in all of them pays several times as much (seen once).
