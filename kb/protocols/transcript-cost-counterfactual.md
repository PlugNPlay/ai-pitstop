# Protocol: transcript-cost-counterfactual
Reprices the requests of real Claude Code sessions under one changed setting (a *scenario*) and compares the API list-price cost per session. It is a counterfactual over existing transcripts, not an A/B of live runs: the work itself is assumed unchanged.

## Fits entries
One run measures one scenario for one entry.

| entry | scenario | A | B (the one variable) |
|---|---|---|---|
| `claude-code-cache-ttl-config`, `cache-write-multiplier-1h` | `ttl-5m` | all cache writes at 1 hour | all cache writes at 5 minutes |
| `cache-write-multiplier-5m` | `cache-5m` | no prompt caching | 5-minute prompt caching |
| `claude-code-auto-compact-window` | `window-200k` | session as run | compaction once a prompt exceeds 200k tokens |
| `claude-code-long-context` | `clear-100k` | session as run | fresh start once a prompt exceeds 100k tokens |
| `model-haiku-5-5` | `haiku-band` | Haiku 5.5 price by prompt length | lower Haiku 5.5 price band for all requests |

## What you need
- `python3` (3.9+). No network, no `claude` login, no cost; seconds of CPU.
- Claude Code transcripts (the projects folder under the Claude config folder; `~/.claude/projects` by default), read-only. The raw JSON and the result hold no prompt text, paths or names (session ids are hashes).
- A price table you write; see *Prepare*.

## Prepare
1. `mkdir -p ~/ab-measure/transcript`
2. `~/ab-measure/transcript/prices.json`, from the provider's public price page, $ per million tokens: `in` input, `cw5` / `cw1h` cache write 5 min / 1 h, `cr` cache read, `out` output. A key `<model>>N` holds the rates of prompts over N tokens:
   ```json
   {"_source": "<price page URL>", "_date": "YYYY-MM-DD",
    "<model id>": {"in": 0.0, "cw5": 0.0, "cw1h": 0.0, "cr": 0.0, "out": 0.0},
    "<model id>>100000": {"in": 0.0, "cw5": 0.0, "cw1h": 0.0, "cr": 0.0, "out": 0.0}}
   ```
   `haiku-band` needs both Haiku 5.5 keys. Check: `python3 -I -c "import json,os;print(sorted(json.load(open(os.path.expanduser('~/ab-measure/transcript/prices.json')))))"` lists every model you use.
3. Choose the window: `--since` inclusive, `--until` exclusive, both UTC. Use 30 days that end before today, so a rerun gives the same numbers.
4. Something to measure? `run` prints the number of sessions; `report` fails if fewer than 3 show the effect.

A and B differ in one variable by construction: both are computed from the same request list; only the scenario's rule changes.

## Run
Step 1, reprice (replace `<scenario>`):
```bash
python3 -I kb/tools/transcript_cost.py run --root ~/.claude/projects --prices ~/ab-measure/transcript/prices.json \
  --since <YYYY-MM-DD> --until <YYYY-MM-DD> --scenario <scenario> --out ~/ab-measure/transcript/<scenario>.json
```
Only `clear-100k`: add `--reread <N>`, the tokens read again after each fresh start (default 0 = upper bound of the saving). Run it at 0, 10000 and 20000; the result depends on it.
Check: exit 0, last line `written ...: <N> sessions`.

Step 2, checks and result file:
```bash
python3 -I kb/tools/transcript_cost.py report --raw ~/ab-measure/transcript/<scenario>.json --supports <entry id> \
  --protocol transcript-cost-counterfactual --date $(date +%F) --out ~/ab-measure/measurement.yaml
```
Optional `--setup TEXT`, `--note TEXT`. Check: exit 0, last line `written ...`, no `FAIL` line. Then steps 4 and 5 of *Run an existing protocol* in `MEASURE.md`.

## Scripts
- kb/tools/transcript_cost.py
- kb/tools/model_pick_run.py
- kb/tools/kb_rev.py

## Metric, control and checks
- Metric `api_cost_microusd_per_session`: sum over the session's requests of tokens x list price. A session is one transcript file, subagent files included. Each message id counts once across all files.
- `a_runs` / `b_runs` hold the sessions that can show the effect: more than one request (`ttl-5m`, `cache-5m`), or at least one prompt over the scenario's limit (the others). `savings_used_pct` is the saving in those sessions, `savings_all_pct` in all sessions of the run. Read `savings_all_pct` for "what would this setting do for the whole setup"; for `haiku-band` "all" means all Haiku sessions only.
- Compare these percentages, not the checker's median per session: cost is concentrated in few long sessions.
- Rules per scenario:
  - `ttl-5m`: cache writes keep their tokens and change price; a pause over 300 s since the model's previous request makes everything read from the cache a new write.
  - `cache-5m`: A prices every prompt token as plain input; B is the 5-minute arm of `ttl-5m`.
  - `window-200k`: one compaction request (reads the whole prompt, writes 5000 tokens), then the session goes on at its first prompt size plus 5000 tokens.
  - `clear-100k`: the session goes on at its first prompt size plus `--reread` tokens, all of it written to the 1-hour cache.
  - `window-200k`, `clear-100k`: a session whose first prompt is over half the limit stays as run; a real drop of the prompt below 60 % of the previous one (compaction, rewind) resets the rule.
  - `haiku-band`: only the price changes; the saving of actually shorter prompts is not included.
- Driver `driver_total`: cache reads lost (`ttl-5m`), cache reads (`cache-5m`), tokens over the limit (`window-200k`, `clear-100k`), requests over 100k (`haiku-band`).
- Control: tokens per session, or requests per session without the added compaction (`window-200k`, `clear-100k`); must be equal in A and B.
- Fails on: fewer than 3 sessions with an effect; control different in any session; more than 5 % of requests without a price; unknown entry or protocol; empty window; unreadable input.
- Warns on: effect exactly 0.

## Known limits
- The saving is arithmetic, not behaviour: forgetting after a restart, retries and quality changes are not included.
- List prices. Subscription users pay no per-token price, and plan limits may weigh tokens differently.
- Request times are response times; a pause close to 300 s can fall on the wrong side. Only the first request of a session can see another session's cache.
- A setup that already applies the setting shows a small effect (example: sessions that are always restarted at 200k show almost nothing for `window-200k`). Say so in `--note`; such a result does not refute the entry.
- The transcript format is not a documented contract; unreadable lines are counted in `malformed_lines`. Old transcripts may already be deleted by Claude Code.

## Known failure messages
| message | cause | fix |
|---|---|---|
| `FAIL only N sessions show the effect (< 3)` | window too short, or the setup never reaches the limit | widen the window; else there is nothing to measure |
| `FAIL N of M requests have no price` | model missing in `prices.json` | add it, repeat step 1 |
| `FAIL control differs between arms` | raw file edited or made by another script version | repeat step 1, never edit the raw file |
| `FAIL entry ...: no such entry` / `FAIL protocol ...` | typo in `--supports` / `--protocol` | exact names |
| `FAIL window is empty` / `FAIL root: not a directory` | wrong dates or folder | fix the argument |
