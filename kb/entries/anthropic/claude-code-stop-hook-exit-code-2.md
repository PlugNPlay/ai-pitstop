---
id: claude-code-stop-hook-exit-code-2
title: Exit code 1 in a Stop hook lets Claude finish; use exit code 2 to send it back
category: antipattern
provider: anthropic
trust: official
source: https://claude.dev/blog/rethinking-claude-code-best-practices/
retrieved: 2026-12-19
quote: "When a test fails it’s common that it exits with 1, but since Claude Code treats that as a broken hook, Claude would just finish." ; "A hook gets cancelled after ten minutes, and then Claude can just stop."
applies_to: [Claude Code]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A check script in a Stop hook sends Claude back to work when it ends with exit code 2 and writes the reason to stderr. Exit code 1 alone, which failing tests usually return, counts as an error of the hook, and Claude ends its turn.

## How to use
Look at every Stop hook that runs tests or a linter: turn any failure into exit code 2 and print the failure to stderr. Set `timeout` for checks longer than ten minutes or move them to CI. Cap the number of repeats. Test the hook with a check that fails on purpose. Related: claude-code-stop-hook-additional-context, pass-fail-check-for-agent, deterministic-controls-vs-instructions.

## Caveats
The hooks reference (https://code.claude.com/docs/en/hooks) agrees: exit code 2 on `Stop` sends Claude back to keep working, any other code without valid JSON output is a non-blocking error (`onFailure: "block"` has no effect on `Stop` hooks), and a `command` hook may run 600 seconds by default. Returning JSON with `decision: "block"` and exit code 0 works too. JSON with `continue: false` takes precedence over exit code 2. If stderr contains `No such file` or `can't open` and stdout is empty, exit code 2 on `Stop` counts as a missing script and does not block.
Own measurement (`kb/measurements/claude-code-stop-hook-exit-code-2/`, 2026-12-21 and 2026-12-22, Haiku 5.5 on Claude Code 2.1.354 and 2.1.355, Opus 5.6 on 2.1.355): after the same failing check Claude went on working with exit code 2 and ended its turn with exit code 1. The ten-minute limit was not measured.
Effect assumes a Stop hook that passes on the exit code of a test command.
