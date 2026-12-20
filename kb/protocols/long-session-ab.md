# Protocol: long-session-ab
Measures what long Claude Code sessions cost: three arms with sessions of their own per repetition, two alike (A, A2) and one with one change (B).

## Fits entries
- `claude-code-long-context`, scenario `fresh-start` (variable: session): the same small question in a session with about 80k tokens of unrelated text (A) or in a new session (B). Haiku 5.5, both below 100,000 prompt tokens, so in one price band.
- `claude-code-auto-compact-window`, scenario `compact-window` (variable: env `CLAUDE_CODE_AUTO_COMPACT_WINDOW`): five texts of about 29k tokens, nine short questions, one question about the texts, with the default window (A) or 100,000 tokens (B). Sonnet 5.5.
- `model-haiku-5-5`, scenario `haiku-band` (variable: length of the text): one request with a text of about 116k prompt tokens (A) or about 90k (B), answered with OK.

## What you need
- Linux with `bwrap` (package bubblewrap) and `pasta` (package passt), Python 3, Claude Code with a login (subscription or API key).
- With n = 3 at list price: `fresh-start` about 0.15 USD, `haiku-band` about 0.75 USD, `compact-window` about 7 USD (it also counts toward the limits of a subscription). The runner has no cost limit. Longest run: `compact-window`, 45 calls in a row per repetition.
- Network access. Agents in a sandbox (`bwrap` or `pasta` cannot start, or no network): hand the *Run* command to the user.

## Prepare
Run everything from the repo root. The runner builds both arms from `SCENARIOS` and `plan()` in `long_session_run.py`; there are no files to prepare.
- Check (one variable), prints label, window, allowed size of the last prompt (`(0, inf)` = not checked) and calls of A and B:
  ```bash
  python3 -I -c "import sys; sys.path.insert(0,'kb/tools'); import long_session_run as c; [print(k, c.traits('<scenario>',k), c.plan('<scenario>',k)) for k in 'ab']"
  ```

## Run
`--work` must be a new or empty folder; it keeps the raw data.
```bash
python3 -I kb/tools/long_session_run.py --supports <entry id> --scenario <scenario> --date <date> --work ~/ab-measure/long-<scenario> --out ~/ab-measure/long-<scenario>.yaml
```
Optional: `--n 6`. The model belongs to the scenario. The runner uses `claude` from PATH or env `CLAUDE_BIN`. For a rerun use another `--work` and `--out`; an existing `--out` file is overwritten. Then [`MEASURE.md`](../../MEASURE.md) step 4 with the `--out` file.

## Scripts
- kb/tools/long_session_run.py
- kb/tools/long_session_report.py
- kb/tools/registry_ab_run.py
- kb/tools/kb_rev.py

## Metric, control and checks
- Metric: `cost_micro_usd`, list price of the measured calls of one arm as Claude Code reports it, including compactions and `recall`. It reports the cost of the whole session so far (`total_cost_usd`); the report takes the difference between two calls. In `fresh-start` only the question is measured, not the text before it.
- Control: right answers (OK to a text, the number to a short question); they must all be right in every arm. `recall` at the end of `compact-window` is not part of it.
- `compact-window` also reports: cost of the growth and of one short question per arm; `break_even_short_questions` = extra cost of the growth in B divided by what one short question saves; `a_words_kept`, `b_words_kept` = access words from the five texts still known at the end (what compacting drops). `break_even_short_questions` is `never` if a short question is not cheaper in B, and 0.0 if the growth costs no more in B than in A.
- Driver: none; `a_last_prompt_tokens` and `b_last_prompt_tokens` show the size of the last prompt.
- Noise: A2 repeats A. The order of A and B alternates, A2 is last. Up to three repetitions run at the same time; every text starts with a random tag, so no arm reads the texts of another one from the cache.
- Fails on: n < 3; scenario and entry do not belong together; different Claude Code versions; a call with an error, more than one turn (each compaction counts as one more), tools or another model; a wrong answer; a call that does not raise the session cost; an arm with a smaller window without a compaction, or any other arm with one; a last prompt outside the size range of its arm (`size` in `SCENARIOS`).
- Warns if the delta is not larger than twice the spread of the unchanged runs. Then rerun with `--n 6`.

## Known limits
- Calls follow each other within seconds, so the cache stays warm. After a break longer than the cache lifetime the long session costs more than shown here.
- `compact-window`: the result depends on how many requests follow after the growth. Compare `break_even_short_questions` across setups, not the total.
- `haiku-band`: B also has a shorter text. At one price the cost would fall only with the tokens (`a_last_prompt_tokens`, `b_last_prompt_tokens`); the rest of the difference is the price band.
- Headless sessions (`-p`, `--resume`), no tools, no instruction files. Real sessions start with more tokens.
- The first few thousand tokens (system prompt) are equal in all sessions and can come from the cache.
- The numbers hold for the Claude Code version recorded in `tool_version`.
- `call()` and `document()` are copied from `cache_break_run.py` on purpose: moving them to a shared file would change the `protocol_rev` of finished measurements.
- Field names of the stream-json output are not documented as stable; if they change, the report stops.

## Known failure messages
| message | cause | fix |
|---|---|---|
| `FAIL no login found` / `login ends before the runs could` | no login, or the access token ends soon | start `claude` once, or set `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`) |
| `FAIL ... not found: runs start only locked in` | `bwrap` or `pasta` missing | install bubblewrap and passt |
| `FAIL work dir not empty` | `--work` was used before | new `--work` folder |
| `FAIL claude exited ... in call ...` | Claude Code stopped with an error; the message ends with its last output | fix the cause it names (login, usage limit), rerun with a new `--work` |
| `FAIL timeout after ...s in call ...` | slow network, login dialog | rerun with a new `--work`; more time: env `LONGSESSION_TIMEOUT=600` |
| `FAIL ...: wrong answer ...` | the model answered in another form or wrongly | rerun with a new `--work`; if it stays, report it in the PR |
| `FAIL ...: ... compactions, expected ...` | this Claude Code version compacts at another size | report it in the PR, there is nothing to compare |
| `FAIL ...: session cost does not grow with every call` | this Claude Code version reports the cost per call | the report must be adapted first |
