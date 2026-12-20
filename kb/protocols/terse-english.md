# Protocol: terse-english
Measures whether terse English text costs fewer input tokens than normal English prose or German prose with the same content, and whether a model still understands it, by A/B/C on the same source files.

## Fits entries
- `terse-internal-files` (two pairs, one variable each: *style* A terse English vs B normal English prose; *language* B normal English prose vs C normal German prose)

How to run it: `MEASURE.md`, section *Run an existing protocol* (the *Run* command below replaces step 3; the result is two files, see *Add the files*).

## What you need
- `python3` (3.9+), a logged-in `claude` with network (set its path in `CLAUDE_BIN`, or have it in `PATH`).
- At least 3 source files (private text you actually give agents, terse English, 1-5k chars each), stable during the run. They are never copied into the repo.
- Cost with N = 3, F = 3 files, Q = 8 questions per file: about 6 rewrite calls (up to 18 with retries) + N x (1 + 3F + 3FQ) = 6 + 3 x 82 = 252 short `claude -p` calls. Measured calls use `haiku` (all arms use the same model); the rewrites B and C are generated with `--gen-model sonnet` (default), which follows the copy-facts rule more reliably.
- Not runnable inside a sandbox that blocks starting `claude` or network: hand the *Run* command to the user (`! <command>`).

## Prepare
1. Folder outside the repo: `mkdir -p ~/ab-measure/terse`. Scratch (`--work`) must be a new folder inside it, e.g. `~/ab-measure/terse/run1`.
2. Questions file `~/ab-measure/terse/questions.json`: a JSON list with one list per source file (same order as `--files`), at least 5 items each, short answer keys written from the ORIGINAL file before the runner rewrites it:
   ```json
   [[{"q": "Which port does the service use?", "a": ["8080"]}, {"q": "...", "a": ["key", "alternative key"]}], [...], [...]]
   ```
   `a` is a list of accepted keys; an answer is correct if any key occurs in it as whole words (case and punctuation ignored; `1,000` = `1.000`). Prefer questions whose answers are numbers, identifiers or one word, so that German answers match too.
   Check: `python3 -I -c "import json;q=json.load(open('$HOME/ab-measure/terse/questions.json'));print([len(x) for x in q])"` prints one number >= 5 per file.
3. Facts (control): the runner extracts from each original the dates, text in backticks, file paths (rooted `~/`, `/`, `./` or ending in a file extension; plain `a/b` word pairs do not count), identifiers (snake_case, camelCase, letter+digit) and numbers of 2+ digits. They must appear in every version.
   Check: the runner stops before any measuring if a version lost a fact (up to 3 generation attempts per version), or if a file has no facts at all.
4. A and B (and B and C) differ in exactly one variable: B is generated from A with the *style* prompt, C from B with the *language* prompt (prompts below, fixed). Same model, same question set, same source facts in all arms.
   Check (after Run): `~/ab-measure/terse/run1/f1-A.txt`, `f1-B.txt`, `f1-C.txt` exist, and the result files list `a_version_sha256` / `b_version_sha256`.

## Run
```bash
CLAUDE_BIN=$(command -v claude) python3 -I kb/tools/terse_run.py \
  --files <file1> <file2> <file3> --questions ~/ab-measure/terse/questions.json \
  --supports terse-internal-files --protocol terse-english --date $(date +%F) \
  --work ~/ab-measure/terse/run1 --out-dir ~/ab-measure/terse/out --n 3 --model haiku --gen-model sonnet
```
Add the files: `style.yaml` and `lang.yaml` in `--out-dir` become two measurement files, two next free letters (`ls kb/measurements/terse-internal-files/`; first run: `a`, `b`). Set them, never overwrite an existing file:
```bash
mkdir -p kb/measurements/terse-internal-files
L1=a L2=b   # next free letters
cp ~/ab-measure/terse/out/style.yaml kb/measurements/terse-internal-files/$(date +%F)-$L1.yaml
cp ~/ab-measure/terse/out/lang.yaml  kb/measurements/terse-internal-files/$(date +%F)-$L2.yaml
python3 -I kb/tools/check_measurements.py kb
```

## Scripts
- kb/tools/terse_run.py
- kb/tools/terse_report.py
- kb/tools/kb_rev.py

## What the runner does
1. Pre-checks before any model call: entry and protocol exist, n >= 3, >= 3 files, questions valid (>= 5 per file), `CLAUDE_BIN` executable, `--work` outside the repo and empty.
2. Generates B and C per file with `claude -p` (stdin = the text, fixed prompts below), checks the facts, stores all versions in `--work` (with sha256 in the raw data).
3. Per repetition (versions in rotating order): one call without file (baseline), one call per file and version with the file on stdin (`Reply only with: OK`), and every question per file and version with only that version on stdin.
4. Writes `raw.json` in `--work` and calls `terse_report.py`, which writes `style.yaml` and `lang.yaml` only if all checks pass.

