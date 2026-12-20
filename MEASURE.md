# Measurements in this knowledge base

For people and coding agents. Every own number in this KB follows one standard, so that anyone can reproduce it and results from different setups can be combined.

## The standard
Every measurement has these parts. No part is optional.
1. **Protocol** (`kb/protocols/<id>.md`): which entries it fits, the one variable that differs between A and B, a **control** value that must be equal in A and B, the metric, the checks.
2. **Runner** (`kb/tools/`): one command that runs all A/B runs (alternating, n >= 3 per arm), checks inputs before the first run, stops with a clear message on dialogs or errors, and cleans up after itself.
3. **Report script**: reads the raw data (never typed numbers) and writes the result file **only if all checks pass**: n >= 3 per arm, same model and tool versions, control equal, no invalid runs. Warns when the effect is not clearly larger than the spread, or exactly 0.
4. **Result file** (`kb/measurements/<entry id>/<date>-<letter>.yaml`): every run, the control values, model, tool version, the **driver** (size of the cause per run, counts only, e.g. tools loaded; the protocol says so if there is none) and `protocol_rev` (hash of the protocol file and the scripts it lists). One file per runner call.
5. **Checker** (`kb/tools/check_measurements.py`): validates all result files and groups only comparable ones: same entry, model, metric, pattern (if recorded), tool minor version and `protocol_rev`. Shows the delta per driver unit and marks results made with an older protocol revision.

Own numbers never go into a KB entry: a number next to an official claim would read as official. Techniques without an official source get a `trust: measured` entry, which needs a protocol and at least one result file.

## Run an existing protocol
Each step has a check. Do the steps in order; stop and report if a check fails twice. Commands run from the repo root. Scratch files go to `~/ab-measure/`, never into the repo. Note the date once, before the first run, and use it in every step, also if the runs go past midnight.

1. **Pick.** Find a protocol that fits the entry you want to measure: `grep -l '<entry id>' kb/protocols/*.md`, then read its *Fits entries*. No match: [`kb/protocols/README.md`](kb/protocols/README.md) says what each protocol measures. The entry id is the file name (without `.md`) in `kb/entries/<provider>/`.
   Check: `ls kb/protocols/<protocol>.md kb/entries/*/<entry id>.md` lists both files.
2. **Read the protocol** fully: *What you need*, then do *Prepare* including all of its checks.
   Agents in a sandbox: runners start real sessions and need network; if the protocol says it cannot run in your sandbox, hand the *Run* command to the user (in Claude Code: `! <command>`).
3. **Run** the command from the protocol's *Run* section. Every call gets its own new work folder and its own `--out` file; several calls run one after the other. If the runner has a cost limit (`--max-cost`), set it.
   Check: exit code 0, last line `written ...`, no `FAIL` line; else see the protocol's *Known failure messages*.
   `WARN` about a small effect (`overlap`, `delta is exactly 0`, `not larger than`): rerun once with N = 6, new work folder and new `--out` file. If that costs too much, say so in the PR. Submit every valid result file, the N = 3 one too: a small or zero effect is a valid result, and leaving one out would distort the picture. Any other `WARN` describes the runs: no rerun, mention it in the PR.
4. **Add the file**, only if step 3 ended with `written <file>`; copy exactly that file. Letter = next free one for that entry and date (`-a`, then `-b`, ...):
   ```bash
   ls kb/measurements/<entry id>/ 2>/dev/null          # see which letters exist
   mkdir -p kb/measurements/<entry id>
   cp <file> kb/measurements/<entry id>/<date>-<letter>.yaml
   python3 -I kb/tools/check_measurements.py kb
   ```
   Check: your file prints `ok`, exit code 0.
5. **Privacy.** Setup text, labels and note must not contain paths, names, emails, account ids, server or product names of your private setup.
   Check: `grep -nE '/home/|/Users/|@|https?://' kb/measurements/<entry id>/*.yaml` prints nothing, and you have read the `setup:` line.
6. **Pull request** from your fork (standard GitHub flow; maintainers may push to a branch directly):
   ```bash
   gh repo fork --remote          # once: creates your fork, sets it as remote "origin", the original as "upstream"
   git fetch upstream
   git switch -c measurement/<entry id>-<date> upstream/main
   git add kb/measurements/<entry id>/
   git commit -m "measurement: <entry id> <date>"
   git push -u origin HEAD
   gh pr create --repo <owner>/<repo> --base main --fill
   ```
   `<owner>/<repo>` is the original repo, not your fork: `git remote get-url upstream` shows it.
   Without `gh`: fork in the web UI, `git remote add upstream <original url>`, push to your fork, open the PR there.
   The protocol must already be in `upstream/main`; if its own PR is still open, branch from that PR's branch. Results of one protocol for several entries may go into one PR: branch `measurement/<protocol>-<date>`.
   The PR contains only the new result files (plus protocol or doc fixes, if you found a gap). Never edit numbers by hand, never edit the entry itself.

## Reproduce or compare a measurement
Someone added a result and you want to check it or add your own for comparison.
1. Open their file in `kb/measurements/<entry id>/`. Note `protocol`, `protocol_rev`, `model`, `tool_version`, `setup`.
2. Check the protocol is unchanged since: `python3 -I kb/tools/check_measurements.py kb` must not mark their file `[older protocol_rev]`. If it does, their result was made with an older protocol; use `git log -- kb/protocols/<protocol>.md kb/tools/` to see what changed, and say so in your PR.
3. Run the same protocol with the same `model` (steps 1-6 of *Run an existing protocol*). The raw data of others stays private; you can confirm a result only by measuring yourself.
4. Compare with the checker summary, in this order:
   - **Direction** (saves or costs): must match.
   - **Delta per driver unit** (e.g. tokens per tool): this is the number to compare across setups. Absolute deltas and percentages depend on the size of each setup and do not compare.
   - Only within the same group (*The standard*, part 5). Across models or tool versions, results are separate facts, not a contradiction.
5. **Deviation rule (provisional):** if your per-unit value differs from theirs by more than both spreads together plus 10 %, explain it in the PR (other tool version, other kind of servers, other plan) or open an issue. Never edit their file.
   The threshold is a first guess, not derived from data. It will be revised once several setups have measured the same entry; changes to it are noted in this file.

## Write a new protocol
Needed when no protocol fits (other metric, other tool, other kind of change).
1. Copy [`kb/protocols/TEMPLATE.md`](kb/protocols/TEMPLATE.md) to `kb/protocols/<id>.md`, fill every section. Reuse existing runners and report scripts where they fit; extend them rather than copying.
2. Add the protocol to the table in `kb/protocols/README.md`; the entries it fits go under *Fits entries* in the protocol itself.

**Acceptance checklist** (all in the PR description, with output):
- [ ] A and B differ in exactly one variable (shown by the *Prepare* check).
- [ ] The control value is equal across arms in a real run.
- [ ] One real run, n >= 3 per arm, result file passes `check_measurements.py`.
- [ ] Negative tests, each with its output: n < 3 fails; unequal control fails; wrong entry id fails before any run; a blocked run (dialog/timeout) stops with a clear message and leaves nothing running; no result file is written on failure.
- [ ] Cold-read test: a fresh agent that has never seen the repo reads `AGENTS.md` → `MEASURE.md` → the protocol and writes down the exact commands plus every unclear point; all points are fixed or answered.
- [ ] Human review of the protocol.

Found a gap while running a protocol? Refine the protocol, runner or this file in the same PR, and say what failed.
