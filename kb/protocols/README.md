# Measurement protocols
Every own number in this KB comes from a protocol in this folder. Nothing is measured by hand, nothing is typed by hand.
Run one: [`../../MEASURE.md`](../../MEASURE.md). Write a new one: copy [`TEMPLATE.md`](TEMPLATE.md) and meet the acceptance checklist in `MEASURE.md`.
Which protocol fits an entry: `grep -l '<entry id>' kb/protocols/*.md` (from the repo root), then the section *Fits entries* of that file.

| protocol | measures |
|---|---|
| [behaviour-probe](behaviour-probe.md) | yes/no: does Claude Code behave as claimed (exit code of a Stop hook, deny rule against other forms of a command, allow rule in auto mode) |
| [cache-break-ab](cache-break-ab.md) | prompt tokens processed again in round 2 of a Claude Code session after one change (model, effort, tools, MCP server, place of a changed line) |
| [claude-code-ctx-flag-ab](claude-code-ctx-flag-ab.md) | context tokens added/saved by one Claude Code setting |
| [gemini-api-ab](gemini-api-ab.md) | cached tokens, distinct sampled answers or thought tokens of Gemini API requests that differ in one request field |
| [long-session-ab](long-session-ab.md) | list price of long Claude Code sessions: question in a long vs. a new session, default vs. smaller auto-compact window, Haiku prompt above vs. below 100,000 tokens |
| [model-pick-counterfactual](model-pick-counterfactual.md) | API list-price cost per session of the actual model mix vs. the same tokens at one reference model; computed from existing transcripts |
| [prompt-pattern-ab](prompt-pattern-ab.md) | steps done, cost, output tokens and false success reports of an agent task with vs. without one prompt pattern or hook, at another effort, with the same texts in other files, with full instead of filtered logs or larger pictures, or with an unused MCP server or tool search off |
| [script-registry-ab](script-registry-ab.md) | reuse of existing scripts, tokens and spread with vs. without an indexed script list (SCRIPTS.md + pointer line) |
| [terse-english](terse-english.md) | input tokens and comprehension of the same files as terse English, normal English prose, normal German prose |
| [transcript-cost-counterfactual](transcript-cost-counterfactual.md) | API list-price cost per session under another cache lifetime, no caching, earlier compaction, earlier fresh start, or the lower Haiku price band; computed from existing transcripts |
