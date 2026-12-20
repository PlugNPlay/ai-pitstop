# Protocol: model-pick-counterfactual
Measures how much cheaper (API-price equivalent) the actual per-message model mix of real Claude Code sessions is than pricing the same tokens at one reference model. It is a counterfactual over existing transcripts, not an A/B of live runs: arm A prices every assistant message with its own model's rates, arm B prices the very same tokens with the reference model's rates.

## Fits entries
- `model-per-task-pick` (planned, entry not written yet; variable: the model used per message, actual mix in A, one reference model in B)

How to run it: `MEASURE.md`, section *Run an existing protocol*.

## What you need
- `python3` (3.9+). No network, no `claude` login: the scripts only read the transcripts and two small JSON files.
- Claude Code transcripts: `<root>/<project>/<session>.jsonl` and `<root>/<project>/<session>/subagents/*.jsonl` (default location of Claude Code: its projects folder under the Claude config folder). The tools open them read-only.
- A price table (JSON, $/MTok per kind) and a label rules file (JSON). Both are inputs you write; see *Prepare*.
- Cost: none (seconds of CPU). The transcripts hold prompt text: the raw JSON and the result contain no prompt text, no paths and no names (session ids are hashes), label names appear only on stdout.

## Prepare
1. Scratch folder outside the repo: `mkdir -p ~/ab-measure/modelpick`.
2. Price table `~/ab-measure/modelpick/prices.json`, from the provider's public price page (record its URL in `_source`, the date you read it in `_date`):
   ```json
   {"_source": "<price page URL>", "_date": "YYYY-MM-DD",
    "<model id>": {"in": 0.0, "cw5": 0.0, "cw1h": 0.0, "cr": 0.0, "out": 0.0}}
   ```
   Kinds: `in` input, `cw5` cache write 5 min, `cw1h` cache write 1 h, `cr` cache read, `out` output, each $ per million tokens. One entry per model id as it appears in the transcripts (`message.model`). A model without an entry is reported as unpriced.
   Check: `python3 -I -c "import json;d=json.load(open('$HOME/ab-measure/modelpick/prices.json'));print(sorted(k for k in d if not k.startswith('_')))"` lists every model you expect and the reference model.
3. Label rules `~/ab-measure/modelpick/rules.json`: a JSON list of `{"regex": ..., "label": ..., "cut": ...}` (`cut` optional). The label of a session comes from the text of its first user message: the first rule whose `regex` is found (`re.search`) wins, its `label` may use group references (`\1`), `cut` truncates the label at its first occurrence; no match gives `main`. Subagent files get `<label of their parent session>/sub`. Labels are for the per-label view only; a label with fewer than 3 sessions is shown as `other`. Keep rules generic (a role or task kind), not private text.
   Check: `python3 -I -c "import json;print(len(json.load(open('$HOME/ab-measure/modelpick/rules.json'))))"` prints the number of rules.
4. Something to measure? At least 3 sessions in the window, using more than one model. Check after *Run*: `python3 -I -c "import json;d=json.load(open('$HOME/ab-measure/modelpick/raw.json'));print(len(d['sessions']), d['unpriced_messages'])"` prints at least 3 sessions; the report also fails below that.

decided: one JSONL file is one session, subagent files included (labelled `<parent>/sub`) — basis: the file is the unit that exists in the data; the number of sessions is then countable by anyone.
decided: the reference model defaults to `claude-opus-5-5` (the top model of the family when this protocol was written; set `--reference` to compare against another) — basis: the question is what a per-task pick saves against running everything on the top model.

## Run
Step 1, parse and aggregate (writes the raw JSON, no prompt text, no paths):
```bash
python3 -I kb/tools/model_pick_run.py --root <transcripts folder> --prices ~/ab-measure/modelpick/prices.json \
  --rules ~/ab-measure/modelpick/rules.json --since <YYYY-MM-DD> --until <YYYY-MM-DD> \
  --out ~/ab-measure/modelpick/raw.json
```
`--since` is inclusive, `--until` exclusive (date or ISO timestamp, UTC when no offset); optional `--reference <model id>`.
Check: exit 0 and the last stderr line is `written ...raw.json`.

