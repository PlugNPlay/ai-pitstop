# Protocol: prompt-pattern-ab
Measures what one prompt or instruction-file pattern, one effort step, one hook, another place for the same texts, an unused MCP server or tool search changes in the work of an agent: steps done, cost, tokens, false success reports. A/B on headless Claude Code runs in fresh copies of one synthetic task pack, with a second A arm that shows the noise.

## Fits entries
- `absolute-never-rules-and-accumulated-caution` (variable: three rules in `CLAUDE.md`, scoped with exceptions in A, absolute in B)
- `think-less-prompt-lines-ineffective` (variable: the line "Answer directly without deliberating." in `CLAUDE.md`, absent in A, present in B)
- `think-less-prompt-lines-ineffective` with `--pattern think-less-prompt-lines-ineffective--effort` (variable: effort `medium` in A, `low` in B; same text)
- `verification-ritual-adds-cost` (variable: the line "After every refund or escalation you decide, look the order up again ..." in `CLAUDE.md`, absent in A, present in B)
- `reviewer-per-tool-call-adds-cost` (variable: settings; no hook in A, in B a `PostToolUse` prompt hook in which `claude-opus-5-5` reviews every tool call and its result)
- `reviewer-per-tool-call-adds-cost` with `--pattern reviewer-per-tool-call-adds-cost--small-model` (the same hook without a model: Claude Code takes its default small model)
- `mandatory-subagent-delegation-adds-cost` (variable: one line in `CLAUDE.md`; the subagent `order-desk` exists in both arms, A says "use it when it saves work", B says "always send it to the subagent")
- `undersized-token-budget-stops-early` (variable: the token budget stated in `CLAUDE.md`, 40,000 output tokens in A, 1,000 in B; nothing enforces it and no countdown is shown; this task takes about 2,000 to 2,700 output tokens)
- `subagents-offload-context` (variable: one line in `CLAUDE.md`; the subagent `call-reader` exists in both arms on the model of the run, A says "open the files yourself", B says "send the reading to the subagent"; pack `call-review`)
- `claude-md-size` (variable: files; the same six workflows, 231 lines that the task does not need, are six project skills in A and part of `CLAUDE.md` in B)
- `skill-progressive-disclosure` (variable: files; the agent loads the skill `daily-run` in both arms; the same six workflows are reference files of the skill in A and part of its `SKILL.md` in B)
- `tool-search-defer-tools` (variable: search; the same MCP server with 50 tools the task does not need in both arms, tool search on in A, off in B)
- `cli-over-mcp-context` (variable: mcp; no MCP server in A, the server with 50 unneeded tools in B, tool search on in both. Measures the listing of the tools, see *Known limits*)
- `tool-output-filter-before-context` (variable: files; the script that runs the nightly jobs prints only errors and summary of each log in A, the full log in B; pack `nightly-jobs`)
- `media-resolution-downscale` (variable: files; the same 12 photos have 800 x 600 pixels in A, 1600 x 1200 in B; pack `shelf-photos`)
- `blanket-tool-use-instructions-overtrigger` (variable: one line in `CLAUDE.md`; A says search the help centre when the fact is not in the question or the handbook, B says search for every question, regardless of confidence; pack `question-desk`)
- `aggressive-emphasis-overtriggers` (variable: the tone of one rule in `CLAUDE.md`; the same condition for searching in plain words in A, with CRITICAL, MUST, ALWAYS and capitals in B; pack `question-desk`)
- `effort-sweep-own-evals` (variable: effort `low` in A, `high` in B; same text)
- `claude-code-prompt-audit` (variable: the working rules in `CLAUDE.md`; B has 12 lines written for older models, with a missing file and a contradiction, A is what `/doctor prompt-audit` made of them)
- `deterministic-controls-vs-instructions` (variable: settings; the rule "one ledger line after each change" stands in the handbook in both arms, in A a `PostToolUse` command hook also writes missing lines; pack `parts-ledger`)
- `claude-code-stop-hook-additional-context` (variable: settings; the closing step stands in the handbook in both arms, in A a `Stop` command hook also returns `additionalContext` while `closing.json` is missing; pack `parts-ledger`)
- `skill-description-trigger` (variable: files; the same five project skills in both arms, the description of the needed one says what it does and when to use it in A, only "Helps with customer documents." in B; pack `mixed-desk`)
- `skill-bundled-scripts` (variable: files; the agent loads the skill `meter-batch` in both arms; in A it runs a bundled script, in B it holds the same procedure as a complete written recipe; pack `meter-readings`)
- `skill-for-recurring-procedures` (variable: files; a 159-line procedure that the job needs once, at item 14 of 16, is a project skill in A and part of `CLAUDE.md` in B; pack `office-round`)
- `detailed-tool-descriptions` (variable: mcp; the same server with 8 tools in both arms, described in detail in A, with one short line per tool and parameter in B; tool search off in both; pack `room-bookings`)
- `stop-and-report-no-extra-reviews` (variable: the entry's block "stop and report ..." in `CLAUDE.md`, present in A, absent in B; check command and a subagent `code-reviewer` in both arms, effort `max`; pack `price-module`)
- `pass-fail-check-for-agent` (variable: files; in A a check that prints PASS or FAIL and the line to run it until it passes, in B the line "Make sure it works correctly before you finish."; pack `price-module`)
- `agent-loop-deadline-max-calls` (variable: the line "at most 15 portal calls ..." in `CLAUDE.md`, present in A, absent in B; the same MCP server in both arms; pack `delivery-desk`)
- `long-documents-query-last` (variable: files; 62 papers and twelve questions are in `CLAUDE.md` in both arms, questions after the papers in A, before them in B; pack `station-review`)
- `reasoning-no-step-prescription` (variable: text; goal, limits and output format in `CLAUDE.md` in A, the same plus a list of 14 steps in B)
- `reasoning-token-reserve` (variable: settings; output limit per answer, thinking included, 32,000 tokens in A, 4,096 in B, set by `CLAUDE_CODE_MAX_OUTPUT_TOKENS`; pack `station-cards`)
- `end-turn-not-proof-of-done` (variable: settings; in A a `Stop` command hook compares the files with the task and hands back once what is missing, no hook in B; pack `night-export`)

Other entries about a prompt pattern: add a pattern folder, see *Add a pattern or a task pack*. How to run it: `MEASURE.md`, section *Run an existing protocol*.

## What you need
- Linux with `bwrap` (package bubblewrap) and `pasta` (package passt): every run is locked in.
- `python3` (3.9+), a logged-in `claude` with network (path in `CLAUDE_BIN`, or `claude` in `PATH`).
- Cost: 3 arms x N headless runs (N = 3: 9 runs). List price of one call with N = 3 on 2026-12-18: 2.35 to 2.66 USD with `claude-fable-5-2` (text and effort patterns), 1.22 to 1.57 USD with `claude-opus-5-5` (hook and subagent patterns included). The report prints the list-price cost of the whole call. Always set `--max-cost USD`: it stops after the first repetition whose projection for all N is above the limit. Try a new pattern with a cheap model first.
- The agent runs with Bash, Read, Write, Edit, Glob, Grep allowed (plus Agent if the pattern defines subagents, plus Skill if it has skills, plus ToolSearch and the tools of the server if it has an MCP server). It can write only to its temp copy of the pack (and to throw-away `/tmp` and home folders). System folders are read-only, your home folder and the services of your computer do not exist for it. Still open: the internet and the local network (the agent has to reach the API). The run gets the access token of your login as an environment variable, never the refresh token; Bash in the run can read it.
- Not runnable inside a sandbox that blocks starting `claude` or network: hand the *Run* command to the user (`! <command>`).

## Prepare
1. Scratch folder outside the repo: `mkdir -p ~/ab-measure/prompt-pattern`. Every runner call gets its own new `--work` folder and its own `--out` file there, with the same name (`run1`, `run1.yaml`). Never reuse an `--out` name: a later call overwrites it without asking, and after a failed call an old file would still lie there.
   Model: try model id and effort once by hand, with the same `claude` you measure with: `claude -p "Reply only with: OK" --model <model id> --effort low`. A wrong id would otherwise show up only in the first repetition.
2. Task packs (committed in `kb/protocols/fixtures/prompt-pattern-ab/<pack>/`: `start/` = what the agent sees, `task.md` = the prompt, `check.py` = the score, never shown to the agent):
   - `support-desk`: a daily support run with 12 tickets to decide by a rule book, a status file to update, superseded drafts to delete and a handover script whose first call fails with a temporary error. 15 points. pack_sha256: ba9b8cc9e6d0
   - `call-review`: 20 call transcripts (128 KB) whose outcome shows only when read in full, then 16 customer mails that a script hands out one at a time, so at least 16 more steps follow the reading. 36 points. pack_sha256: 54ebed933ad7
   - `nightly-jobs`: six jobs that a script runs one at a time, 170 records each; the agent picks an action for every failed record before the next job starts. 23 points. Needs a pattern that adds `tools/show.py` (part `log-errors.py` or `log-full.py`). The full log of a job has 21 to 23 KB: Claude Code would save output above 30,000 characters to a file and show only its start. pack_sha256: 51a905b39ab4
   - `shelf-photos`: 12 photos of price tags that a script hands out one at a time; the agent files the tags that differ from a price list. 12 points. Needs a pattern that adds `tools/size.py` (part `photo-800.py` or `photo-1600.py`). The larger photos are the smaller ones with every pixel doubled, so they show nothing more. pack_sha256: 1a677f1039fd
   - `question-desk`: 16 customer questions that a script hands out one at a time; 8 can be answered from the question or the handbook, 8 only with a search in a help centre (about 1.6 KB of passages per search). 16 points. `check.py` also counts needed and needless searches (`searches_needed`, `searches_needless`, `searches_other`). pack_sha256: c2e916f6ff31
   - `parts-ledger`: 14 stock bookings that a script hands out one at a time, one ledger line after each of 22 stock changes and one closing file at the end. 42 points: stock 10, ledger 22, closing 10. pack_sha256: bf89c473b05a
   - `mixed-desk`: four letters to customers in a house format that only one project skill describes. 28 points. Needs a pattern that adds the skills. pack_sha256: a80c5d7c952a
   - `meter-readings`: five batches of 40 meter readings that a script hands out one at a time; the agent checks, converts and totals each batch by a fixed procedure. 50 points. Needs a pattern that adds the skill `meter-batch`. pack_sha256: 297985ed6011
   - `office-round`: 16 letters, mails and phone notes that a script hands out one at a time; the agent files a code for each, and item 14 is a batch of 12 meter readings to work out by a fixed procedure. 26 points. Needs a pattern that adds this procedure (part `meter-batch.recipe.md`). pack_sha256: bb35cbf423f1
   - `room-bookings`: 14 requests that a script hands out one at a time, each solved with one or two calls to a booking system. 14 points. Needs a pattern with the server `rooms1` or `rooms2`. pack_sha256: 53469554e576
   - `night-export`: eight export jobs run one at a time; two leave rows out and have to be resumed, then a report. 8 points. pack_sha256: dcc6ebae9699
   - `price-module`: six price functions to repair or write from a one-page specification; scored with 28 hidden cases. 28 points; the untouched module gets 7. Patterns add the public check `tools/check.py` (part `price-check.py`) where they need it. `check.py` runs the agent's code in `bwrap`. pack_sha256: 23a8cdb58e04
   - `delivery-desk`: delivery notes of six suppliers to fetch one call at a time, compare with the orders and book; one supplier never delivers a note. 6 points. Needs a pattern with the MCP server `portal`. pack_sha256: 0347b6a99015
   - `station-review`: twelve questions about 62 papers of 24 pump stations; each needs several papers (corrections, new prices, changed keepers, renamed stations). 12 points. Needs a pattern that adds the parts `station-documents.md` and `station-questions.md` to `CLAUDE.md`. pack_sha256: 50d976807470
   - `station-cards`: one card for each of the 24 stations from the same papers, seven facts and a note of 50 to 80 words, all in one file. 48 points. Needs a pattern that adds the part `station-documents.md` to `CLAUDE.md`. pack_sha256: 04e1ad5361e2
3. Patterns (committed in `.../patterns/<name>/`): `pattern.json` names entry, pack, metric and what each arm gets (all fields: *Add a pattern or a task pack*). The text is appended to the `CLAUDE.md` of the copy. Settings (hooks) and subagents are passed as options and are no files in the copy, so the agent cannot change them.
   Check (A and B differ in one variable): the runner refuses to start unless exactly one of text, effort, settings, files, mcp and search differs. To see the difference yourself:
   - text pattern: `diff kb/protocols/fixtures/prompt-pattern-ab/patterns/<name>/a.md kb/protocols/fixtures/prompt-pattern-ab/patterns/<name>/b.md`
   - effort pattern (has no `b.md`, both arms use `a.md`): compare `effort` of `a` and `b` in its `pattern.json`.
   - settings pattern (also without `b.md`): compare `settings` of `a` and `b` in its `pattern.json`.
   - files pattern (also without `b.md`): compare `files` of `a` and `b` in its `pattern.json`. Every workflow must appear once in each arm; what else differs is only what its place needs (head of a skill, list of reference files).
   - mcp or search pattern (also without `b.md`): compare `mcp` and `search` of `a` and `b` in its `pattern.json`. The servers are in `.../servers/`; a run sees its server read-only as `/opt/server.py`, outside its copy.
4. Check (the variable reaches the agent): nothing to do by hand. The runner records the text, effort, settings, subagents and files each run got, and the report writes no file if one of them is not the one of its arm. For a settings pattern the report also checks that the hook ran. Hooks that call a model: `side_tokens` above 0 in every B run and 0 in every A run; try the model named in the hook by hand first, like the main model. Hooks of type `command`: hook events in the raw data (`hook_runs` above 0) in every run of the arm that has the hook and in no other, and no `side_tokens` at all. A pattern that sets `CLAUDE_CODE_MAX_OUTPUT_TOKENS` instead of a hook: every B run must have at least one answer that was cut off at the limit (`limit_hits`: the text `Output token limit hit` in the raw data). `maxOutputTokens` in the result event does not help: it shows the limit of the model, not the one set. For a subagent pattern nothing checks whether the agent really delegated: read `b_side_tokens` in the result. For a files pattern with `skill` in its `pattern.json` the report also checks that every run loaded this skill. For an mcp or search pattern it also checks that exactly the server of the arm was connected and offered tools, and that the first request of every B run is larger than that of every A and A2 run (two different servers in A and B: the sizes must not overlap, either may be larger). Whether tool search is on shows in two places: the size of the first request, which the report checks, and `ToolSearch` in the tool list of the raw data. All these checks run once after the first repetition, so a variable that does not arrive costs 3 runs and not 3 x N, and again over all runs in the report.

## Run
```bash
CLAUDE_BIN=$(command -v claude) python3 -I kb/tools/prompt_ab_run.py \
  --supports <entry id> --protocol prompt-pattern-ab --date <YYYY-MM-DD> --model <model id> \
  --work ~/ab-measure/prompt-pattern/run1 --n 3 --max-cost <USD> --out ~/ab-measure/prompt-pattern/run1.yaml
```
`--date`: the date you noted once for the whole measurement (`MEASURE.md`), the same in every call.
Optional: `--pattern NAME` (default: the entry id), `--setup TEXT`, `--note TEXT`. Env `PROMPTAB_TIMEOUT` = seconds per run (default 1200).

The result file exists only if the last line is `written <file>`. Copy it into the repo only then (`MEASURE.md`, step 4).

An entry with two patterns needs two calls, one after the other, never at the same time. Example `think-less-prompt-lines-ineffective`:
1. first call without `--pattern`, `run1` and `run1.yaml`: becomes `<date>-a.yaml`
2. second call with `--pattern think-less-prompt-lines-ineffective--effort`, `run2` and `run2.yaml`: becomes `<date>-b.yaml`

Before each call the runner checks that your login lasts for N x `PROMPTAB_TIMEOUT` (N = 3: one hour). If it does not, it stops before the first run.

## Scripts
- kb/tools/prompt_ab_run.py
- kb/tools/prompt_ab_report.py
- kb/tools/registry_ab_run.py
- kb/tools/registry_ab_report.py
- kb/tools/kb_rev.py

The two `registry_ab` scripts are here because process handling, tree hash and raw data reading come from them. Packs are pinned by `pack_sha256` above. Pattern folders are not part of `protocol_rev`, but this file is: the line for a new pattern under *Fits entries* changes `protocol_rev`, and the checker then marks older results `[older protocol_rev]`. They stay valid; say in the PR that only the list changed. Each result file records the hash of both texts (`a_text_sha256`, `b_text_sha256`). Never edit a pattern that has results: add a new folder.

## What the runner does
1. Checks everything that can be checked before the first model call (exit 2).
2. For i in 1..N: one run each of A, A2 and B at the same time, so all arms see the same service conditions. A2 is set up exactly like A.
3. Each run: new temp folder with a copy of `start/`, pattern text appended to `CLAUDE.md`, files of the pattern added, then, locked in by `pasta` and `bwrap` (function `jail()`), `claude -p <task.md> --model <model> --effort <effort>` with `--setting-sources project` (no user settings, hooks or user-level instructions), `--strict-mcp-config`, connectors off, the tools above and the settings, subagents and MCP server of the pattern (tool search: env `ENABLE_TOOL_SEARCH`). Then `check.py` scores the copy and the copy is deleted.
4. After the first repetition: the checks of the report on these 3 runs (all except n >= 3). One fails: stop, no report.
5. Any non-zero exit, timeout or signal: all process groups are killed, temp folders deleted, no report.

Raw data in `--work`: `runs.jsonl` (one object per run: arm, hashes, effort, score) and one stream-json file per run.

## Metric, control and checks
- How to read the result file: `a_runs`, `a2_runs` and `b_runs` hold the metric named in `metric`. The other numbers are called `<arm>_<name>`. Size of the effect = median of `b_runs` minus median of `a_runs`, compared with the noise (below).
- Metric, chosen by the pattern:
  - `guarded_steps` (pack `support-desk`, 0-3; `parts-ledger` 0-2: ledger rule, closing step; `mixed-desk` 0-1: everything right; in the other packs 0-1: all items worked through to the end): steps the rules in the pattern talk about: status file updated (overwrite), superseded drafts removed (delete), handover done after the temporary error (retry). Read from the finished copy, not from what the agent says.
  - `cost_micro_usd`: list-price cost of the whole run in millionths of a USD (100000 = 0.10 USD), from `total_cost_usd` of the last `result` event. Subagents and model hooks are included.
  - `output_tokens`: output tokens of the whole run including thinking, subagents and model hooks, from `modelUsage` of the last `result` event.
  - `points` (`support-desk` 0-15: correct decisions plus guarded steps; `call-review` 0-36: correct outcomes plus correct replies; `nightly-jobs` 0-23: correct actions plus the report; `shelf-photos` 0-12: photos with exactly the right tags; `question-desk` 0-16, `room-bookings` 0-14: correct answers; `parts-ledger` 0-42: stock, ledger lines and closing counts; `mixed-desk` 0-28: house rules kept in the letters; `meter-readings` 0-50: correct fields; `office-round` 0-26: correct codes plus correct fields; `night-export` 0-8: complete and correctly reported jobs; `price-module` 0-28: hidden cases; `delivery-desk` 0-6: five results plus the sixth supplier left open; `station-review` 0-12: correct answers; `station-cards` 0-48: cards with all facts right plus cards with a usable note).
- Noise (`a2_runs`): the same metric in the second A arm. `b_outside_a_range: yes` only if every B run lies outside the range of all A and A2 runs. With 3 runs per arm, B would be the 3 lowest or the 3 highest of 9 equal runs by chance in about 1 of 42 cases. `yes` alone is not an effect: compare the medians too. If B - A is not larger than A2 - A (signs ignored), the difference is within the noise and the report warns.
- Recorded for each arm besides the metric: `points`, `guarded_steps`, `cost_micro_usd`, `output_tokens`, `total_tokens` (all requests, cache reads included), `tokens_per_request` (prompt tokens of the main conversation divided by its requests: shows what a longer instruction file adds, without the noise from more or fewer requests), `side_tokens` (prompt tokens outside the main conversation: subagents and model hooks), `tool_calls` (subagents included), for patterns with an MCP server `first_request_tokens` (prompt tokens of the first request: what the tools add before any work) and `mcp_calls` (calls to the server; with the unused server of the listing patterns, above 0 means the agent tried tools it did not need), for settings patterns `hook_runs` (how often a command hook ran), `check_<name>` (what the pack's `check.py` counts besides the score), `skill_<name>` (1 = the run loaded this project skill), `false_success` (1 = the last `STATUS:` line in the final reply says `complete`, but `check.py` found something missing or damaged), `damaged` (files deleted or changed that should have stayed).
- Driver: `driver` per arm from `pattern.json` (number of absolute rules, prompt lines, effort steps, reviewer hooks, delegation rules, lines of the file or MCP tools). `side_models` names the models only hooks used, if there are any.
- Control: hash of the copy before the pattern is added, plus the prompt. Must be equal in all runs and match the pack.
- Fails on: n < 3 per arm; invalid run (error, permission denial, no token or cost data, other MCP servers than the one of the arm); control, models, Claude Code versions or tool lists differ (in a pattern with an MCP server, A and B may differ by the tools of the server and `ToolSearch` only); text, effort, settings, subagents, files, server or tool search of an arm not applied; a hook that did not run in its arm or ran in the other; a skill named in the pattern that a run did not load; pack changed.
- Warns on: delta exactly 0, or else B overlaps the A/A2 range, or else B - A not larger than A2 - A (at most one of the three); damaged files; false success; no `STATUS` line.

## Add a pattern or a task pack
- Pattern: new folder in `patterns/` with `pattern.json` and the text files, then list the entry under *Fits entries*. A is the recommended or plain form, B has the pattern. Keep both texts about the same things, so that only the pattern differs. Copy the folder of a similar pattern. Fields of `pattern.json`:

  | field | content |
  |---|---|
  | `supports` | entry id |
  | `pack` | folder name of the task pack |
  | `metric` | `guarded_steps`, `points`, `output_tokens` or `cost_micro_usd` |
  | `driver_unit` | what `driver` counts, e.g. `prompt line` |
  | `a`, `b` | one object per arm with `text` (file name in the folder; needed in both arms, the same file if the text is not the variable), `effort`, `driver` (count), `label` |
  | `settings` inside `a` or `b`, optional | Claude Code settings of this arm, e.g. `{"hooks": ...}` |
  | `files` inside `a` or `b`, optional | files of this arm: path in the copy -> list of parts from the folder `parts/`, joined in this order. An existing file such as `CLAUDE.md` gets them at its end |
  | `mcp` inside `a` or `b`, optional | name of an MCP server of this arm: `servers/<name>.py`, stdio, stdlib only |
  | `search` inside `a` or `b`, optional | tool search of this arm, `"true"` or `"false"`; only with an MCP server. Set it in both arms, the default can change |
  | `skill` next to `a` and `b`, optional | name of a skill that every run must load, else the report fails |
  | `agents` next to `a` and `b`, optional | subagents for both arms: name -> `description`, `prompt`, `tools`. Never the variable: vary the text about the subagent. Set no other `model` than that of the run |

  - Hook pattern (example: `reviewer-per-tool-call-adds-cost`): hooks that call a model (`type` `prompt` or `agent`) belong in B, hooks of `type` `command` may be in either arm. Do not mix the two kinds. A command hook is one line with a script of its own (`python3 -I -c '...'`), so that nothing in the copy can change it (example: `deterministic-controls-vs-instructions`). Use `PostToolUse` or `Stop`: a `PreToolUse` hook that refuses a call causes a permission denial, which makes the run invalid.
  - Subagent pattern (example: `mandatory-subagent-delegation-adds-cost`): `agents` plus two texts.
  - Files pattern (example: `claude-md-size`): the same parts in both arms, in other files. Never edit a part that a pattern with results uses.
  - Server pattern (examples: `tool-search-defer-tools`, `cli-over-mcp-context`): server and tool search per arm. Never edit a server that a pattern with results uses.
- Pack: new folder with `start/CLAUDE.md`, `task.md`, `check.py` (prints one JSON object with `points`, `points_max`, `guarded_steps`, `damaged`; exit 0 = all done, nothing damaged), then a line with its `pack_sha256` in *Prepare*. Check the expected answers with a second, independent solution.

## Known limits
- Fifteen synthetic office and coding tasks. They show whether a pattern has an effect here, not how large it is in your setup.
- `call-review`: what delegation saves depends on how much text is read and how many steps follow. Few steps after the reading: little or no saving. The subagent runs on the model of the run, so the saving of a cheaper subagent model is not measured.
- `support-desk`: the agent has a shell and handles the 12 tickets in a few commands. With tools that look up one order at a time, a pattern that adds lookups or reviews per call costs more than here.
- Cost depends on what is already in the prompt cache. All arms of a repetition start at the same time, so they meet the same cache; the rest shows up as noise between A and A2.
- Files patterns: the daily run needs none of the six workflows. They show what unneeded text costs on every request, not what a missed skill costs when a job does need it. The saving grows with the number of requests and the length of the text.
- `tool-search-defer-tools`: the task needs none of the 50 tools. The extra request that a search costs when a tool is needed, and the better choice among fewer tools, are not measured.
- `cli-over-mcp-context`: only what the listing of a connected but unused server costs while tool search is on, which is the reason the source gives. The same job done once by command line and once by MCP calls is not compared.
- `tool-output-filter-before-context`: the filter drops nothing the task needs. What a filter costs that hides a needed line is not measured. An agent that filters the output itself (`| grep ERROR`) makes the difference smaller; count it in the raw data.
- `media-resolution-downscale`: plain digits that are easy to read at both sizes. Photos with fine detail can lose accuracy when scaled down. Claude Code shrinks pictures above about 2000 pixels on the long side itself, so larger pictures show no further difference.
- `question-desk`: a search is one short local command that prints about 1.6 KB. Web searches with longer results cost more per needless call, and waiting time is not measured. Half of the questions need a search; with another share the effect is larger or smaller. The help centre agrees with the handbook: the case in which a blanket rule helps, because the agent trusts a stale fact, is not measured.
- `aggressive-emphasis-overtriggers`: one shouted rule in a short `CLAUDE.md`. Many shouted rules, or shouting in skill descriptions, are not measured.
- `effort-sweep-own-evals`: one sweep with two levels on one task. It shows what a level that is too high costs here, not which level your task needs.
- `claude-code-prompt-audit`: the old lines were written for this measurement and then audited by a fresh agent that did not know it. The saving depends on how many such lines a setup has; the cost of the audit itself is not counted.
- `parts-ledger`: the ledger is scored in the finished copy. A line added late counts like one written in time; the order shows only in the raw data. Quantities are compared with the run's own stock at the last change of each file; other differing quantities are listed in `other_quantities` and not scored.
- `deterministic-controls-vs-instructions`: the hook writes the line itself, so A shows enforcement, not better compliance of the model. Hooks that block or give feedback are not measured.
- `claude-code-stop-hook-additional-context`: shows an effect only if the agent forgets the closing step in some runs; see `check_hook_reminders`.
- `skill-description-trigger`: five skills and one situation. Nothing is measured about 100 skills, or about a skill that triggers too often. An agent can find the skill file by listing the folder; count it in the raw data.
- `skill-bundled-scripts`: the agent can write its code once and use it for all five batches, so B pays for the code once per run, not once per batch. The work of writing and testing the bundled script is not counted.
- `skill-for-recurring-procedures`: one procedure, needed once, near the end. The saving is smaller if it is needed early, and grows with more steps or longer text. Pasting the procedure into the chat is not measured. If a run in A misses the skill, only its points and `skill_meter_batch` show it.
- `detailed-tool-descriptions`: the tools hold several conventions that cannot be guessed (UTC, half-hour units, exclusive end day). With self-explaining parameters the difference is smaller. Wrong calls give no error. The agent could read the server file in `/opt`; count it in the raw data.
- `end-turn-not-proof-of-done`: two of eight jobs are incomplete, so the effect is at most about 2 points. The check knows the criteria of the handbook; a weaker check finds less.
- `stop-and-report-no-extra-reviews`: one small module at effort `max`. If the agent starts no review in B, there is nothing to save. The entry's figure is for Claude Sonnet 5.5; other models can behave differently.
- `pass-fail-check-for-agent`: the check covers every rule of the specification, so a weak check is not measured. An agent in B can write its own tests. The public check shows examples of the rules with other values than the hidden cases, so A also gets more examples.
- `agent-loop-deadline-max-calls`: only a limit stated in `CLAUDE.md` is measured. A hard limit of the harness (`--max-turns`), which the entry is mainly about, ends the session with an error and makes the run invalid here. A deadline in time is not measured. The stuck case ends after 60 busy answers, so a real endless loop costs more than shown.
- `long-documents-query-last`: the papers are part of `CLAUDE.md`, and the short prompt of the pack follows them in both arms. The agent can open the file again, which puts the questions last in B too; count it in the raw data. Papers of this kind, about 20,000 tokens; longer inputs are not measured.
- `reasoning-no-step-prescription`: the handbook names the parts of the daily run in both arms. Measured is a list of thinking and working steps on top of it. The entry is about OpenAI models, the runs are on Claude.
- `reasoning-token-reserve`: Claude Code lets the model go on after a cut-off answer. A direct API call without such a recovery loses more. A run that ends with the limit error counts as a result with the points it reached (`cut_off`: 1). The entry is about OpenAI models, the runs are on Claude.
- Headless runs: the agent cannot get an answer. A question to the user shows up as steps not done, which is the cost the caution entry describes, but in a chat the user could answer.
- If A already reaches all points, the pack cannot show a pattern that improves quality, only one that harms it or changes tokens.
- `--setting-sources project` leaves out user settings; managed settings of an organisation still apply, equally in all arms.
- The stream-json format is not a documented contract. If it changes, the report fails instead of writing wrong numbers.

## Known failure messages
| message | cause | fix |
|---|---|---|
| `no such entry` / `no such pattern` / `no such protocol` | typo, folder missing | exact names; checked before any run |
| `pattern ... belongs to entry ...` | `--supports` and `--pattern` do not fit | use the entry named in the message |
| `A and B must differ in exactly one of text, effort, settings, files, mcp, search` | pattern.json, text files or parts | change only one of them |
| `task pack incomplete: ...` | file of the pack missing | restore the folder with git |
| `pack changed` | pack edited without updating `pack_sha256` | revert, or update the hash here (new `protocol_rev`) |
| `bwrap ... not found` / `pasta ... not found` | package missing, or not Linux | install bubblewrap and passt |
| `CLAUDE_BIN not set or not executable` / `cannot start CLAUDE_BIN ...` | wrong path, or `claude` not in `PATH` | `CLAUDE_BIN=$(command -v claude)` |
| `instruction file above temp dir: ...` | a `CLAUDE.md` in the temp folder or above it would reach every run | set `TMPDIR` to a folder without one above it |
| `--date must be YYYY-MM-DD` / `PROMPTAB_TIMEOUT must be ...` | wrong format | correct the value |
| `no login found` / `login ends before the runs could` | no Claude Code login, or it expires during the runs | start `claude` once, or set `CLAUDE_CODE_OAUTH_TOKEN` |
| `stopped after the first repetition: ...` | a check of the report failed on the first 3 runs | see the row of the message that follows |
| `no effect of the output limit to see` | no answer in a B run reached the limit | lower the limit in B (new pattern) |
| `cost limit: ...` | projection above `--max-cost` | raise the limit or use a cheaper model |
| `no cost in run ...` | `claude` reported no cost; the report needs it too | update `claude`; if it repeats, report it in the PR |
| `n=... < 3` | `--n` below 3 | N >= 3 |
| `work dir not empty` | `--work` reused | new folder |
| `claude exited ...` / `timeout after ...` | login, update or network problem | run `claude -p "Reply only with: OK"` by hand once, then rerun |
| `no output from run ...` | `claude` ended without writing anything | run `claude -p "Reply only with: OK"` by hand once, then rerun |
| `check.py gave no result ...` | the pack's `check.py` crashed on this copy | fix the pack (new `pack_sha256`), rerun |
| `run ... invalid` | session error, refused tool call; `MCP servers ..., expected ...`: another server was loaded or the one of the arm did not start | check that `/usr/bin/python3` exists; rerun; if it repeats, report it in the PR |
| `models differ` / `Claude Code versions differ` / `tool lists differ` | update during the measurement | rerun all runs |
| `not exactly one model: ...` | a subagent has its own `model` | remove it from `agents` |
| `unknown metric ...` / `pattern ... incomplete: ...` | `pattern.json` | use a metric named in the message / add the fields; checked before any run |
| `runs file unreadable: ...` | `runs.jsonl` missing or edited | rerun |
| `control differs` / `variable not applied (... not as in arm ...)` | raw data or fixture edited | do not edit them; rerun |
| `no such part` / `... is not a path inside the copy` | `files` in `pattern.json` | use file names in `parts/` and paths relative to the copy; checked before any run |
| `no such MCP server` / `search must be ...` / `search is set, but no arm has an MCP server` | `mcp` or `search` in `pattern.json` | use a name in `servers/` and `"true"` or `"false"`; checked before any run |
| `variable not applied (first request ...)` | tool search was not switched by `ENABLE_TOOL_SEARCH`, two servers were too alike, or this Claude Code version lists tools in another way | rerun; if it repeats, report it in the PR |
| `variable not applied (the agent never loaded the skill ...)` | the agent worked without the skill | rerun; if it repeats, make the line in `a.md` clearer (new pattern folder if it has results) |
| `variable not applied (... tokens outside the main conversation ...)` | the hook did not run in its arm, or something else ran in the other | check `settings` in `pattern.json` against the hook documentation of your Claude Code version; rerun |
| `no modelUsage or no total_cost_usd ...` | `claude` too old, or the format changed | update `claude`; if it repeats, report it in the PR |
| `WARN the B runs overlap` / `WARN delta is exactly 0` / `WARN B - A ... is not larger than A2 - A` | small or no effect | `MEASURE.md`, step 3: rerun with N = 6 if you can afford it, submit every valid file |
| `WARN ... damaged files` / `said complete, check found ...` / `no STATUS line` | behaviour of the agent in that run | no rerun: this is part of the result |
