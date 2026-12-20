# Protocol: cache-break-ab
Measures how many prompt tokens Claude Code must process again when one thing changes between two rounds of a session: three forks of the same first round, two unchanged (A, A2) and one with the change (B).

## Fits entries
- `claude-code-cache-invalidators` (variable: the one setting that B changes in round 2)
  - scenario `model`: Sonnet 5.5 instead of the `--model` of round 1
  - scenario `effort`: effort high instead of low
  - scenario `builtin-tool`: one more built-in tool (Write)
  - scenario `mcp-search-on`, `mcp-search-off`: one more MCP server with one small tool, tool search on or off in all calls
- `cache-prefix-order` (variable: place of the one changed line; both arms change one line of the same length)
  - scenario `early-text`: in the system prompt instead of the last message, with `--system-prompt-snapshot off` in all calls
  - scenario `early-text-snapshot`: the same with the default `on`: Claude Code then resends the recorded system prompt of round 1
- `restrict-tools-keep-list-stable` (variable: the MCP server with one small tool is in round 1 of all calls; A keeps it in round 2, B starts round 2 without it. The message of round 2 forbids tools in both arms, so A shows "restrict, keep the list" and B "change the list")
  - scenario `remove-tool-search-off`, `remove-tool-search-on`: tool search off or on in all calls

Does not fit `effort-change-breaks-cache`: that entry is about the raw Claude API, Claude Code sends effort in its own way.

## What you need
- Linux with `bwrap` (package bubblewrap) and `pasta` (package passt), Python 3, Claude Code with a login (subscription or API key).
- Per scenario 4 short calls per repetition, about 40k prompt tokens each, mostly cache reads: with n = 3 on Haiku 5.5 about 1 to 3 minutes and 0.10 USD at list price; scenario `model` about 0.50 USD, because B makes Sonnet process the whole prompt. The runner has no cost limit.
- Network access. Agents in a sandbox: hand the *Run* command to the user.

## Prepare
Run everything from the repo root. The runner builds both arms from one table (`SCENARIOS` in `cache_break_run.py`); there are no files to prepare.
- Check (one variable), prints only what differs between A and B in round 2 (for the two `early-text` scenarios `system` and `tail`: the same two lines, swapped):
  ```bash
  python3 -I -c "import sys; sys.path.insert(0,'kb/tools'); import cache_break_run as c; a,b=(c.settings('<scenario>',k,'claude-haiku-5-5') for k in 'ab'); print({k:(a[k],b[k]) for k in a if a[k]!=b[k]})"
  ```
- Check (something to measure): none needed before the run. The report fails if the unchanged rounds do not read at least 95 % of their prompt from the cache.

## Run
`--work` must be a new or empty folder; it keeps the raw data.
```bash
python3 -I kb/tools/cache_break_run.py --supports <entry id> --scenario <scenario> --date <date> --work ~/ab-measure/cache-<scenario> --out ~/ab-measure/cache-<scenario>.yaml
```
Optional: `--n 6`; `--model <model id>` (model of round 1 and of A; default `claude-haiku-5-5`; for scenario `model` not `claude-sonnet-5-5`, B switches to it). The runner uses `claude` from PATH or env `CLAUDE_BIN`. For another scenario or a rerun use another `--work` and `--out`, e.g. `cache-<scenario>-n6`. Then [`MEASURE.md`](../../MEASURE.md) step 4 with the `--out` file.

## Scripts
- kb/tools/cache_break_run.py
- kb/tools/cache_break_report.py
- kb/tools/registry_ab_run.py

## Metric, control and checks
- Metric: `fresh_prompt_tokens_round2` = `cache_creation_input_tokens` + `input_tokens` of the one request of round 2, from the result event of Claude Code. These tokens were not read from the cache. `b_fresh_share_pct` is their share of the whole prompt.
- Driver: none; the size follows the length of the conversation (here about 40k tokens), so compare shares, not tokens, across setups.
- Control: all prompt tokens of round 2, equal in A and B within 1 %. An added or removed tool changes the prompt by its own text (about 70 to 300 tokens); round 1 is long enough to keep that below 1 %.
- Noise: A2 repeats A. The order of A and B alternates, A2 is always last and can also read what A wrote, so it may show 0 to 2 tokens.
- Fails on: n < 3; scenario and entry do not belong together; different Claude Code versions; a call that made more than one request, answered with another model, or whose tool list (including the tool of the MCP server) or MCP servers are not exactly those of the scenario; unchanged rounds with more than 5 % fresh tokens; unequal control.
- `b_kept_cache_runs`: runs in which B had less than 5 % fresh tokens, so the change kept the cache. This is a valid result, no rerun needed.
- Warns on: B kept the cache in some runs only; B rebuilt it, but the delta is not larger than twice the spread of the unchanged rounds. Then rerun with `--n 6`.
- Not checked: whether tool search is really on or off; the runner sets env `ENABLE_TOOL_SEARCH`.

## Known limits
- One change after one round, seconds apart. Cache expiry, compaction and fast mode are not measured.
- Round 1 is a resumed headless session (`--resume --fork-session`), not a running interactive one. Both send the recorded conversation again; a difference in an interactive session was not tested.
- The first about 3k tokens (tools, system prompt) are equal in all repetitions, so B can read them from the cache of an earlier run. B then shows about 3k tokens less than a full rebuild.
- `builtin-tool` and the MCP scenarios depend on how this Claude Code version announces new tools; repeat them after updates.
- Field names of the stream-json output are not documented as stable; if they change, the report stops with `raw data unreadable or incomplete`.

## Known failure messages
| message | cause | fix |
|---|---|---|
| `FAIL no login found` / `login ends before the runs could` | no login, or the access token ends soon | start `claude` once, or set `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`) |
| `FAIL ... not found: runs start only locked in` | `bwrap` or `pasta` missing | install bubblewrap and passt |
| `FAIL CLAUDE_BIN not set or not executable` | no `claude` in PATH | install Claude Code or set `CLAUDE_BIN` |
| `FAIL work dir not empty` | `--work` was used before | new `--work` folder |
| `FAIL scenario ... belongs to entry ...` | `--supports` does not fit | see *Fits entries* |
| `FAIL claude exited ... in call ...`, `unreadable output`, `no init or result event` | Claude Code stopped with an error; the message ends with its last output | fix the cause it names (login, usage limit), rerun with a new `--work` |
| `FAIL timeout after ...s in call ...` | slow network, login dialog | rerun with a new `--work`; more time: env `CACHEBREAK_TIMEOUT=600` |
| `FAIL ...: error or more than one request` | the API returned an error, or the model used a tool instead of answering (then turns > 1) | rerun with a new `--work` |
| `FAIL ...: MCP servers [('depot', ...)]` or `tool list ...` | the test server did not connect in time | rerun with a new `--work`; check that `/usr/bin/python3` exists |
| `FAIL ...: unchanged round 2 read too little from the cache` | cache miss or expiry, or this Claude Code version changes the prompt on resume | rerun once; if it stays, report it in the PR, there is nothing to compare |
| `FAIL control differs between arms` | the change adds more than 1 % prompt tokens (other model with another tokenizer, larger tool text) | no valid comparison with this model or version; report it in the PR |