Step 2, checks and result file:
```bash
python3 -I kb/tools/model_pick_report.py --raw ~/ab-measure/modelpick/raw.json --supports <entry id> \
  --protocol model-pick-counterfactual --date $(date +%F) --out ~/ab-measure/measurement.yaml
```
Optional `--setup TEXT` (default `claude code transcripts, counterfactual, <N> sessions`), `--note TEXT`. The per-label table (`label sessions cost_a cost_b savings_abs savings_pct`, tab separated, `other` last, then `TOTAL`) goes to stdout, so it can be shown to the user but is not part of the result file.
Check: exit 0 and the last stderr line is `written ...measurement.yaml`; no `FAIL` lines.

Step 3: copy the result to `kb/measurements/<entry id>/<date>-<letter>.yaml` and run `python3 -I kb/tools/check_measurements.py kb` (exit 0).

## Scripts
- kb/tools/model_pick_run.py
- kb/tools/model_pick_report.py
- kb/tools/kb_rev.py

## What the runner does
1. Checks, each a `FAIL <text>` on stderr, exit 1, nothing written, in this order: the reference model is in the price table, prices and rules load, `--since` / `--until` parse, `--root` is a folder.
2. Reads every `<root>/<project>/*.jsonl` and `<root>/<project>/<session>/subagents/*.jsonl`. Only `assistant` lines count. A line is *malformed* (skipped, counted in `malformed_lines`) if it is not a JSON object, or an assistant line lacks `message.id`, `message.model`, a valid `timestamp` or `usage`, or has a missing, negative or non-integer token field. Blank lines and other line types are ignored. An unreadable file counts as one malformed line.
3. Each `message.id` counts once per file (first line wins); only messages with `since <= timestamp < until`. Model `<synthetic>` is not a message: counted in `synthetic_messages`. Cache writes without the 5 min / 1 h split count as 5 min.
4. Prices each message at its own model's rates (arm A) and at the reference rates (arm B). A model not in the price table: the message is unpriced; its tokens are in neither arm, it is counted in `unpriced_messages`, and its value at the reference price goes to `unpriced_b`.
5. Writes `raw.json`: window, reference, price table date and model ids, file / malformed / synthetic / unpriced counts, Claude Code versions (count of messages per `version`), and per session (a file with at least one non-synthetic message in the window) a hash id (12 hex of the sha256 of the path relative to the root), label, message count, tokens and costs for both arms. `tokens_a` and `tokens_b` are summed on two independent code paths.

## Metric, control and checks
- Metric (`a_runs` / `b_runs`): per session, API-price equivalent in integer micro-USD: A = sum over messages of `tokens x own model rates / 1e6`, B = the same tokens at the reference rates. The checker's median(b) - median(a) is the typical saving per session; n is the number of sessions.
  decided: sessions as the unit, micro-USD as integers — basis: `check_measurements.py` needs per-run lists and prints the median delta with no decimals.
- Savings: `savings_abs_microusd` = B total - A total, `savings_pct` = that / B total x 100 (two decimals); also per label on stdout.
- Control (`a_control` / `b_control`): total tokens per session (sum of the five kinds) in arm A and arm B. Equal by construction when the pricing is consistent; the report fails if the per-kind token sums differ in any session.
- Driver: none (the variable is the model mix itself, shown per label on stdout).
- Fails on (exit 1, nothing written, all failures listed): unpriced share above 5 % (value-weighted at the reference price: `sum(unpriced_b) / (sum(cost_b) + sum(unpriced_b))`; exactly 5 % passes); fewer than 3 sessions; empty window (`since >= until`); reference model not in the price table; control mismatch; raw file unreadable or not schema 1; unknown `--supports` entry; protocol file or one of its listed scripts missing.
  decided: value-weighted unpriced rule — basis: raw token counts are dominated by cache reads and would hide an unpriced expensive model.
