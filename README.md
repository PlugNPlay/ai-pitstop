# AI Pitstop

**Find out what makes your AI setup expensive, slow or unreliable, and what to change first.**

The AI you already use, a coding agent or a chat app, reads how you have set it up (instructions, settings, logs, code that calls models) and compares that with a knowledge base of dated, sourced facts about models, prices, limits and techniques. You get one report with ranked proposals. Each one says where the problem is, what the evidence is, which source it rests on and how to check that the change helped. The audit only proposes: it is told to change nothing in your setup, and you or your agent decide what to apply (see [Disclaimer](#disclaimer)).

**Is this for you?** It is free. Pick what you use and go straight to the steps:
- **[Claude Code](#claude-code)** or **[another coding agent](#another-coding-agent)** with your own instructions, hooks or skills. In one of our tests, the instructions loaded in every session shrank from 7,408 to about 200 tokens.
- **[Your own code that calls a model API](#your-own-code-that-calls-a-model-api)**.
- **[ChatGPT, Claude or Gemini in the browser](#chat-app-in-the-browser)** with custom or project instructions. No installation and no technical knowledge needed, but expect fewer findings.

## What a report looks like
From the [example report](https://plugnplay.github.io/ai-pitstop/examples/grown-setup-report.html). The setup in it is invented: a small shop project with a daily report job that calls a model API, a nightly agent run, hooks and skills.

| Finding | Status |
|---|---|
| The report prompt is never read from cache, because time and region come before the fixed rules, so every call pays for the same text again | possible |
| The nightly agent has no turn or time limit and repeated one failing command 120 times (87% of the logged cost) | observed |
| The rules in the report prompt contradict each other: one says to ignore payment failures, another to flag them | possible |

"Observed" means that the logs show it already cost something. "Possible" means that the condition is there, but no effect was seen yet.

One finding in full (click it for the whole report). The scores run from -2 to +2 and plus is always better, so "Cost +1" means that it saves money:

[![Finding 5 of the example report with location, evidence, source entry, effect, confidence, proposal and how to verify](examples/report.png)](https://plugnplay.github.io/ai-pitstop/examples/grown-setup-report.html)

## Quickstart
### Claude Code
Needs version 2.1.275 or later.
1. Type `/plugin install ai-pitstop --marketplace PlugNPlay/ai-pitstop`. Claude Code asks twice: press `y` to add the marketplace, then Enter for "Install for you".
2. Say "audit my setup with AI Pitstop".

**Keep it up to date.** The knowledge base is installed with the skill and stays as it is until you update it. Claude Code has automatic updates off for marketplaces like this one. To turn them on, open `/plugin`, go to **Marketplaces**, select `ai-pitstop` and turn on auto-update. To update by hand, run `claude plugin update ai-pitstop@ai-pitstop` in your shell, then `/reload-plugins`. The audit also tells you when your copy is outdated.

### Another coding agent
For agents that read files, such as Codex or Gemini CLI.
1. Run `git clone https://github.com/PlugNPlay/ai-pitstop` and start the agent in the new folder.
2. Say "follow skills/pitstop/SKILL.md to audit my setup".

### Your own code that calls a model API
- **With a coding agent:** set it up as above, then name the folder: "audit the code in ~/my-app with AI Pitstop".
- **Without one:** follow the steps for the chat app below. In step 3, attach the files that call the model, the prompts they send and, if you have it, a sample of the logged token usage. Remove keys first.

### Chat app in the browser
1. Open [this one file](chat/ai-pitstop-chat.md) and click the download button (arrow down, top right).
2. Attach it to a new chat in ChatGPT, Claude or Gemini.
3. Paste your custom instructions (in the settings of the app), and the instructions of the projects you use most. Remove names and anything confidential.
4. Write "audit my setup".

You get a list of changes to your instructions. Example from our test with invented instructions: "Answer briefly" and "Always write at least 800 words" contradict each other, so delete the second one and compare three emails before and after. A plain chat cannot open or change your files or settings.

The file is long (over 200,000 characters), and we have not tested whether free plans can take it. If the app could not read all of it, the AI is told to say so in its first message.

### What happens then
1. You get one message: what it plans to read, where it will save the report, and up to 5 questions with defaults. "ok" is enough. Until then a coding agent looks at file names and sizes, not at the contents.
2. It audits without further questions and saves the report as one HTML page (in a chat app, the report may come as text).
3. You pick proposals and apply them yourself, or give the report to your own agent, for example: "Apply findings 1 and 3 from `pitstop-report-2026-12-20.html`, one at a time, and run the check named in each." Change one thing at a time.

**What it costs:** AI Pitstop is free. The audit runs on your own model: on our small test setups about 3 to 4 minutes and $1 at API list prices (Claude Sonnet 5.5), more on large ones. On a subscription there is no extra bill, but it counts toward your usage limits; how much of them a large setup takes, we have not measured.

**Tested so far** with Claude models on Linux (Claude Code, Claude API), once in the Claude chat app (Opus 5.5, about 3 minutes for a short set of instructions) and once with a Gemini model in chat mode. Not yet tested on Windows or macOS, or on setups built on OpenAI or Google models, although there are entries for both. If the skill does not load, say "follow skills/pitstop/SKILL.md to audit my setup" in a clone. Feedback is very welcome.

## Privacy
- A coding agent reads your real setup, no copy needed. Before it opens your files, it lists what it wants to read and waits for your answer. You can exclude files or say "no logs" (logs hold conversation content).
- Everything it then reads goes to the provider of the model you use, as in any other session. Nothing is sent to this project.
- The skill is told not to write secrets or personal data into the report, but a file you allow may contain them: exclude it or clean it first. In a chat app, remove them before you paste.

## Does it help?
We built two small setups with three known weaknesses each. One agent wrote the report, a second one applied the proposals to a copy, and a script measured before and after. All three weaknesses were fixed in all nine runs. Examples:

| What was measured | Before | After |
|---|---|---|
| Instructions loaded in every session (tokens, estimated) | 7,408 | 189 to 214 |
| Share of each report request that can come from the cache | 0% | 93% to 97% |
| Limit for the nightly agent run | none | time limit; in 4 of 6 runs also a turn limit |

In two runs our measuring script first reported an unwanted change. We checked: both changes were correct and the script was too strict. After we corrected it, three new runs were clean. On a third setup without built-in weaknesses, the report named no observed problem, only 6 possible improvements.

**Limits:** the setups are invented and small, their weaknesses are of kinds the knowledge base covers, and the API jobs ran against a simulated API. Your savings can be larger, smaller or zero, so every proposal says how to check it.

## Feedback
Tried it, or found it does not fit your setup at all? Both help. Please open an issue with the **Feedback** form. It asks for a short, anonymous description of your setup (tools, plan or API, models, number of agents), because setups differ a lot and the same advice can fit one and miss another. Your coding agent may draft it for you (see `AGENTS.md`); check the draft before posting. Never paste secrets, names or private content.

Feedback shapes the audit skill and the scope of the knowledge base. It is not used as knowledge base data; numbers for the knowledge base come only from measurements (`MEASURE.md`).

## What is in here
- `skills/pitstop/` the audit skill (start at `SKILL.md`); `.claude/skills/pitstop` links to it.
- `kb/` the knowledge base: one Markdown file per fact (`kb/entries/<provider>/`), each with a source, a word-for-word quote and the date it was read. Most rest on official provider documentation. Schema in [`kb/README.md`](kb/README.md), quote verifier in `kb/tools/`.
- `kb/protocols/` and `kb/measurements/` our own measurements for many of the entries, with every run listed. The scripts for them are in `kb/tools/`; the audit does not need them.
- `chat/` the skill and the entries in one file for chat apps, built by `kb/tools/build_chat_file.py`.
- `.claude-plugin/` the files that make this repo installable as a Claude Code plugin.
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
