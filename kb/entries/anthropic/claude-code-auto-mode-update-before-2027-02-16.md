---
id: claude-code-auto-mode-update-before-2027-02-16
title: Update Claude Code and check gateways before 2027-02-16 to keep auto mode's checks
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/auto-mode-classifier-billing
retrieved: 2026-12-19
quote: "To keep auto mode’s checks, follow these steps before February 16, 2027:" ; "Update each Claude Code you run to v2.1.345 or later" ; "From that date, on an earlier version, you can see a permission prompt, a denial, or a request error."
applies_to: [Claude Code]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-02-20
---

## Claim
From February 16, 2027 auto mode relies on checks by the server. Claude Code older than v2.1.345, or a gateway that does not pass these checks through, then leads to approval prompts, denials or errors. Behind such a gateway prompts and denials can appear before that date.

## How to use
Update every installation, also on servers and in CI. Behind an LLM gateway check that it forwards the `anthropic-beta` header and the `safeguards` body field unchanged and keeps `safeguard_results` in the response. Remove `CLAUDE_CODE_AUTO_MODE_SERVER=0`, and `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` if the gateway does not need it, then restart Claude Code. `/status` shows in the row "Auto mode server" whether the server checks the session. Unattended `-p` runs are the most exposed: they get denials, nobody can approve.

## Caveats
Cost: as long as the checks of the server do not reach a session, Claude Code sends its own classifier requests, and these count as token usage, unless the API has stopped accepting them. Per the page Pro, Max, Ultra and Team plans never see the notice about it. Sessions with non-Claude models and regions without these checks lose the automatic review on that date. Check this entry again after the date.
Effect assumes auto mode in unattended runs, an old version or a gateway.
