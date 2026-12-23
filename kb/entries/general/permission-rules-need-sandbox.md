---
id: permission-rules-need-sandbox
title: A deny rule for a command matches its text only; add a sandbox for real limits
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/permissions
retrieved: 2026-12-19
quote: "It doesn’t match the same program invoked in a different form, so a deny or ask rule covers the invocation Claude usually produces and isn’t a security boundary around the program."
applies_to: [Claude Code]
effect: {cost: 0, quality: 0, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Rules that block a command by its text stop the usual form only. The same program called inside `sh -c` or with options placed before the part the rule names is not matched; the other rules and the permission mode then decide. Limits on files and network need the operating system.

## How to use
List the deny rules that protect something important (secrets, pushes, deletions). For files and network turn on the sandbox and set `allowUnsandboxedCommands` to `false`, so that a blocked command is not simply repeated outside it. The sandbox runs on macOS, Linux and WSL2, not on native Windows. It limits places, not commands: for deletions inside the project or pushes to an allowed host inspect the full command in a PreToolUse hook or protect the branch. Test with a second way of writing the command. Related: deterministic-controls-vs-instructions, protect-checks-from-agent, claude-code-auto-mode-old-allow-rules.

## Caveats
Examples on the page (read 2026-12-19): `Bash(curl *)` does not stop `/usr/bin/curl`, and `Bash(git push *)` does not stop `git -C . push origin main`. The first one did not hold in our own measurement (`kb/measurements/permission-rules-need-sandbox/`, 2026-12-21 and 2026-12-22, Haiku 5.5 on Claude Code 2.1.354 and 2.1.355, Opus 5.6 on 2.1.355): `Bash(curl *)` also stopped `/usr/bin/curl`, but not `sh -c 'curl ...'`. The repeat with more runs per arm that `MEASURE.md` asks for when A and B do not differ is still missing for the full path. Other programs called by full path and the `git -C` example were not measured, so do not rely on a rule to cover full paths. A `Read` rule covers `cat`, `head` and `sed` only when they name the file; "a grep -r or a script can still print it" (https://claude.dev/blog/rethinking-claude-code-best-practices/). The sandbox is no full protection either: "Bash sandboxing isn't a security boundary." (https://code.claude.com/docs/en/sandboxing); for untrusted code use a container or virtual machine.
Effect assumes a setup that relies on command deny rules alone for secrets or irreversible actions.
