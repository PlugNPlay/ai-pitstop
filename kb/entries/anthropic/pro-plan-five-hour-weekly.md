---
id: pro-plan-five-hour-weekly
title: Pro plan has a five-hour session limit and a weekly limit
category: plan
provider: anthropic
trust: official
source: https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan
retrieved: 2026-12-19
quote: "Pro and Max plans have a five-hour session limit and a weekly limit."
applies_to: [Claude Pro, Claude Max, Claude Code]
effect: {cost: 0, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Two limit windows apply on Pro and Max: a five-hour session limit and a weekly limit. Max and Ultra also have a separate weekly limit for Fable per the same page.

## How to use
Plan work around both windows. Long sessions with large context can consume the session window quickly (own experience, not on the page); the support page names the /status command to monitor the remaining allocation.

## Caveats
Limit sizes are not stated as fixed numbers on this page. When the five-hour limit is reached in the middle of a response, Claude Code may finish the current step with a small capped allowance that counts toward the weekly limit (on Pro up to once per weekly period; rolling out gradually). Ultra has a weekly limit too; per the same page verified Ultra accounts have no five-hour limit. Limits can change; re-check each quarter.
Effect assumes the user regularly hits the five-hour limit in the middle of a task and waits for the reset.
