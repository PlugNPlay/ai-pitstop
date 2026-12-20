# Contributing

Contributions are welcome, mainly to the knowledge base (`kb/`). The rule that matters most: **no source, no entry.**

## Knowledge base entries
- One Markdown file per entry: `kb/entries/<provider>/<id>.md`. The file name is the id (kebab-case, unique).
- YAML frontmatter, one key per line, flat values: `id`, `title`, `category` (`model` / `plan` / `technique` / `antipattern`), `provider` (`anthropic` / `openai` / `google` / `general`), `trust`, `source` (https URL of the primary page), `retrieved` (YYYY-MM-DD, the day you read the source), `quote` (verbatim excerpt supporting the claim), `applies_to`, `effect` (cost/quality/speed/reliability, -2..+2, anchors in kb/README.md, Effect scale), `effect_kind` (`estimate` / `measured` / `transferred`; `measured` only with a file in `kb/measurements/<id>/`), optional `observed_on` (list of concrete model ids, never tiers; tiers: `kb/model-tiers.md`), `review_after`. Before finishing: `python3 -I kb/tools/check_entries.py kb`, then rebuild the chat file with `python3 -I kb/tools/build_chat_file.py`. Own measurements: follow a protocol in `kb/protocols/`, generate the file with its script, run `python3 -I kb/tools/check_measurements.py kb` (see kb/README.md, Own measurements). Own numbers never go into an entry.
- One entry = one claim. Several facts → several entries.
- `quote`: one contiguous verbatim excerpt. Only if the claim needs several passages together: up to 3 parts from the same `source` page, written `"part 1" ; "part 2"`. `verify_quotes.py` checks each part.
- Body: **Claim** (1-3 sentences), **How to use** (first what to look at in a setup to see whether the claim applies, and where it usually is; then what to change. Audits take their checks from here, so an entry that leaves this out cannot be checked), **Caveats** (limits and exceptions; last line `Effect assumes ...`: the kind of setup the `effect` values hold for).
- Every price or limit number in the claim must appear in the quote.
- Conflicting sources go into Caveats, not into silent overrides.
- Entries past `review_after` count as stale until re-verified (prices and limits about 3 months, techniques 6-12 months).

## Trust levels
- `official`: provider documentation, pricing pages, changelogs, model cards.
- `measured`: reproducible test; link method and data.
- `experience`: single report (blog, forum); clearly marked, weighted lowest.

## Review rules
- Changes sourced from official provider documentation with all automatic checks green (schema, source link, quote check with `kb/tools/verify_quotes.py`) may be merged without a human review.
- `measured` and `experience` entries and all community pull requests get a human review.
- Human-readable parts (entries, reports) stay readable; machine-only parts (indexes, generated data) may be compact.

## Code and prompts
- Keep `skills/pitstop/` provider-neutral, propose-only (it must not ask the model to change the analysed setup) and independent of the KB content: no entry ids, entry counts, field value lists or effect-scale values in the skill text, so KB changes never need a skill change.
- Python: standard library only; `python3 -m py_compile` must pass.
- Do not add private data, real prompts or logs to examples; use invented ones.
- By contributing you license your contribution under the license of the folder it goes into: `kb/` (except `kb/tools/`) CC BY 4.0, everything else MIT.
- Anything vendored from a third party needs a compatible license, a credit and a note of changes.
