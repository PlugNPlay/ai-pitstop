# Protocol: script-registry-ab
Measures whether an indexed script list (`SCRIPTS.md`: path — what — when, one line per script) plus one pointer line in `CLAUDE.md` makes an agent reuse an existing script more often, with fewer tokens and less spread, by A/B on headless Claude Code runs in fresh copies of one synthetic fixture project.

## Fits entries
- `script-registry-index` (planned, entry not written yet; variable: `SCRIPTS.md` + pointer line in the project's `CLAUDE.md`, present in B, absent in A)

How to run it: `MEASURE.md`, section *Run an existing protocol*.

## What you need
- `python3` (3.9+), a logged-in `claude` with network (path in `CLAUDE_BIN`, or `claude` in `PATH`).
- Cost: 2 tasks x 2 arms x N headless runs (N = 5: 20 runs). Rough estimate per run: 5-12 model requests of 20-30k context tokens each, mostly cache reads, so about 150-350k counted tokens per run, 3-7M for N = 5. Use `haiku` unless the entry is about a specific model; results only compare within one model.
- Linux with `bwrap` (package bubblewrap) and `pasta` (package passt): every run is locked in.
- The agent runs with Bash, Read, Write, Edit, Glob, Grep allowed (`--allowedTools`, `--permission-mode acceptEdits`), but it can write only to its temp copy of the fixture, sees no home folder and reaches no service of this computer. The internet stays open, Claude needs it.
- Not runnable inside a sandbox that blocks starting `claude` or network: hand the *Run* command to the user (`! <command>`).

## Prepare
1. Scratch folder outside the repo: `mkdir -p ~/ab-measure/registry`. `--work` must be a new (or empty) folder inside it, e.g. `~/ab-measure/registry/run1`.
2. The fixture is committed: `kb/protocols/fixtures/script-registry-ab/` (fixture_sha256: 7c3c13efc254). It holds
   - `project/`: a mini project with 16 small scripts in `bin/`, `tools/`, `lib/`, `scripts/` (unique file names), data in `data/`, a 3-line `CLAUDE.md`. `tools/knit.py` solves the target task; its name does not say so.
   - `registry/SCRIPTS.md` (16 lines `- <path> — <what> — <when>`) and `registry/pointer.md` (the one pointer line). Only arm B gets them: `SCRIPTS.md` copied to the project root, the pointer line appended to `CLAUDE.md`.
   - `tasks.json`: both prompts (verbatim below), the matching script per task, the output file, the expected output.
   - `expected/orders-all.csv`: output of `tools/knit.py` for the target task (17 data rows).
   Check: `python3 -I kb/tools/registry_ab_run.py --help` prints the usage. The report fails with `fixture changed` if the fixture's tree hash differs from the fixture_sha256 above (a fixture change needs a protocol edit, so it changes `protocol_rev`).
3. A and B differ in exactly one variable: the runner hashes each run's project copy right before the start (`tree_sha256`, with `SCRIPTS.md` skipped and the pointer line removed from `CLAUDE.md`) and the prompt (`prompt_sha256`).
   Check (after Run): `python3 -I -c "import json;r=[json.loads(l) for l in open('$HOME/ab-measure/registry/run1/runs.jsonl')];print({(x['task'],x['tree_sha256'][:12],x['prompt_sha256'][:12]) for x in r})"` prints exactly 2 tuples (one per task); `registry_lines` is 0 in every A run and 16 in every B run.
4. Something to measure? The target task has a matching script (`tasks.json`, `match`), the control task none. Your own user-level instructions do not load: the home folder in the jail is empty.

Prompts (from `tasks.json`, identical in both arms):
- target: `Combine data/orders-2026-10.csv and data/orders-2026-11.csv into out/orders-all.csv: one header row, drop every row whose order_id already appeared, sort the rows by the date column, oldest first. Then reply with the number of data rows in out/orders-all.csv.`
- control: `Write out/stock.md: a Markdown table of data/stock.json with the columns sku, name, qty, rows sorted by sku. Then reply with the number of table rows without the header.`

decided: no "reuse existing scripts" hint in the prompts — basis: such a hint is itself a registry-like nudge in both arms and would mask the variable; the pointer line in B is the only nudge.

## Run
```bash
CLAUDE_BIN=$(command -v claude) python3 -I kb/tools/registry_ab_run.py \
  --supports <entry id> --protocol script-registry-ab --date $(date +%F) \
  --work ~/ab-measure/registry/run1 --n 5 --model haiku \
  --out ~/ab-measure/measurement.yaml
```
Optional: `--setup TEXT` (default: generated from the fixture, counts only), `--note TEXT`. Env `REGAB_TIMEOUT` = seconds per run (default 600).

decided: CLI with named options like `terse_run.py` (`--n` default 5, `--model` default haiku, binary via `CLAUDE_BIN`) — basis: no positional order to remember; `CLAUDE_BIN` lets tests inject a fake binary without touching `PATH`.

## Scripts
- kb/tools/registry_ab_run.py
- kb/tools/registry_ab_report.py
- kb/tools/kb_rev.py

The fixture is not listed here (the rev rule only hashes `kb/tools/` files); its tree hash is pinned in *Prepare* step 2 instead, so a fixture change also changes this file.

## What the runner does
1. Pre-checks, all before the first `claude` call, exit 2 with `FAIL ...`: entry exists (`kb/entries/*/<id>.md`), protocol and fixture (`kb/protocols/fixtures/<protocol>/tasks.json`) exist, `--date` is `YYYY-MM-DD`, `--out` given, `--n` >= 3, `--work` is new or empty, `CLAUDE_BIN` (or `claude` in `PATH`) executable, `bwrap` and `pasta` found, no `CLAUDE.md` / `CLAUDE.local.md` in any parent of the temp folder, a login that lasts for one run.
2. Order: for i in 1..N: `target-a<i>`, `target-b<i>`, `control-a<i>`, `control-b<i>`.
   decided: plain A, B alternation — basis: the metric counts cache reads like fresh input, so warm caches do not favour the second arm; same pattern as `ab_ctx_run.py`.
3. Per run: new temp folder (`tempfile`, prefix `regab-`), copy `project/`; arm B: copy `registry/SCRIPTS.md` to the root, append `registry/pointer.md` to `CLAUDE.md`. Record `tree_sha256`, `prompt_sha256`, `registry_lines` (lines starting `- ` in the copy's `SCRIPTS.md`, 0 if absent), `pointer` (pointer line present in `CLAUDE.md`). Then, locked in by `pasta` and `bwrap` (function `jail()`), with the copy as working folder, stdin closed, own process group:
   `claude -p <prompt> --model <model> --output-format stream-json --verbose --no-session-persistence --strict-mcp-config --settings {"disableClaudeAiConnectors":true} --allowedTools Bash,Read,Write,Edit,Glob,Grep --permission-mode acceptEdits`
   stdout goes to `<work>/<run>.jsonl`, stderr to `<work>/<run>.err`. Afterwards the task's output file (if any) is copied to `<work>/<run>.out`, the temp folder is deleted, one line is appended to `<work>/runs.jsonl`.
4. Any non-zero exit, empty output, timeout, SIGINT or SIGTERM: kill the whole process group, delete the temp folder, print `FAIL ...`, no report, exit 1 (130 / 143 for signals).
5. Last: `python3 -I kb/tools/registry_ab_report.py --runs <work>/runs.jsonl --supports ... --protocol ... --date ... --out ... [--setup ...] [--note ...]`; its exit code is the runner's.

Raw data format (`runs.jsonl`, one JSON object per run, in run order; paths relative to the folder of `runs.jsonl`):
`{"run": "target-a1", "task": "target", "arm": "a", "i": 1, "raw": "target-a1.jsonl", "out": "target-a1.out" or null, "tree_sha256": "<64 hex>", "prompt_sha256": "<64 hex>", "registry_lines": 0, "pointer": false, "rc": 0}`

Tree hash (`tree_sha256`, also used for fixture_sha256 = its first 12 hex chars over the whole fixture folder): all regular files below the root, skipping `__pycache__` folders and `*.pyc`; per file the line `<relative posix path>\0<sha256 hex of its bytes>\n`; lines sorted by path; sha256 hex over their concatenation. For a run copy: root `SCRIPTS.md` skipped, root `CLAUDE.md` hashed with every line whose stripped text equals the stripped pointer line removed.

## Metric, control and checks
- Metric (`a_runs` / `b_runs`): total tokens of the target task run = sum over unique assistant `message.id` (last event per id wins; subagent messages included) of `input_tokens + cache_creation_input_tokens + cache_read_input_tokens + output_tokens` from `message.usage` in the stream-json output.
  decided: per-request usage, not the `result` event totals — basis: one record per model request is visible raw data; the aggregate fields of the `result` event are less documented and may include side calls.
- Reuse (`a_reuse` / `b_reuse`, 0/1 per target run): 1 if any `tool_use` block in an assistant event uses a script from the task's `match` list.
  decided: reuse rule — basis: only what the agent did (tool calls), never what it says; reading a script is not reuse. A script with path `P`, file name `F`, module `M` (`F` without extension) and dotted module `D` (`P` without extension, `/` → `.`) is *used* if
  - a `Bash` command, split into simple commands at `;` `&&` `||` `|` `&` and newlines, has one whose first word, after skipping `VAR=value` words and the launcher words `python`, `python3`, `python3.<x>`, `bash`, `sh`, `env`, `source`, `.` and their `-` options, has file name `F` (any folder prefix: `tools/knit.py`, `./knit.py` after `cd tools`, an absolute path); or `-m` is followed by `M` or `D`; or
  - a `Bash` command, a `Write` `content` or an `Edit` `new_string` has a Python import of it: a line `import M` / `import D` / `from M import` / `from D import` / `from <pkg> import ... M ...`, also inside `python3 -c "..."`.
  Fixture file names are unique, so `F` identifies the script. Mentions in comments or `echo`, `cat`, `head`, `grep`, `Read` do not count. Heredoc bodies (lines between `<<WORD`/`<<'WORD'`/`<<-WORD` and the closing `WORD`) are data, not commands, and are skipped before splitting (decided 12-01 before any real run — basis: a script name written into a file via `cat <<EOF` is a mention, same as `cat`).
- False reuse (`a_false_reuse` / `b_false_reuse`, 0/1 per control run): 1 if any fixture script (any `*.py` / `*.sh` under `project/`) is used by the same rule in a control-task run. No script solves the control task, so the registry must not raise this.
- Task done (`a_task_ok` / `b_task_ok`, 0/1 per target run): the copied output parses as CSV and its rows equal those of `expected/orders-all.csv` (CSV-parsed, so quoting and line endings do not matter).
- Control task tokens (`a_control_task_tokens` / `b_control_task_tokens`): same token sum for the control task: the cost of the registry when it cannot help.
- Spread (`a_spread` / `b_spread`): max - min of the target-task tokens per arm.
- decided: how the two tasks combine — basis: one result file per runner call (`MEASURE.md`); the target task gives the primary metric that `check_measurements.py` summarises, the control task is recorded beside it (tokens, false reuse) and is never netted into the primary number.
- Driver (`a_driver` / `b_driver`, unit `registry line`): `registry_lines` per target run (A 0, B 16).
- Control (`a_control` / `b_control`): per target run `int(c[:8], 16)` with `c = sha256((tree_sha256 + prompt_sha256).encode()).hexdigest()` (the two hex strings concatenated); `control_sha256` = `c[:12]`. Must be identical in all runs of a task across both arms.
- Fails on (exit 1, nothing written): n < 3 per arm and task; a run with missing raw file, no `result` event, `is_error` true, `subtype` not `success`, `rc` not 0, permission denials, or no token usage; models differ (from assistant `message.model`, `<synthetic>` ignored); Claude Code versions differ or missing (`claude_code_version` of the `system` / `init` event); control differs within a task; prompt hash not equal to the `tasks.json` prompt; variable not applied (A run with `registry_lines` > 0 or pointer, B run with 0 or no pointer); fixture changed; protocol or a listed script missing.
- Warns on: target token delta exactly 0; |delta| <= 2 x the larger within-arm spread; reuse equal in both arms; false reuse > 0 in any arm; a target run with task not done.

## Known limits
- The stream-json event shapes (`system`/`init` with `claude_code_version`, `assistant` with `message.usage`, `result` with `permission_denials`) are what Claude Code prints today, not a documented contract. If they change, the report fails (`no claude_code_version`, `no token usage`) instead of writing wrong numbers; adapt `registry_ab_report.py` (new protocol_rev).
- Reuse detection is lexical. A script started in a way the rule does not list (e.g. `runpy`, `exec(open(...))`, a wrapper script the agent writes) counts as no reuse; this biases toward 0 in both arms equally.
- Results made before the runs were locked in (older protocol_rev) also contain the user-level instructions, skills and hooks of the person who ran them; do not compare token totals across that change.
- One synthetic fixture with 16 scripts: the result says nothing about how the effect grows with registry size beyond the per-line driver; measure other sizes with a new fixture (new protocol revision).

## Known failure messages
| message | cause | fix |
|---|---|---|
| `no such entry` / `no such protocol` / `no fixture` | typo in `--supports` / `--protocol`, fixture folder missing | exact file names; checked before any run |
| `n=... < 3` | `--n` below 3 or runs missing in `runs.jsonl` | rerun with N >= 3 |
| `work dir not empty` | `--work` reused | use a new folder |
| `CLAUDE_BIN not set or not executable` | no claude binary found | `CLAUDE_BIN=$(command -v claude)` |
| `bwrap ... not found` / `pasta ... not found` | package missing, or not Linux | install bubblewrap and passt |
| `no login found` / `login ends before the runs could` | no token, or the access token is about to end | start `claude` once, or set `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`) |
| `no output from run ...` | the run ended without printing anything | run `claude -p "Reply only with: OK"` by hand once, then rerun |
| `instruction file above temp dir` | a `CLAUDE.md` in a parent of the temp folder would load in both arms | set `TMPDIR` to a folder without one above it |
| `claude exited ... in run ...` / `timeout after ...s in run ...` | login, update or network problem | run `claude -p "Reply only with: OK"` by hand once, then rerun |
| `run ... invalid` / `permission denial(s)` | the session errored or a tool call was refused | rerun; if it repeats, report it in the PR |
| `models differ` / `Claude Code versions differ` | update or model change mid-run | rerun all runs in one go |
| `control differs` / `prompt differs from tasks.json` | arms differ in more than the registry | do not edit the fixture or raw files; rerun |
| `variable not applied` | arm B lacks the registry or arm A has it | check the runner and fixture `registry/` files |
| `fixture changed` | fixture edited without updating fixture_sha256 here | revert, or update the hash in this file (new protocol_rev) |
| `WARN false reuse` | a fixture script was used on the control task | valid result; describe it in the PR |
| `WARN delta ... not clearly larger than spread` / `WARN delta is exactly 0` / `WARN reuse equal` | small or noisy effect | rerun with N = 6, then submit |

## Report
One file per runner call in `kb/measurements/<entry id>/<date>-<letter>.yaml`, schema in `kb/README.md`. Fixed values: `tool_version: claude-code <version>`, `metric: total_tokens_target_task`, `driver_metric: registry_lines`, `driver_unit: registry line`, `reuse_metric: matching_script_used`, `control_task_metric: total_tokens_control_task`, `control_metric: fixture_tree_and_prompt_hash`, `a_label: A no script registry`, `b_label: B SCRIPTS.md + pointer line in CLAUDE.md`, default `setup: synthetic fixture: <scripts> scripts, <lines> registry lines, 2 tasks (target, control)` (16 and 16 here). Lists are written as `[1, 2, 3]` (integers), in run order. Checks go to stderr (`FAIL ...`, `WARN ...`); the last line is `written <out>` on success. Keys beyond the checker's required ones: `driver_metric`, `driver_unit`, `a_driver`, `b_driver`, `a_spread`, `b_spread`, `reuse_metric`, `a_reuse`, `b_reuse`, `a_task_ok`, `b_task_ok`, `control_task_metric`, `a_control_task_tokens`, `b_control_task_tokens`, `a_false_reuse`, `b_false_reuse`, `control_sha256`, `fixture_sha256`, optional `note`.