- Warns on: nothing (all problems are failures).

## Known limits
- Counterfactual: it assumes the same token counts under the reference model. A different model would answer differently (more or fewer tokens, more retries, different quality), so the saving is an upper-level price-ratio estimate, not what switching would have cost or saved. `caveat` in the result says this.
- API-price equivalent: subscription users pay no per-token price; the number says how the usage would price on the API, nothing about the plan's limits.
- Prices are an input table valid at one date (`prices_date`); price changes inside the window are not modelled. Other price components (batch, regional, long-context tiers, tool fees) are not priced.
- Transcript format: the field names (`type`, `message.id`, `message.model`, `message.usage` with `input_tokens`, `cache_creation_input_tokens`, `cache_creation.ephemeral_5m_input_tokens` / `ephemeral_1h_input_tokens`, `cache_read_input_tokens`, `output_tokens`, line `timestamp`, `version`) are what Claude Code writes today, not a documented contract. If they change, lines become malformed and are counted; a result with many `malformed_lines` is suspect.
- Transcripts can be pruned by Claude Code after some time, and a session that was resumed or branched may repeat messages across files; a message id is deduplicated within a file only.
- Labels depend on your rules and on the first user message; they are a view, not part of the measurement.

## Known failure messages
| message | cause | fix |
|---|---|---|
| `FAIL reference ... is not a model in the prices file` | `--reference` (default `claude-opus-5-5`) has no entry in `prices.json` | add it or pass `--reference` |
| `FAIL prices ...` / `FAIL rules ...` | file missing, not JSON, a model entry lacks one of the five kinds, a bad regex | fix the file |
| `FAIL since ...` / `FAIL until ...` | not a date or ISO timestamp | `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SSZ` |
| `FAIL root ...: not a directory` | wrong transcripts folder | point `--root` at the folder that holds the project folders |
| `FAIL unpriced share ...` | models in the transcripts without a price entry carry more than 5 % of the value | add them to `prices.json`, rerun step 1 |
| `FAIL only N sessions` | window too short or wrong root | widen the window / check `--root` |
| `FAIL window is empty` | `--since` not before `--until` | fix the dates |
| `FAIL control: tokens differ` | raw file edited or produced by another version | rerun step 1, never edit `raw.json` |
| `FAIL raw ...` | `raw.json` unreadable, wrong schema or malformed | rerun step 1 |
| `FAIL entry ...: no such entry` / `FAIL protocol ...` | typo in `--supports` / `--protocol`, protocol file or listed script missing | exact names |

## Report
One file per report call in `kb/measurements/<entry id>/<date>-<letter>.yaml`, schema in `kb/README.md`. Fixed values: `tool_version: claude-code <version>` (most common transcript version, tie: highest, none: `unknown`), `model: mixed`, `metric: api_cost_microusd_per_session`, `kind: counterfactual`, `a_label: A actual model per message`, `b_label: B all tokens priced at reference model`, `control_metric: tokens_per_session`, `caveat: counterfactual assumes equal token counts across models`. Lists are written as `[1, 2, 3]` (integers), in raw order (sorted by session id). Keys beyond the checker's required ones: `kind`, `reference_model`, `prices_date`, `window_since`, `window_until`, `sessions`, `labels` (after merging small labels), `cost_a_total_microusd`, `cost_b_total_microusd`, `savings_abs_microusd`, `savings_pct`, `unpriced_share_pct`, `malformed_lines`, `synthetic_messages`, `unpriced_messages`, `tokens_in`, `tokens_cw5`, `tokens_cw1h`, `tokens_cr`, `tokens_out`, `caveat`, optional `note`. No label names, paths, URLs or prompt text.
