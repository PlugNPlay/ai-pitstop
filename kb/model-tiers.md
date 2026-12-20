# Model tiers

As of **2026-12-19**. This is the only place in the KB where models are assigned to a tier. Entries name concrete model ids (`observed_on`), never tiers, because tiers age.

| Provider | Model id | Tier |
|---|---|---|
| anthropic | claude-fable-5-2 | frontier |
| anthropic | claude-opus-5-5 | frontier |
| anthropic | claude-sonnet-5-5 | mid |
| anthropic | claude-haiku-5-5 | small |
| anthropic | claude-haiku-4-5 | small |
| openai | (empty, PRs welcome) | |
| google | (empty, PRs welcome) | |

Source for claude-fable-5-2: the models overview (https://platform.claude.com/docs/en/about-claude/models/overview, read 2026-12-19) recommends it for demanding reasoning, or when Opus 5.5 at higher effort still falls short. No official page maps OpenAI or Google models to these tiers, so their rows stay empty.

## Use in an audit
- An effect observed on model X (`observed_on`, or a file in `kb/measurements/`) may be carried to an untested model of the **same tier**. The result is labelled `transferred`, never `measured`.
- The tier only labels the effect. It never decides which entries an audit reads or which findings it reports.
- No tier, no transfer: for an unassigned model use the entry's effect as a plain `estimate`.

## Update rule
- Change a row only with a source (provider model overview, pricing page, or an own measurement under `kb/measurements/`); put the URL or path and the date in the PR.
- When a new model is released or a tier changes, update the table and the date above. Do not edit entries for that.
- Other providers: add rows via PR (id exactly as the provider's API names it, lowercase).