Fixed prompts (changing one changes `protocol_rev`):
- style (A to B): `Rewrite the text on stdin as normal, fully written English prose: complete sentences, articles, connecting words, no telegram style, no abbreviations. Keep the same content: do not add, drop or change any fact. Copy every number, date, file path, identifier, name and text in backticks exactly as written. Output only the rewritten text, no preface.`
- language (B to C): `Translate the text on stdin into normal, fully written German prose. Keep the same content: do not add, drop or change any fact. Copy every number, date, file path, identifier, name and text in backticks exactly as written (do not translate them). Output only the translated text, no preface.`
- tokens: `Reply only with: OK`
- question: `Answer the question using only the text on stdin. Answer in English, as short as possible (a word, number or short phrase), no explanation. If the text does not say, answer: unknown.` followed by `\nQuestion: <q>`

## Metric, control and checks
- Metric 1 (tokens): per call, total input tokens = `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` of `claude -p --output-format json`. Per version: tokens with the file minus tokens of the baseline call without file, summed over the files, one value per repetition. Result key `metric: file_input_tokens_style|lang`, runs in `a_runs` / `b_runs`.
- Metric 2 (comprehension): correct answers (script match, no LLM judge) out of `questions_total`, one value per repetition (`a_comprehension`, `b_comprehension`). Same model answers all versions, only that version in context.
- Driver: total characters of the source versions in thousands (`kchar`), so the checker shows tokens per 1000 chars.
- Control: number of facts preserved (`facts_preserved`), must be equal in A and B (here: all facts of the original in every version).
- Fails on: n < 3 repetitions or < 3 files; more than one model; a fact missing in a version; a file adding <= 0 tokens; a call that errors, times out or is blocked; unknown entry or protocol.
- Warns on: delta exactly 0; |delta| <= 2 x the spread (largest max-min within one arm) (token counts are near-deterministic, so mostly the spread is small).

## Known limits
- Token counts depend on the `claude -p` request (system prompt, tools): the baseline subtraction removes the constant part; `--tools ""`, `--no-session-persistence`, `--strict-mcp-config` and `disableClaudeAiConnectors` keep it small. Do not drop the MCP flags: with `--tools ""` alone, MCP and connector tool schemas load in full (measured 11-27: about 106k instead of 5k input tokens per call). If a Claude Code version rejects a flag, the run stops with `claude exited ...`; adapt the flags in `terse_run.py` (new protocol_rev).
- The fact check is a text match (numbers ignore `.`/`,` separators). It cannot see a changed meaning without a changed fact: comprehension (metric 2) covers that, with few questions it is coarse.
- Only the three given files and one model: a result holds for text like these files, not in general.
- B and C are model rewrites: a different rewrite gives different tokens. Versions are kept (sha256 in the result) so a rerun can be compared.
- Free-text answers in German versions are asked in English; a key that only occurs in German wording would score wrong (hence: number/identifier answers).

## Known failure messages
| message | cause | fix |
|---|---|---|
| `no such entry` / `no such protocol` | typo in `--supports` / `--protocol` | exact file names (checked before any call) |
| `n=... < 3` / `source files < 3` | too few repetitions or files | `--n 3` or more, 3+ files |
| `CLAUDE_BIN not set or not executable` | binary not found | `CLAUDE_BIN=$(command -v claude)` |
| `--work must be outside the repo` / `new or empty folder` | scratch location | use a new folder under `~/ab-measure/` |
| `timeout after ...s` | login, trust or update dialog, or very slow network | run `claude` by hand once; `TERSE_TIMEOUT=300` (default 180 s per call) |
| `claude exited ...` / `output is not JSON` | blocked call, login needed, unknown flag | read the message; fix login or flags |
| `version B lost ... facts` | the rewrite dropped or changed a number/path/identifier | rerun; if it repeats, pick a file with simpler content |
| `file adds <= 0 tokens` | baseline call larger than call with the file (cache or request changed mid-run) | rerun all in one go |
| `models differ` | the CLI answered with another model than `--model` (fallback) | rerun; check the model alias |
| `report checks failed` | a report check above failed, no result file written | read the messages above it |
| `control differs between arms` | facts not equal in all versions | rerun all in one go |
| `WARN ... not clearly larger than spread` | small or noisy effect | `--n 6`, then submit |

## Report
Two files per runner call, `kb/measurements/terse-internal-files/<date>-<letter>.yaml`, schema in `kb/README.md`; extra keys for comprehension and version hashes. They hold every repetition and no text, names or paths.
