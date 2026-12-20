# Protocol: claude-code-ctx-flag-ab
Measures how much context one Claude Code setting adds or saves, by A/B on otherwise identical sessions.

## Fits entries
- `claude-code-disable-claudeai-connectors` (setting `disableClaudeAiConnectors`)
- Any other entry about a setting that changes what Claude Code loads into context (MCP servers, tools, skills, instruction files). Add the entry id here when you first measure it.

How to run it: `MEASURE.md`, section *Run an existing protocol*.

## What you need
- `bash`, `python3` (3.9+), `tmux`, a logged-in `claude` with network.
- Cost: 2 x N real sessions, 2 short turns each (about 25-35k context tokens per request, mostly cached). Use `haiku` unless the entry is about a specific model; results are only comparable within one model.
- Not runnable inside a sandbox that blocks starting `claude`, network, or `tmux` (needs a writable `/tmp` or `TMUX_TMPDIR`).

## Prepare
1. Two settings files that differ only in the setting under test. Example for `claude-code-disable-claudeai-connectors`:
   ```bash
   mkdir -p ~/ab-measure/run
   echo '{"disableClaudeAiConnectors": false}' > ~/ab-measure/a.json
   echo '{"disableClaudeAiConnectors": true}'  > ~/ab-measure/b.json
   ```
   Check: `diff ~/ab-measure/a.json ~/ab-measure/b.json` shows exactly one changed value.
2. Something to measure? For connectors: `claude mcp list | grep -c '^claude.ai .*Connected'` must be > 0, else stop.
3. Trust the work folder once: `cd ~/ab-measure/run && claude`, choose "Yes, I trust this folder", `/exit`. Agents cannot answer this dialog: ask the user. Skipped and untrusted → the run stops within a minute with `FAIL trust dialog`.

## Run
```bash
kb/tools/ab_ctx_run.py ~/ab-measure/a.json ~/ab-measure/b.json ~/ab-measure/run 3 haiku -- \
  --supports <entry id> --protocol claude-code-ctx-flag-ab --date $(date +%F) \
  --setup "<generic description of what drives the effect, numbers only, e.g. 8 claude.ai connectors connected>" \
  --a-label "<setting> false" --b-label "<setting> true" \
  --out ~/ab-measure/measurement.yaml
```

## Scripts
- kb/tools/ab_ctx_run.py
- kb/tools/ab_ctx_report.py
- kb/tools/kb_rev.py

## What the runner does
1. Pre-checks: entry and protocol exist, tools installed, folder trusted (fails fast instead of after a long run).
2. Records the number of connected MCP servers (`claude mcp list`) as `mcp_connected`.
3. Per run: interactive session `claude --model <model> --settings <A or B> --session-id <uuid> "Reply only with: OK"` in tmux, then a second `Reply only with: OK` (some tools load only after turn 1). Runs alternate A, B, A, B, ... (n >= 3 per arm).
4. `kb/tools/ab_ctx_report.py` reads the transcripts and writes the YAML file only if all checks pass.

## Control and checks
- Metric: context tokens of the request that answers user turn 2 (input + cache read + cache write; independent of cache hits).
- Driver (recorded per run, counts only, no names): deferred tool names and MCP instruction blocks loaded by turn 2. The checker shows the delta per tool, which is what compares across setups.
- Control: same value for user turn 1 must be equal in both arms (within 1 %), else the arms differ in more than the setting.
- Fails on: n < 3 per arm; different models or Claude Code versions; unequal control; a run with tool calls (turns not comparable).
- Warns on: A/B delta not clearly larger than within-arm spread; delta exactly 0 (check the setting took effect, see `MEASURE.md` step 2).

## Known limits
- The driver count reads internal transcript records (`deferred_tools_delta`, `mcp_instructions_delta`) whose format Claude Code does not document. If an update changes them, the report fails with `driver is 0 in all runs`; then the counting in `ab_ctx_report.py` must be adapted (new protocol_rev).
- The trust dialog is detected by its English text. With another UI language only the 240 s timeout applies, with the more general message.
- The runner waits a fixed 2 s before sending the second message. On a very slow machine the message can be lost; the run then stops with a timeout. It cannot produce a wrong number.

## Known failure messages
| message | cause | fix |
|---|---|---|
| `no such entry` / `no such protocol` | typo in `--supports` / `--protocol` | use the exact file names (checked before any session starts) |
| `FAIL trust dialog` / `timeout waiting for turn` | a dialog blocks the session (trust, login, update) | Prepare step 3; or run `claude` in the work folder by hand once |
| `tmux not installed` / tmux socket error | missing tool or sandbox | install tmux; run outside the sandbox |
| `n=... < 3` | fewer than 3 runs per arm | rerun with N >= 3 |
| `models differ` / `versions differ` | Claude Code updated or model changed mid-run | rerun all runs in one go |
| `control turn ... differs` | arms differ in more than the setting | files differ in one value only, same folder, close other sessions, rerun |
| `tool call(s), turns not comparable` | the model used a tool instead of replying OK | rerun; if it repeats, report it in the PR |
| `driver is 0 in all runs` | transcript format changed after a Claude Code update | adapt the driver count in `ab_ctx_report.py`, open a PR |
| `WARN delta is exactly 0` | setting did not take effect, or nothing to measure | redo Prepare step 2; check the setting name |
| `WARN delta ... not clearly larger than spread` | small or noisy effect | rerun with N = 6, then submit |

## Report
One file per runner call in `kb/measurements/<entry id>/<date>-<letter>.yaml`, schema in `kb/README.md`. The file holds every run, not just the mean.
