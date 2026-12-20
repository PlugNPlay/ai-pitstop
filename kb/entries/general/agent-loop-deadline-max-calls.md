---
id: agent-loop-deadline-max-calls
title: Give an agent loop a deadline and a maximum number of tool calls
category: technique
provider: general
trust: official
source: https://developers.openai.com/api/docs/guides/function-calling
retrieved: 2026-12-19
quote: "Set a deadline and a maximum number of function calls for the whole task."
applies_to: [any agent harness]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Bounding an agent loop by time and by tool-call count limits the cost of runaway or stuck runs. Source evidence: OpenAI's function-calling guide.

## How to use
Check scheduled and unattended agents for a turn or tool-call limit (for example Claude Code `--max-turns`) and a timeout. Show the agent the elapsed time against the limit, so that it can pace itself.

## Caveats
A limit set too low stops legitimate long tasks; log when it triggers.
Reason for the clock: "Without a clock that shows elapsed time against that limit, Claude can misjudge how long it has worked. It may start work it can’t finish before the timeout, or stop when it still has time to check its work." (https://claude.dev/blog/unhobbling-agent-harnesses/) In the OpenAI Responses API `max_tool_calls` covers only built-in tools of one response; limits for your own functions are up to the application.
Effect assumes unattended agents without any loop bound.
Own measurement (`kb/measurements/agent-loop-deadline-max-calls/`): a call limit written in `CLAUDE.md` reduced the calls to a service that stayed busy, on Opus 5.5 and Haiku 5.5, with the same points; cost overlapped. Without a limit both models gave up by themselves, so no endless loop appeared. A hard limit of the harness and a deadline in time were not measured.
