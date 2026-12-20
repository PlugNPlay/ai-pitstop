# Protocol: gemini-api-ab
A/B requests against the Gemini API (generateContent) that differ in one request field; reads the counts Gemini reports in `usageMetadata` or the returned candidates.

## Fits entries
- `google-implicit-caching-default` (scenario `implicit-cache`; variable: unique tag at the start vs at the end of the user turn)
- `google-gemini-4-request-order-cache` (scenario `order-cache`; variable: tool list constant vs one tool description changed per request)
- `google-gemini-sampling-params-ignored` (scenario `sampling`; variable: temperature 0 + topK 1 vs temperature 2)
- `google-thinking-tokens-billed` (scenario `thinking`; variable: includeThoughts false vs true)
- `google-mid-conversation-system-input` (scenario `system-input`, Interactions API, Gemini 4 only; variable: new rule as a `system_input` step vs appended to `system_instruction`)

## What you need
- A Gemini API key from Google AI Studio. The free tier is enough for the Flash models (about 5 requests per minute and 20 per day per model; check your own limits in AI Studio). Put the key in env `GEMINI_API_KEY`, or its file path in `GEMINI_API_KEY_FILE`; the scripts never print it.
- Python 3, no packages. Network access (agents in a sandbox: hand the *Run* command to the user).
- Requests per call: cache scenarios 2n + 1, others 2n. With n = 3 one call takes about 2 minutes.
- Free tier: Google may use the prompts to improve its products. The prompts here are synthetic, no private data.

## Prepare
The runner builds both arms from one function (`body()` in `gemini_ab_run.py`); there are no files to prepare.
- Check (one variable): `python3 -I -c "import sys,json; sys.path.insert(0,'kb/tools'); import gemini_ab_run as g; a=json.dumps(g.body('<scenario>','A','x','<model>'),sort_keys=True); b=json.dumps(g.body('<scenario>','B','x','<model>'),sort_keys=True); import difflib; print('\n'.join(l for l in difflib.unified_diff(a.split(','),b.split(','),lineterm='',n=0) if l[:1] in '+-'))"` prints only the lines of the variable (for the cache scenarios: the tag position or the tool description).
- Check (something to measure): `python3 -I kb/tools/gemini_api.py ping <model>` prints `http 200` and a `usage` line; for `thinking` it must contain `thoughtsTokenCount`.

## Run
```bash
python3 -I kb/tools/gemini_ab_run.py --scenario <scenario> --model <model> --n 3 --supports <entry id> --date $(date +%F) --raw ~/ab-measure/gemini-raw.json \
 && python3 -I kb/tools/gemini_ab_report.py --raw ~/ab-measure/gemini-raw.json --out ~/ab-measure/measurement.yaml
```
Then MEASURE.md step 4. Model ids: `python3 -I kb/tools/gemini_api.py models`.

## Scripts
- kb/tools/gemini_api.py
- kb/tools/gemini_ab_run.py
- kb/tools/gemini_ab_report.py

## Metric, control and checks
- Metric: `implicit-cache`, `order-cache`: `cachedContentTokenCount` per request. `system-input`: `usage.total_cached_tokens` of the second turn (the first turn and its reply come from one warm-up request and are resent unchanged). `sampling`: per run, mean word-sequence similarity (Python `difflib` ratio x 100) of its 3-sentence story to the other runs of the same arm; temperature 0 that is honored gives values near 100 in A, ignored sampling values give A close to B. One request per run: Gemini 3.8 Flash refuses `candidateCount` > 1. `thinking`: `thoughtsTokenCount` per request; arm B also records the characters of the returned thought summary, and the report records whether `totalTokenCount` = prompt + output + thoughts.
- Driver: none; the cache scenarios record the cached share of the prompt per run instead.
- Control: `promptTokenCount` (`usage.total_input_tokens` for `system-input`), equal across arms within 1 % (tags, tool revisions and rules have the same length in both arms).
- Fails on: n < 3 per arm; scenario that does not fit the entry; unknown entry; more than one model version; unequal control; cache scenarios with prompts under 4,096 tokens; sampling runs with less than 10 words of text; thinking runs without thought tokens; any HTTP error (the runner stops at once and writes nothing).
- Warns on: delta exactly 0 (expected for `sampling` on models that ignore sampling values); delta not clearly larger than the within-arm spread.

## Known limits
- Implicit caching is best effort: a miss in a single run is possible; the median over n runs carries the result. Requests are 15 s apart (`--gap`), which keeps the free tier rate limit and gives the cache time to fill.
- The free tier does not bill, so `thinking` shows what Gemini counts, not an invoice. The claim that the count is billed stays the provider's statement.
- Field names in `usageMetadata` are those of the `v1beta` generateContent API on the measurement date.

## Known failure messages
| message | cause | fix |
|---|---|---|
| `FAIL request k/N (...): http 429` | rate limit or daily quota | wait a minute, or until the next day for the daily quota; rerun the whole call |
| `FAIL request k/N (...): http 400` | the model does not accept a field (e.g. thinkingLevel on older models) | use a model listed in *Fits entries*' scenario; report the message in the PR |
| `http 503 on request k, retry in 30 s` (`http 0` = timeout) | model overloaded (free tier) | none; after 3 retries the run stops with FAIL, rerun later |
| `FAIL no key` | neither env variable set | set `GEMINI_API_KEY` or `GEMINI_API_KEY_FILE` |
| `FAIL prompt below the 4,096-token cache minimum` | model tokenizes the filler shorter | raise `n_lines` in `shared_text()` and note it in the PR |
