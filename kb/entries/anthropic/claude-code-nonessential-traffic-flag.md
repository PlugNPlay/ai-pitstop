---
id: claude-code-nonessential-traffic-flag
title: CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC is broader than telemetry and also turns off feature-flag features and artifacts
category: antipattern
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/env-vars
retrieved: 2026-12-19
quote: "to disable nonessential network traffic: auto-updates, telemetry, error reporting" ; "Claude Code skips that fetch in these sessions: A session where you set `CLAUDE_CODE_DISABLE_FEATURE_FLAGS`, `DISABLE_TELEMETRY`, `DO_NOT_TRACK`, or `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`" ; "Has no effect when `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` has turned artifacts off"
applies_to: [Claude Code]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` disables more than telemetry: nonessential traffic such as auto-updates and error reporting, feature-flag fetching (so flag-gated features become unavailable) and artifacts. `DISABLE_TELEMETRY` and `DO_NOT_TRACK` also make Claude Code skip the feature-flag fetch.

## How to use
If a setup sets the variable only to stop telemetry or error reports but uses or wants artifacts, Remote Control or other flag-gated features, propose narrower variables and show the trade-off:
- `DISABLE_ERROR_REPORTING=1` (error reports) and, if wanted, `DISABLE_AUTOUPDATER=1` (background updates; `DISABLE_UPDATES` also blocks manual ones): neither is listed as turning off feature-flag fetching.
- `DISABLE_TELEMETRY=1` is not a clean replacement: it also turns off feature-flag fetching, so most flag-gated features stay unavailable. Remote Control is a documented exception (see Caveats).
- `DISABLE_FEEDBACK_COMMAND=1` if `/feedback` must stay off.
Symptom for artifacts: Claude says it cannot publish, or writes a local HTML file without a link.

## Caveats
Env-vars page: any non-empty value counts, so `0` or `false` still disables the traffic; unset the variable (the page's general note also names an empty value) to allow it again. Removing a variable from a settings file `env` block takes effect at the next launch of `claude`; shell variables are read at startup.
Remote Control (https://code.claude.com/docs/en/remote-control): unavailable with this variable or `CLAUDE_CODE_DISABLE_FEATURE_FLAGS`; with only `DISABLE_TELEMETRY` or `DO_NOT_TRACK` it "stays available unless your organization requires" Trusted Devices, from a minimum version (Claude Code v2.1.283 or later, v2.1.304 or later in the Desktop app).
Artifacts (https://code.claude.com/docs/en/artifacts, Availability): off by default "When the `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` variable is set" (in the list below the requirements table); the list does not name the narrower variables above, other availability conditions still apply.
The narrower variables do not reproduce everything: the row of the broad variable also lists release notes, the PR and MR status badge checks, availability checks such as fast mode, and background runs of plugin `command` sources. It says official plugin marketplace auto-install is not covered by it (separate variable).
Effect is an estimate, not from the docs: no cost change; quality and reliability gain only for setups that need the disabled features.
