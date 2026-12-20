---
id: async-tools-slow-tool-calls
title: Answer tool calls that take minutes with a running status so Claude can go on
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/async-tools
retrieved: 2026-12-19
quote: "For a tool that returns in seconds, an ordinary result is simpler because sending the result later usually costs another request and a response."
applies_to: [Claude API]
effect: {cost: 0, quality: 0, speed: 1, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
On the Messages API an application can answer a slow tool call at once with a `tool_result` of `status: "running"` and send the real result later. Claude goes on with other work in the meantime.

## How to use
Look in your own harness for tools that block the loop for minutes (builds, test suites, remote jobs). Answer them with the running status, declare the wait tool in `tools` and send the final result when it is there. Leave fast tools as they are.

## Caveats
The application has to track the running calls itself; the API measures no timeout and does not report which calls are running. Supported models and platforms are listed on the page; on the `bedrock-runtime` route of Amazon Bedrock it works through InvokeModel only, not Converse. Each late result usually costs one more request.
Effect assumes a custom harness with tool calls of several minutes and other work to do meanwhile.
