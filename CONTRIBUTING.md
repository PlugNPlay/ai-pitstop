# Contributing

Contributions are welcome, mainly to the knowledge base (`kb/`). The rule that matters most: **no source, no entry.**

## Knowledge base entries
- One Markdown file per entry: `kb/entries/<provider>/<id>.md`. The file name is the id (kebab-case, unique).
- YAML frontmatter: fields and allowed values are in [`kb/README.md`](kb/README.md), *Entry schema*; the `effect` anchors in *Effect scale*, the trust levels in *Trust levels*.
- Before finishing: `python3 -I kb/tools/check_entries.py kb`, then rebuild the chat file with `python3 -I kb/tools/build_chat_file.py`. GitHub runs these checks, the one for measurements and the tests of `kb/tools/` again on every push and pull request.
- Own measurements: follow [`MEASURE.md`](MEASURE.md). Own numbers never go into an entry.
- One entry = one claim. Several facts → several entries.
- `quote`: one contiguous verbatim excerpt. Only if the claim needs several passages together: up to 3 parts from the same `source` page, written `"part 1" ; "part 2"`. `python3 -I kb/tools/verify_quotes.py kb --ids <id>` checks each part; GitHub runs it for the entries a pull request changes, and weekly for all.
- Body: **Claim** (1-3 sentences), **How to use** (first what to look at in a setup to see whether the claim applies, and where it usually is; then what to change. Audits take their checks from here, so an entry that leaves this out cannot be checked), **Caveats** (limits and exceptions; last line `Effect assumes ...`: the kind of setup the `effect` values hold for).
- Every price or limit number in the claim must appear in the quote.
- Conflicting sources go into Caveats, not into silent overrides.
- Entries past `review_after` count as stale until re-verified (prices and limits about 3 months, techniques 6-12 months).

## Review rules
- Changes sourced from official provider documentation with all automatic checks green (schema, source link, quote check with `kb/tools/verify_quotes.py`) may be merged without a human review.
- `measured` and `experience` entries and all community pull requests get a human review.
- Human-readable parts (entries, reports) stay readable; machine-only parts (indexes, generated data) may be compact.

## Code and prompts
- Keep `skills/pitstop/` provider-neutral, propose-only (it must not ask the model to change the analysed setup) and independent of the KB content: no entry ids, entry counts, field value lists or effect-scale values in the skill text, so KB changes never need a skill change (one exception: the legend of the effect scale in `report-template.html`).
- Python: standard library only; `python3 -m py_compile` must pass.
- Do not add private data, real prompts or logs to examples; use invented ones.
- By contributing you license your contribution under the license of the folder it goes into: `kb/` (except `kb/tools/`) CC BY 4.0, everything else MIT.
- Anything vendored from a third party needs a compatible license, a credit and a note of changes.
