# AI Pitstop

**Find out what makes your AI setup expensive, slow or unreliable, and what to change first.**

Your coding agent reads your setup (instructions, skills, hooks, settings, session logs, scheduled runs, code that calls models) and compares it with a knowledge base of dated, sourced facts about models, prices, limits and techniques. You get one report with ranked proposals. Each one says where the problem is, what the evidence is, which source it rests on and how to check that the change helped. The audit only proposes: it is told to change nothing in your setup, and you or your agent decide what to apply (see [Disclaimer](#disclaimer)).

## What a report looks like
From the [example report](https://plugnplay.github.io/ai-pitstop/examples/grown-setup-report.html). The setup in it is invented: a small shop project with hooks, skills, a nightly agent run and a daily report job.

| Finding | Status |
|---|---|
| The nightly agent has no turn or time limit and repeated one failing command 120 times (87% of the logged cost) | observed |
| The Stop hook cannot send Claude back when tests fail: it ends with exit code 1 instead of 2 | possible |
| The report prompt is never read from cache, because time and region come before the fixed rules | possible |

"Observed" means that the logs show it already cost something. "Possible" means that the condition is there, but no effect was seen yet.

## Does it help?
We tested it on two invented setups with three built-in weaknesses each. One agent wrote the report, a second one applied the proposals to a copy, and a script written beforehand measured before and after. Each setup was audited three times with Claude Sonnet 5.5; the reports on the grown setup were applied twice.

| Setup | Measured | Before | After |
|---|---|---|---|
| Small | Tokens of instructions loaded in every session (estimated from characters) | 7,408 | 189 to 214 |
| Small | Ticket job | fails with an API error | runs and returns a label |
| Small | Rule "search the web before every answer" | there | gone |
| Grown | Share of each report request that can come from the cache | 0% | 93% to 97% |
| Grown | Stop hook when tests are red | lets Claude stop | sends Claude back to work |
| Grown | Limit for the nightly agent run | none | time limit; in 4 of 6 runs also a turn limit |

In all nine runs the script found all three weaknesses fixed. In two of them it also reported damage at first. We read those changes: both were correct and the script was too strict. We corrected it and applied the three reports again, without any damage reported.

On a third, clean setup the report named no observed problem, only 6 possible improvements. One audit took about 3 to 4 minutes and about $1 at API list prices.

What this does not show: the setups are small and invented, the weaknesses are of kinds the knowledge base covers, and the model API was replaced by a stand-in when the jobs were measured. Savings in a real setup can be larger, smaller or zero. That is why every proposal comes with a way to check it.

## Quickstart
The audit is the `pitstop` skill in [`skills/pitstop/`](skills/pitstop/SKILL.md). It is plain text, so any agent that can read files can follow it.
- **Claude Code:** clone this repo (`git clone https://github.com/PlugNPlay/ai-pitstop`), start Claude Code in the clone and say "audit my setup with AI Pitstop". The skill is linked in `.claude/skills/`, so it loads without installing.
- **Other agents that read files** (Codex, Gemini CLI and others): start the agent in the clone and say "follow skills/pitstop/SKILL.md to audit my setup".
- **Chat app without file access:** attach the files of `skills/pitstop/` and `kb/`, say "audit my setup", then attach the setup files it asks for.

What happens then:
1. The skill looks at your setup without reading it and sends you one message: what it plans to read, and up to 5 questions with defaults. "ok" is enough.
2. It audits without further questions and saves the report as one HTML page.
3. You pick proposals and apply them yourself, or give the report to your own agent, for example: "Apply findings 1 and 3 from pitstop-report-<date>.html, one at a time, and run the check named in each." Change one thing at a time and use the check named in the proposal.

To use the skill from any folder, copy `skills/pitstop/` to `~/.claude/skills/pitstop/` and keep the clone: the skill needs its `kb/` folder. If it finds no copy, it asks for a path or address and can clone the repo after you agree.

Read [Privacy](#privacy) before the first run: the model sees every file it reads.

**Tested so far** with Claude models and products (Claude Code on Linux, Claude API), and the skill once with a Gemini model in chat mode. There are entries for OpenAI and Google too, but the skill has not been tested on such setups. Feedback from them is very welcome.

## Privacy
- The model you run the audit skill with sees every file it reads, including session logs if you allow them (they hold conversation content). With a cloud model, that text leaves your machine.
- Give it a copy of your setup, and remove secrets (API keys, tokens, passwords), names and other personal data from the copy first. This repo ships no redaction tool.
- Scripts in `kb/tools/` check entries or run measurement protocols (`MEASURE.md`). `verify_quotes.py` fetches the cited source pages; the measurement runners call the model.
- Measurements in `kb/measurements/` are real but contain no personal data.

## Feedback
Tried it, or found it does not fit your setup at all? Both help. Please open an issue with the **Feedback** form. It asks for a short, anonymous description of your setup (tools, plan or API, models, number of agents), because setups differ a lot and the same advice can fit one and miss another. Your coding agent may draft it for you (see `AGENTS.md`); check the draft before posting. Never paste secrets, names or private content.

Feedback shapes the audit skill and the scope of the knowledge base. It is not used as knowledge base data; numbers for the knowledge base come only from measurements (`MEASURE.md`).

## What is in here
- `skills/pitstop/` the audit skill (start at `SKILL.md`); `.claude/skills/pitstop` links to it.
- `kb/` the knowledge base: one Markdown file per fact (`kb/entries/<provider>/`), each with a source, a word-for-word quote and the date it was read. Most rest on official provider documentation. Schema in [`kb/README.md`](kb/README.md), quote verifier in `kb/tools/`.
- `kb/protocols/` and `kb/measurements/` our own measurements for many of the entries, with every run listed.
- `examples/` the example report.

## Contribute
- **A fact or a correction:** see [`CONTRIBUTING.md`](CONTRIBUTING.md). Every knowledge base entry needs a source URL and a retrieval date.
- **A measurement:** every own number in the knowledge base follows one standard (protocol, one-command runner, control value, generated result file): [`MEASURE.md`](MEASURE.md). Run an existing protocol on your setup, or add a new one.
- **Coding agents:** start at [`AGENTS.md`](AGENTS.md).

## Where this comes from
AI Pitstop grew out of one person's daily setup: a Claude subscription with usage limits and a main agent in Claude Code that hands some of its work to helper agents, scripts and scheduled jobs. Measuring and trimming that setup led to the measurement standard and this knowledge base.

## Disclaimer
Provided **"as is", without warranty** of any kind, see the no-warranty clauses in the MIT [`LICENSE`](LICENSE) and in CC BY 4.0 ([`kb/LICENSE`](kb/LICENSE)). Use at your own risk.
- AI models can act unexpectedly. Despite instructions such as "only propose", a model may change or delete files and settings, or run commands.
- You are responsible for reviewing what a model proposes and does, for backups, and for the sandbox and permissions you give it.
- You are responsible for what data you send to a model provider, and for the costs and usage limits that result.
- Knowledge base facts (prices, limits, features) may be outdated or wrong. Check the cited source before relying on one.
- Not affiliated with, endorsed by or sponsored by Anthropic, OpenAI, Google or any other provider named here.

## Licenses
- Code and prompts (everything outside `kb/`, plus `kb/tools/`): MIT, see [`LICENSE`](LICENSE).
- Knowledge base `kb/` (entries, protocols, measurements; not `kb/tools/`): CC BY 4.0, see [`kb/LICENSE`](kb/LICENSE).
