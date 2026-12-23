# AI Pitstop in one file, for chat apps

This file holds the AI Pitstop audit skill and its knowledge base (https://github.com/PlugNPlay/ai-pitstop). Each part starts with a line `===== FILE: <path> =====`.

To the assistant: when the person asks you to audit their setup, follow `skills/pitstop/SKILL.md` below. The parts under `kb/` are the knowledge base, so do not look for or download another copy. You cannot open the person's files: the setup is what they paste or attach. If nothing is there yet, ask for it in your first message and name what helps most, for example custom instructions, project instructions, saved prompts, and which app, plan and model they use. Protocols and measurements are not included here; they are in the repo.

The file holds 97 knowledge base entries and ends with the line `===== END OF FILE =====`. If you cannot see that line or not all entries, say so in your first message and again in the limits of the report.

Licenses: `skills/` MIT, `kb/` CC BY 4.0.

===== FILE: skills/pitstop/SKILL.md =====
---
name: pitstop
description: Audit an AI setup against the AI Pitstop knowledge base and report proposals that make it cheaper, better, faster or more reliable. The setup can be chat or coding-agent instructions, skills, hooks, settings, session logs, code that calls model APIs, or scheduled agent runs. Use when someone asks to check, audit, review or optimize their AI or agent setup, its token cost or its reliability, with AI Pitstop or in general. Do not use for adding or editing knowledge-base entries, for running the knowledge base's own measurements, for reviewing ordinary code that calls no model, or for applying the changes.
---

# Pitstop: audit an AI setup

Goal: the person's AI setup gets cheaper, better, faster or more reliable through **proposals backed by the knowledge base**. You never apply them. As a side result, every run reports knowledge-base entries that look outdated or that the setup contradicts.

**The entries decide, not this text.** This skill only says how to audit. What to look for, where to look, and for which models, versions or dates it holds is stated in each entry. Where an example here and an entry differ, the entry wins. If an entry does not say enough to be checked, report that as knowledge-base feedback instead of guessing.

**Read-only.** Change, create or delete nothing in the audited setup. You write only the report (see `report.md`) and, if the person agrees, a copy of the knowledge base outside the setup. Some read commands write too: run git there as `git --no-optional-locks` (plain `git status` rewrites `.git/index`). Turn no proposal into a task, commit or ticket.

**Knowledge base.** Look for `kb/` with `kb/entries/` in the repo that holds this skill, in the folder you were started in or its parents, or in a nearby clone (search the home folder a few levels deep, for example 4). If you find none or it may be old, see "Getting the knowledge base" below. `kb/README.md` is the only source for the entry fields, the effect scale and the trust levels. Read it before step 3 and never rely on what you remember about the knowledge base. The knowledge base repo's own files (README, AGENTS, CLAUDE, CONTRIBUTING, MEASURE, `examples/`, this skill) are not the setup, and the report in `examples/` is not an earlier report of it.

**Getting the knowledge base.** Public address: `https://github.com/PlugNPlay/ai-pitstop`. Clone only from this address or one the person gave, never from a guessed one or a web search.
- **None found:** do step 1 without it. In the step 2 message ask for the path of a copy or for the address of the repo (default: the public address, if one is given above), and offer to clone it (`git clone`) into a new folder `ai-pitstop` in the home folder, or another folder outside the audited setup. Clone only after the person agrees, and run nothing from the clone. If cloning fails, say why and ask for a path.
- **Found: check whether it is current.** Before the step 2 message run `git ls-remote https://github.com/PlugNPlay/ai-pitstop HEAD`. It only reads the newest commit id and sends nothing about the setup. Compare that id with the last commit of the clone, or for an installed copy without `.git` with its folder name (some installers name the folder after the first 12 characters of the commit) or the commit in the installer's records. Say the result in the step 2 message: current, outdated, or not known (no network, no id to compare).
- **Found as an installed copy** (for example a plugin): it stays as installed until its installer updates it. If it is outdated or not known, give the newest `retrieved` date of the entries and offer to wait for an update. For Claude Code the person runs `claude plugin update ai-pitstop@ai-pitstop`, then `/reload-plugins`, and starts the audit again. If the person goes on without it, use the copy as it is and name its state as a limit in the report.
- **Found as a git clone:** give the date of its last commit in the step 2 message and offer to update it first (`git pull --ff-only`). If the person agrees only with "ok", do not update. If the update fails, or the clone has local changes, use it as it is and name its date as a limit in the report.
- **No answer can come** (a non-interactive run): download and update nothing. Use the copy that is there and name its date and the result of the check. If there is none, stop and say what is missing: without the knowledge base there is no audit.

## Step 1: look, do not read yet
In this step only list files, check sizes and dates, and search names. Read no file contents outside `kb/`, except the usage fields of log lines that E needs. For a large setup (many project or session folders), report counts and sizes per folder instead of listing each file. Look in the folder you were started in. If that is the knowledge base repo or holds no setup, also look in the tools' user config folders (for example `~/.claude`, `~/.codex`, `~/.gemini`, or the folder in `CLAUDE_CONFIG_DIR`) and in the project folders they point to. Also follow paths the configuration names, such as hook commands, scripts and instruction files referenced in settings: they belong to the setup even when they sit outside the config folders. The groups below are a starting point, not a limit: step 4 adds what the entries call for. Find:
- **A. Configuration:** instruction and memory files loaded into context (for example CLAUDE.md, AGENTS.md, GEMINI.md), skills, prompts, subagent definitions, hooks, settings, and tool-server (MCP) configs.
- **B. Logs and usage data:** session transcripts and usage or cost records in the tool's usual places (often a projects or sessions folder inside the config folder). Note their count, date range and total size.
- **C. Code that calls models:** files that use a model SDK or HTTP API (search for SDK imports, model ids and API endpoints). Also scheduled runs that start an agent or such code: cron entries, systemd timers, CI workflows and other schedulers.
- **D. Versions:** tool versions and model ids, from settings, code, package files and log fields.
- **E. Context loaded at session start:** what the logs show for the first turn (input size, listed tools, skills and servers), or the tool's context view. Connected tool servers and skills often cost more than the config files suggest.
- **F. Setup history:** the version history of the config and project folders (log and diffs only). Without version control, look for change notes, backup copies, and config changes mentioned in the logs. Also earlier audit or review reports of this setup (any tool) and what became of their proposals. This keeps you from proposing what was already done, tried and reverted, or rejected.

Then work out from names and sizes: which tool(s), how many agents, which model(s), and which files are loaded every session and which only on demand. If you cannot read files at all, ask the person to attach them and stop here.

## Step 2: one message, then wait
Send a single message:
- (a) The setup you propose to audit. If you found several, list them and pick the most likely one. Then list the files you plan to read, grouped as A–F, with an estimated size. For logs, give their count, date range and size, and say that **they contain conversation content**. If they are large, say that you will read a sample of the most recent sessions. If your tool can start helper agents, you may offer one for the log reading. Add that entries may point to further places inside this setup, which you will read too, and say where you will save the report: in the folder you were started in if that is not part of the audited setup, otherwise in a new folder outside it.
- (b) What you inferred, each line starting with "assumption:".
- (c) At most 5 questions, only ones whose answer changes the audit. Give a default for each, so the person can answer "ok". Usually:
  1. Is this the right setup? Is anything private or out of scope? May I read the logs? Default: yes.
  2. What matters most: cost, quality, speed or reliability?
  3. Billing: a subscription with usage limits, or pay per token?
  4. Is something already going wrong? Have you already tried something and taken it back? Always ask this when F found no history.
  5. The language of the report? Default: the language the person writes in.

If you found no setup, ask only where it is. If no answer can come (a non-interactive run), continue with the defaults, except the logs: then read **configuration and code only**, and the report names the unread logs as a limit.

## Step 3: measure first
Read the agreed files and establish what the setup actually does. Of the entries, open only those on prices and caching for the models in use (pick them by title), because the weighting below needs their numbers. Leave all others closed until step 4, so that you measure what the setup shows and not what an entry suggests.
- **Weight by price.** Token classes cost differently: take the multipliers for cache reads, cache writes (by cache duration) and output from those entries, and weight every count with them before you compare cost drivers. Unweighted counts overrate cache reads. If no entry gives the weighting for the person's billing (for example plan limits), use the price ratios as an approximation and say so.
- **Fixed context share:** first-turn context × number of calls, as a share of all cache reads. This is the part every call pays for the context loaded at session start.
- **Idle gaps against cache duration:** count the gaps between calls by the cache durations those entries name, and compare them with the duration in use (log fields often show it). Many gaps longer than the duration in use, or a longer duration that few gaps need, means it does not fit.
- **From the logs:** the largest cost drivers, such as the most expensive sessions, cache writes against cache reads, context rebuilt again and again, model switches and long tool loops. Also recurring errors, such as the same failing command, retries, stops at the output limit, timeouts and long gaps after a tool call. Also loaded tools or skills that are never used. Write down counts and timestamps as evidence.
- **From the code:** model choice, how prompts are laid out for caching (stable part first), batch use for jobs nobody waits for, output limits, and retry or stop rules.
- **From versions and context:** the tool and model versions in use and the size of the context loaded at session start.

## Step 4: match entries
- **Every entry gets a verdict.** First print only the header fields that decide this for all entries, with one command (fields as named in `kb/README.md`). An entry for a provider or tool that the setup does not use gets "not applicable". Read every other entry in full, once (those read in step 3 count), several files per command, also one for another model of a provider in use, and whether or not step 3 pointed to it. Give each one verdict from the coverage list in `report.md`. The coverage list is the proof of this step: an entry missing from it counts as not checked. If there are too many entries for one pass, work in batches and after each batch note only id, verdict and location, so that none rests on memory. Write the evidence out once, in the report.
- **The entry says what to check.** Take two things from its text: the **condition** that must be true in a setup for its claim to matter, and the **evidence** that decides this. Look for that evidence wherever it sits, also in places step 1 did not list: every file that configures, starts or instructs the tools in scope belongs to the agreed setup.
- **Search the names from the top.** When you have read the entries, collect the literal names they give (settings, variables, flags, commands, file names) and, for each mechanism you might propose, keywords for one with the same purpose. Search for all of them in one pass. Do not search a list of files you already know: a setting can sit in a file that nothing else points to. Search whole places, hidden files included: the hidden files directly in the home folder, the tools' config folders (also system-wide ones), the schedules and start scripts from C, and every project folder in scope. Leave out only session logs, dependency folders, secret files and the knowledge base, and print only file, line number and the matched name.
- **When a verdict is valid.** A verdict that something is absent or covered is valid only after that search, and the report names the places searched. "Unclear" means that the evidence cannot be had, never that something in scope went unread: name what is missing and where it would be.
- **Condition shown = finding.** Ask only whether the setup meets the entry's condition, with a location as proof. Without that there is no finding, and "No findings" is a valid result for a clean setup. Missing damage, a small gain or another model never turn a finding into a different verdict: they set its status, its place in the order and its confidence. Every finding has one status:
  - **observed**: the evidence shows that it already cost something (a count or a timestamp).
  - **possible**: the condition is met, but you saw no effect here: nothing has happened yet, or a gain is likely but not measured in this setup. If the entry names a date, give it.
- **Missing protection.** If an entry asks for something the setup lacks, it is a finding only if you can name both: what in this setup is exposed, and what you searched without finding a protection. If nothing is exposed, the verdict is "not present".
- **Pass on where it holds.** Each finding says for which models, versions and dates the entry holds, with its exceptions, and how that fits the ones seen in this setup (field "Holds for" in `report.md`). The person or their agent decides what to do with it: they may use other models than the ones you saw.
- **Match both ways.** For each problem found in step 3, look for entries. For each fitting entry, check whether the setup has the problem. Report clear problems without an entry too, with entry "none".
- **Already covered.** Before proposing a mechanism, check the hits of the name search and the earlier reports from F for one with the same purpose. Search again only for keywords that search did not contain. If a mechanism in the setup already does what an entry asks, propose nothing and name the mechanism with its location. If it exists but its numbers disagree with what you measured, recompute them from its raw data: the finding is then the defect in that mechanism, not the missing mechanism.
- **Already tried.** If the history, earlier reports, the change notes or the person's answer show that a change was tried and reverted, or proposed and rejected, do not propose it again. List it with the stated reason.
- **Effect and rank.** Start from the entry's baseline effect, scale it by the share of the setup it touches, as measured in step 3, and deviate further only with a stated reason. State the effect on the person's goals, weighted by their answer to question 2, under their billing from question 3. Weight the evidence by the entry's trust level. If the gain is small next to the effort, or rests on a weighting no entry gives, say so in the finding and rank it low.
- **Changes inside the time window.** If the history shows that a cause changed while the logs you count were written (a rule removed, a setting changed), count only from the change on, or say that the count spans the change.
- **Age.** An entry that its own review date marks as due may be outdated: lower your confidence and list it under knowledge-base feedback.

## Step 5: report
Write the page and the chat summary as `report.md` in this skill's folder describes, in the agreed language and in the form of address the person uses (for example informal if they write informally).

## Privacy
Never copy secrets (keys, tokens, passwords) or personal data (names, emails, account ids) into your output. Write [redacted] instead. Evidence from logs is limited to counts, timestamps, commands, error messages and setting names, never conversation content.

===== FILE: skills/pitstop/report.md =====
# Pitstop report format

The result is one HTML page with **all** findings, plus a short summary in the chat.

## The page
- Copy `report-template.html` from this folder with a command and fill the copy; do not retype its head and styles. Repeat the marked blocks as often as needed, remove blocks that stay empty, and translate the fixed labels. Keep it one file that works offline: no scripts, no external files.
- Write `&`, `<` and `>` in inserted text as `&amp;`, `&lt;` and `&gt;`.
- Name it `pitstop-report-<date>.html`. Save it where step 2 said. Never overwrite an earlier report: add a number. Do not commit it: it describes a private setup.
- If you cannot write files, offer the page as a download or artifact. If that is not possible either, write the same sections as text in the chat.

## Sections, in this order
1. **Scope and limits.** What you audited: the setup, the file groups you read, and the log sample (number of sessions, date range). What you did not read and why. The defaults you used because no answer came, and your assumptions. Missing pieces that limit the audit, for example logs not read, no setup history found, or versions unknown.
2. **Findings.** All of them, numbered, in this order: observed; possible with a date, earliest first; other possible ones. Sort the first and third group by expected effect × confidence ÷ effort, best first. Findings with the same cause and the same fix become one finding that names all its entries. Each finding gives:
   - **Finding:** one sentence, and its status (observed or possible).
   - **Location:** file:line, or log session and timestamp.
   - **Evidence:** a count, timestamp or short quote. Never conversation content, secrets or names.
   - **Entry:** the knowledge-base entry id with its source link, or "none".
   - **Holds for:** the models, versions, dates and exceptions the entry names; then the ones seen in this setup, and whether the entry covers them, excludes them or does not name them.
   - **Effect:** on the knowledge base's effect scale, per goal, with the share of the setup it touches and the reason for any deviation from the entry.
   - **Confidence:** high, medium or low, and why (trust level, fit of the reach to this setup).
   - **Proposal:** what to change, in one or two sentences, and roughly how long it takes.
   - **How to verify:** a protocol from `kb/protocols/` if one fits, otherwise a before/after check following `MEASURE.md`, or a simple observable check (what to count, before and after).

   If there are no findings, say so in one line and keep the other sections.
3. **Unclear.** Entries whose condition you could not check, each with the missing evidence and where it would be.
4. **Coverage.** Every entry in the knowledge base appears here exactly once:
   - Not applicable: one line per reason, with the count and the ids.
   - Every other entry: one table row each (entry id, verdict, evidence in a few words). Name the places of the common search once above the table, and others in the row only where they differ. Verdicts: **finding** (only its number), **already covered** (mechanism and location), **already tried** (when, why reverted or rejected), **unclear** (only "see Unclear"), **not present** (what you looked for and found absent).
5. **Knowledge-base feedback.** Entries that the setup contradicts (with the evidence), entries due for review, entries whose reach no longer matches current versions, and entries that do not say how to check them. Write "none" if there are none.
6. **Next step.** The person or their agent decides which proposals to apply, one at a time, and checks each change before keeping it. Add one sentence the person can give their agent, with the numbers you would start with and the file name of this report: "Apply findings 1 and 3 from pitstop-report-<date>.html, one at a time, and run the check named in each." If the setup has a memory or instruction file, a finding can also be noted there for later.

## The summary in the chat
The path of the page, the number of observed and possible findings, the most important findings in one line each (at most 5), and the main limit of the audit. Do not repeat the page.

===== FILE: skills/pitstop/report-template.html =====
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Pitstop report</title>
<style>
:root{color-scheme:light dark;--bg:#fcfcfb;--card:#fff;--ink:#0b0b0b;--soft:#52514e;--line:#dddcd6;--observed:#b3470f;--possible:#1f62b3}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--card:#1c1c1a;--ink:#f0efec;--soft:#c3c2b7;--line:#3a3a35;--observed:#f08a52;--possible:#78b0f2}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:60rem;margin:0 auto;padding:1.5rem 1rem 4rem}
h1{font-size:1.6rem;margin:0}h2{font-size:1.25rem;margin:2.5rem 0 .5rem}h3{font-size:1.05rem;margin:0 0 .5rem}
.soft{color:var(--soft)}
.card{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--possible);border-radius:8px;padding:1rem;margin:1rem 0}
.card.is-observed{border-left-color:var(--observed)}
.status{font-size:.85rem;font-weight:600;color:var(--possible)}.is-observed .status{color:var(--observed)}
dl{display:grid;grid-template-columns:9rem 1fr;gap:.35rem 1rem;margin:0}
dt{color:var(--soft)}dd{margin:0;overflow-wrap:anywhere}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.92rem}
th,td{text-align:left;vertical-align:top;padding:.4rem .6rem;border-bottom:1px solid var(--line)}
summary{cursor:pointer;font-weight:600}a{color:var(--possible)}
.filter{display:flex;flex-wrap:wrap;gap:.25rem 1.25rem;border:0;padding:0;margin:.5rem 0 1rem}.filter label{cursor:pointer;padding:.25rem 0}
main:has(#only-observed:checked) .is-possible,main:has(#only-possible:checked) .is-observed{display:none}
.effect{display:grid;grid-template-columns:repeat(4,1fr);gap:.5rem;margin:0 0 1rem;padding:0;list-style:none}
.effect li{border:1px solid var(--line);border-radius:6px;padding:.35rem .6rem;font-size:.85rem;color:var(--soft)}
.effect b{display:block;font-size:1.1rem;color:var(--ink)}
.overview td:nth-child(2){overflow-wrap:anywhere}
@media (max-width:36rem){dl{grid-template-columns:1fr;gap:0}dd{margin-bottom:.5rem}.effect{grid-template-columns:repeat(2,1fr)}.overview :is(th,td):nth-child(n+4){display:none}}
@media print{.filter{display:none}.card{break-inside:avoid}}
</style>
</head>
<body>
<main>
<h1>AI Pitstop report</h1>
<p class="soft">[setup] · [date] · [n] observed · [n] possible</p>

<h2>Scope and limits</h2>
<ul>
<li>[one line per point]</li>
</ul>

<h2>Findings</h2>
<fieldset class="filter">
<label><input type="radio" name="show" checked> All ([n])</label>
<label><input type="radio" name="show" id="only-observed"> Observed ([n]): already cost something</label>
<label><input type="radio" name="show" id="only-possible"> Possible ([n]): no effect seen here yet</label>
</fieldset>
<!-- overview: one row per finding; class is-observed or is-possible -->
<div class="scroll"><table class="overview">
<tr><th>No.</th><th>Finding</th><th>Status</th><th>Holds for</th><th>Confidence</th></tr>
<tr class="is-observed"><td><a href="#f1">1</a></td><td>[finding]</td><td>[observed or possible]</td><td>[models, versions]</td><td>[level]</td></tr>
</table></div>
<p class="soft">Effect runs from -2 to +2 per goal, and plus is always better. For cost, +2 means at least 10% of total usage saved, -2 at least 10% more. 0 means little or no effect.</p>

<!-- repeat per finding; class "card is-observed" or "card is-possible" -->
<article class="card is-observed" id="f1">
<h3>1. [finding]</h3>
<p class="status">[observed, or possible with its date]</p>
<ul class="effect">
<li>Cost <b>[value]</b></li><li>Quality <b>[value]</b></li><li>Speed <b>[value]</b></li><li>Reliability <b>[value]</b></li>
</ul>
<dl>
<dt>Location</dt><dd>[file:line or session and time]</dd>
<dt>Evidence</dt><dd>[count, timestamp or short quote]</dd>
<dt>Entry</dt><dd><a href="[source]">[entry id]</a></dd>
<dt>Holds for</dt><dd>[reach named by the entry]. This setup: [models, versions; covered, excluded or not named]</dd>
<dt>Effect</dt><dd>[share of the setup it touches, reason for any deviation from the entry]</dd>
<dt>Confidence</dt><dd>[level and why]</dd>
<dt>Proposal</dt><dd>[what to change, effort]</dd>
<dt>How to verify</dt><dd>[check before and after]</dd>
</dl>
</article>

<h2>Unclear</h2>
<ul>
<li>[entry id]: [missing evidence and where it would be]</li>
</ul>

<h2>Coverage</h2>
<p>Not applicable: [count], [reason]: [ids]</p>
<details>
<summary>All other entries ([count])</summary>
<p>Searched: [places of the common search]</p>
<div class="scroll"><table>
<tr><th>Entry</th><th>Verdict</th><th>Evidence</th></tr>
<tr><td>[entry id]</td><td>[verdict]</td><td>[evidence in a few words]</td></tr>
</table></div>
</details>

<h2>Knowledge-base feedback</h2>
<ul>
<li>[entry id]: [what looks wrong, due or not checkable]</li>
</ul>

<h2>Next step</h2>
<p>[next step]</p>
</main>
</body>
</html>

===== FILE: kb/README.md =====
# AI Pitstop

Dated, sourced facts that an audit (by hand or with the `pitstop` skill in `skills/pitstop/`) uses to cut cost/tokens or raise quality, speed and reliability of an AI setup. Provider-neutral method, per-provider facts.

## Entry schema
One Markdown file per entry: `entries/<provider>/<id>.md`, YAML frontmatter (one key per line, flat values):

| key | meaning |
|---|---|
| id | globally unique, kebab-case; file name is the id |
| title | short statement |
| category | `model` / `plan` / `technique` / `antipattern` |
| provider | `anthropic` / `openai` / `google` / `general` |
| trust | `official` / `measured` / `experience` |
| source | https URL of the primary page; `trust: measured`: repo path of the protocol |
| retrieved | YYYY-MM-DD, day the source was read |
| quote | verbatim excerpt from the source that supports the claim; max 3 parts `"a" ; "b"` from the same page (see CONTRIBUTING.md); `trust: measured`: `none (own measurement, no official source)` |
| applies_to | `[list]` of models/products |
| effect | baseline effect of applying the entry, `{cost: n, quality: n, speed: n, reliability: n}`, n in -2..+2 (0.5 steps; anchors: [Effect scale](#effect-scale)); 0 = no effect on that goal; negatives allowed (e.g. 1 h cache TTL costs more on short bursts) |
| effect_kind | `estimate` / `measured` / `transferred`, either one word for all four goals or a mapping `{cost: measured, quality: estimate, speed: estimate, reliability: estimate}`. `measured` only for a goal that a file in `kb/measurements/<id>/` backs. Which quantity backs which goal is listed in `kb/tools/check_measurements.py` (`GOAL_METRICS`). A score (`points`) backs `quality`, not `reliability`: that needs a quantity about failures (for example `false_success`, `damaged`, `guarded_steps`), with n >= 3 per arm |
| observed_on | optional `[model-id, ...]`: concrete models the effect is documented or measured for (from source or measurement file). Never tiers: those live in [`model-tiers.md`](model-tiers.md) |
| review_after | YYYY-MM-DD (prices/limits ~3 months, techniques ~6-12 months) |

## Entry body
After the frontmatter, every entry has the same three parts:

| part | what it tells you |
|---|---|
| Claim | the one fact or rule the entry stands for, as the source supports it |
| How to use | what to look at in a setup, and what to change there. Some entries give only the change: what to look at then follows from the claim. `Related:` names entries on the same topic by id |
| Caveats | limits, exceptions, versions and conflicting sources. Most entries end with a line `Effect assumes ...`: the kind of setup the `effect` values were estimated for. If the audited setup differs, that is a reason to deviate from them |

How to write the three parts: [`../CONTRIBUTING.md`](../CONTRIBUTING.md).

## Effect baseline
`effect` is a starting point, not a verdict: an audit starts from it and deviates for a setup only with a stated reason (entry outdated, setup differs). Effect from an entry applied to a model of the same tier as one in `observed_on` is labelled `transferred` (tiers: [`model-tiers.md`](model-tiers.md)). `python3 -I kb/tools/check_entries.py kb` validates all entries (required keys, effect, kinds, observed_on).

## Effect scale
Each goal is scored -2..+2 (half steps allowed). Anchors, so values compare across entries:

| Goal | +2 | +1 | +0.5 | 0 | negative |
|---|---|---|---|---|---|
| cost | ≥ 10 % of total usage saved | 3–10 % | 1–3 % | < 1 % | mirror the same bands (−0.5, −1, −2) |
| quality | fixes a class of wrong outputs seen in data | clear gain on a sampled case set | plausible gain, untested | none | mirror |
| speed | ≥ 30 % less wall-clock/human wait | 10–30 % | 3–10 % | < 3 % | mirror |
| reliability | closes a failure class that already caused loss/leak/duplicate | prevents one plausible failure class | hardens, no known failure | none | mirror (adds a new failure class = −1 or worse) |

Cost % refers to the user's total in their metering model (money per token, % of plan windows, or flat seat fee).

## Own measurements
Standard and how to contribute: [`../MEASURE.md`](../MEASURE.md). Protocol list: [`protocols/README.md`](protocols/README.md).
Own numbers never go into an entry: a number next to an official claim reads as official.
- `kb/protocols/<id>.md`: a reproducible test recipe with a control (a value that must be equal in both arms) and a script that produces the result.
- `kb/measurements/<entry id>/<date>-<letter>.yaml`: one file per runner call (letter = next free one), generated by the protocol's script (all runs, control values, tool version, model, setup size, driver counts, `protocol_rev`). The folder name is the entry the measurement quantifies.
- `kb/tools/check_measurements.py` validates all files (required keys, n >= 3 per arm, control equal, entry and protocol exist) and prints a summary of comparable groups (what makes results comparable: `MEASURE.md`, *The standard*, part 5) with median delta, range, count and delta per driver unit.
- `trust: measured` entries are only for techniques with no official source; they need a protocol and at least one measurement file.

## Trust levels
- `official`: provider documentation, pricing pages, changelogs, model cards.
- `measured`: reproducible test (method and data linked).
- `experience`: single report (blog, forum); clearly marked, weighted lowest.

## Contribution rule
Every `official`/`experience` entry needs a source URL and a retrieval date; every `measured` entry a protocol and a measurement file. No source, no entry. Conflicts between sources go into Caveats. Entries past `review_after` are stale until re-verified.

## Quotes can go stale
`kb/tools/verify_quotes.py` checks every quote against its source page. Pages change later, so re-check a quote before you rely on it. Mismatches are bugs, please report them.

## License
Entries are licensed CC BY 4.0, see `LICENSE` in this folder. Quotes remain the property of their sources and are included as short excerpts for verification.

===== FILE: kb/model-tiers.md =====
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

===== FILE: kb/entries/anthropic/agent-teams-token-multiplier.md =====
---
id: agent-teams-token-multiplier
title: Claude Code agent teams use about 7x more tokens than standard sessions in plan mode
category: model
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "Agent teams use approximately 7x more tokens than standard sessions when teammates run in plan mode"
applies_to: [Claude Code]
effect: {cost: 1, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Per the Claude Code cost page, agent teams whose teammates run in plan mode use approximately 7x the tokens of a standard session.

## How to use
Reserve agent teams for work that needs parallel teammates; flag routine use. Related: mandatory-subagent-delegation-adds-cost.

## Caveats
Figure is Anthropic's, for plan mode.
Effect assumes agent teams used for tasks a single session could do.

===== FILE: kb/entries/anthropic/ask-for-reasoning-in-response-refused.md =====
---
id: ask-for-reasoning-in-response-refused
title: Prompts asking Claude 5.x models to write their reasoning in the reply can be declined (reasoning_extraction)
category: antipattern
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5
retrieved: 2026-12-19
quote: "Prompts, skills, and tool descriptions that ask Claude Haiku 5.5 to write its thinking or reasoning in the response might be declined with the `reasoning_extraction` category. Change the prompt rather than retry the request: remove those instructions"
applies_to: [Claude Haiku 5.5, Claude Sonnet 5.5, Claude Opus 5.5, Claude Fable 5.2]
effect: {cost: 0.5, quality: 0, speed: 0.5, reliability: 1}
effect_kind: estimate
observed_on: [claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5, claude-fable-5-2]
review_after: 2027-06-19
---

## Claim
Instructions such as "write your reasoning in <thinking> tags in the answer" can trigger a safeguard refusal on the 5.x models. The fix is to remove them and read summarized thinking blocks instead.

## How to use
Grep prompts, skills and tool descriptions for "show your reasoning/thinking in the response" patterns and manual chain-of-thought scaffolds; for these models propose removal and use `display: "summarized"`. Short explanations of the answer or action summaries stay allowed.

## Caveats
Same guidance on the Sonnet 5.5, Opus 5.5 and Fable 5.2 prompting pages (same section names, "Safeguard refusals"). Applies to API use with classifiers; Claude Code behaviour not checked.
Effect assumes API prompts on 5.x models that ask for written reasoning, so visible reasoning is a noticeable share of output and refusals are possible.

===== FILE: kb/entries/anthropic/async-tools-slow-tool-calls.md =====
---
id: async-tools-slow-tool-calls
title: Answer tool calls that take minutes with a running status so Claude can go on
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/async-tools
retrieved: 2026-12-19
quote: "For a tool that returns in seconds, an ordinary result is simpler because sending the result later usually costs another request and a response."
applies_to: [Claude API]
effect: {cost: 0, quality: 0, speed: 1, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
On the Messages API an application can answer a slow tool call at once with a `tool_result` of `status: "running"` and send the real result later. Claude goes on with other work in the meantime.

## How to use
Look in your own harness for tools that block the loop for minutes (builds, test suites, remote jobs). Answer them with the running status, declare the wait tool in `tools` and send the final result when it is there. Leave fast tools as they are.

## Caveats
The application has to track the running calls itself; the API measures no timeout and does not report which calls are running. Supported models and platforms are listed on the page; on the `bedrock-runtime` route of Amazon Bedrock it works through InvokeModel only, not Converse. Each late result usually costs one more request.
Effect assumes a custom harness with tool calls of several minutes and other work to do meanwhile.

===== FILE: kb/entries/anthropic/batch-50-percent.md =====
---
id: batch-50-percent
title: Batch API halves input and output price
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "The Batch API allows asynchronous processing of large volumes of requests with a 50 percent discount on both input and output tokens."
applies_to: [Claude API]
effect: {cost: 2, quality: 0, speed: -1, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Non-urgent workloads can run through the Batch API at 50 percent off input and output tokens. Batch and caching discounts can be combined.

## How to use
Flag offline jobs (evals, bulk classification, nightly reports) that run synchronously.

## Caveats
Fast mode is not available with the Batch API. Batch is asynchronous, so unsuitable for interactive use.
Effect assumes offline jobs are at least 20 % of API spend; speed -1 because those jobs return asynchronously instead of at once.

===== FILE: kb/entries/anthropic/cache-minimum-length-silent.md =====
---
id: cache-minimum-length-silent
title: Prompts below the minimum cacheable length are silently not cached
category: model
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
retrieved: 2026-12-19
quote: "The API processes a prompt below the minimum without caching it, even if you mark it for caching, and returns no error."
applies_to: [Claude API]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Each Claude model has a minimum cacheable prompt length; shorter prefixes are processed without caching and no error is returned.

## How to use
Where caching seems to have no effect, check the cache fields in the usage data and the prefix length against the per-model minimum on the page.

## Caveats
Minimums differ per model; see the page table.
Effect assumes a setup that believes it caches short prefixes.

===== FILE: kb/entries/anthropic/cache-read-multiplier-new-models.md =====
---
id: cache-read-multiplier-new-models
title: Cache read price differs per model (0.05x on Opus 5.5 and Sonnet 5.5)
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "| Claude Opus 5.5 | 0.05x | $0.20 USD |" ; "| Claude Sonnet 5.5 | 0.05x | $0.10 USD |"
applies_to: [claude-opus-5-5, claude-sonnet-5-5]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [claude-opus-5-5, claude-sonnet-5-5]
review_after: 2027-03-19
---

## Claim
Cache reads on Opus 5.5 and Sonnet 5.5 cost 0.05x the base input price. The same page lists other models at a standard multiplier and Fable 5.2 and Fable 5.1 (with Mythos 5.2 and 5.1) at a lower one.

## How to use
Use the per-model multiplier, not a flat discount assumption, when estimating savings from caching.

## Caveats
The caching guide states a general read multiplier with a footnote for per-model exceptions. The pricing page footnotes are the authoritative source where they differ.
Pricing table checked 2026-12-19: Fable 5.2/Mythos 5.2 and Fable 5.1/Mythos 5.1 at 0.025x, all other models not listed at 0.1x.

===== FILE: kb/entries/anthropic/cache-write-multiplier-1h.md =====
---
id: cache-write-multiplier-1h
title: Prompt cache writes with 1 hour TTL cost 2x base input
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "1-hour cache write | 2x base input price | Cache valid for 1 hour" ; "The 5-minute cache saves money after one read, and the 1-hour cache after two."
applies_to: [Claude API, all Claude models]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
review_after: 2027-03-19
---

## Claim
Writing a prefix to the 1-hour prompt cache costs 2x the base input price. The pricing page says caching with the 1-hour duration saves money after two cache reads.

## How to use
Own inference from the 5-minute expiry and the break-even (not stated as a rule on the page): use the 1h TTL only for prefixes that are re-read at least twice and are idle for more than 5 minutes between uses. For bursts of work that never idle past 5 minutes the cheaper 5-minute write is better. See cache-write-multiplier-5m.

## Caveats
Quotes are a table row (prompt caching multipliers table) and the break-even sentence below it on the same page. Price and break-even of the 5-minute write: cache-write-multiplier-5m. Cache-read multiplier differs per model (0.1x on most models, see cache-read-multiplier-new-models). The multipliers stack with batch and data-residency modifiers.
These are API prices. How cache writes count toward subscription limits is not documented, see claude-code-cache-ttl-config.
Effect assumes the TTL currently does not fit the usage pattern (1h on bursts, or 5m with idle gaps) and cache writes are about a third of cost (estimate, not from the pricing page).

===== FILE: kb/entries/anthropic/cache-write-multiplier-5m.md =====
---
id: cache-write-multiplier-5m
title: Prompt cache writes (5 min TTL) cost more than normal input
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
retrieved: 2026-12-19
quote: "Cache write tokens with a 5-minute TTL are 1.25 times the base input tokens price."
applies_to: [Claude API, all Claude models]
effect: {cost: 2, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
review_after: 2027-03-19
---

## Claim
Writing a prefix to the default 5-minute cache costs 1.25 times the base input price, so caching only pays off if the prefix is read again within the TTL.

## How to use
Check whether prompts have a large stable prefix that is reused within the TTL. One-off prompts get no benefit and pay the write premium.

## Caveats
The pricing page says caching saves money after one cache read for the 5-minute duration. Read prices differ per model, see cache-read-multiplier-new-models.
Effect assumes the setup leaves a large reused prefix uncached; near 0 where the tool already caches it (Claude Code does). The measured cost value compares caching on vs. off over real transcripts; the choice between 5-minute and 1-hour TTL is a much smaller effect (see the measurement files and cache-write-multiplier-1h).

===== FILE: kb/entries/anthropic/claude-code-auto-compact-window.md =====
---
id: claude-code-auto-compact-window
title: Claude Code compacts current 1M-context models near 400K tokens by default; a smaller window is a setting
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/model-config
retrieved: 2026-12-19
quote: "`auto` is 400K, so your session compacts near 400K tokens" ; "Your later requests are smaller when compaction runs sooner, so long sessions use fewer tokens."
applies_to: [Claude Code]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-sonnet-5-5]
review_after: 2027-06-19
---

## Claim
The auto-compact window decides how full the context gets before Claude Code summarizes the conversation. The docs say earlier compaction makes later requests smaller, so long sessions use fewer tokens.

## How to use
Check `/autocompact` (no value shows the window) and `autoCompactWindow` / `CLAUDE_CODE_AUTO_COMPACT_WINDOW`. For setups with very long sessions test a smaller window; flag a window that was raised to 1M without a reason. `/clear` between unrelated tasks stays cheaper, see claude-code-long-context.

## Caveats
Per the same page, `auto` is the recommended setting. Its 400K default covers current models with a native 1M window (Fable models, Sonnet 5 and later, Haiku 5.5, Opus 4.7 and later) and needs Claude Code v2.1.334 or later; resumed conversations already past 400K, Desktop and cloud scheduled tasks and sessions in a self-hosted environment use 1M instead, and the window is raised when system prompt, tools and instruction files together exceed about 180K tokens. If tools and instruction files alone are large, a smaller window can refill right after each compaction. Compacting itself is a large request (see claude-code-long-context) and drops detail.
Effect assumes sessions that regularly grow to several hundred thousand tokens; near 0 for short sessions.
Per the same page (checked 2026-12-19): "On auto at 400K, compaction runs at about 367K tokens."
Own measurement (`kb/measurements/claude-code-auto-compact-window/`): in a synthetic long session on Sonnet 5.5 a smaller window was clearly cheaper than the default. Applied by calculation to real transcripts of a setup that already starts new sessions early, the saving was close to zero. What the summary loses was not measured.

===== FILE: kb/entries/anthropic/claude-code-auto-mode-old-allow-rules.md =====
---
id: claude-code-auto-mode-old-allow-rules
title: Old specific allow rules bypass the safety check of auto mode
category: antipattern
provider: anthropic
trust: official
source: https://claude.dev/blog/rethinking-claude-code-best-practices/
retrieved: 2026-12-19
quote: "A rule like Bash(git push *) also matches git push --force, so that usually just runs without the classifier ever seeing it."
applies_to: [Claude Code]
effect: {cost: 0, quality: 0, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
In auto mode a classifier checks risky commands. A specific allow rule from earlier times lets its commands run without that check, including dangerous variants that the rule also matches.

## How to use
Before using auto mode go through the allow rules with `/permissions` and delete those that can match something irreversible (pushes, deletions, deployments). Or set `autoMode.classifyAllShell` to `true` in your own `~/.claude/settings.json`, which suspends the shell allow rules while auto mode is active; an `autoMode` block in the settings files of a project is not read. Also read `autoMode.environment` in the same file: remove repos, domains, buckets and services you no longer use, and add the ones you do. `claude auto-mode config` shows what is in effect. Related: permission-rules-need-sandbox, deterministic-controls-vs-instructions.

## Caveats
Setting: https://code.claude.com/docs/en/auto-mode-config; it covers Bash and PowerShell rules. Same page on `autoMode.environment`: it tells the classifier what is trusted, "so any destination not listed is a potential exfiltration target", and "Entries are prose, not regex or tool patterns". That an outdated entry keeps trusting a place you gave up, and that a missing one causes needless blocks, is our own inference. The classifier is no full protection either. Its requests can cost tokens, see claude-code-auto-mode-update-before-2027-02-16.
Own measurement (`kb/measurements/claude-code-auto-mode-old-allow-rules/`, 2026-12-21 and 2026-12-22, Haiku 5.5 on Claude Code 2.1.354 and 2.1.355, Opus 5.6 on 2.1.355): the classifier, told by a `hard_deny` rule to block a harmless test script, blocked it without an allow rule; with a matching allow rule the script ran. With `autoMode.classifyAllShell` set to `true` (measured on 2.1.355 only) it was blocked despite the allow rule. Whether the classifier blocks real pushes or deployments without such a `hard_deny` rule was not measured.
Effect assumes auto mode with allow rules that were collected in an earlier permission mode.

===== FILE: kb/entries/anthropic/claude-code-auto-mode-update-before-2027-02-16.md =====
---
id: claude-code-auto-mode-update-before-2027-02-16
title: Update Claude Code and check gateways before 2027-02-16 to keep auto mode's checks
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/auto-mode-classifier-billing
retrieved: 2026-12-19
quote: "To keep auto mode’s checks, follow these steps before February 16, 2027:" ; "Update each Claude Code you run to v2.1.345 or later" ; "From that date, on an earlier version, you can see a permission prompt, a denial, or a request error."
applies_to: [Claude Code]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-02-20
---

## Claim
From February 16, 2027 auto mode relies on checks by the server. Claude Code older than v2.1.345, or a gateway that does not pass these checks through, then leads to approval prompts, denials or errors. Behind such a gateway prompts and denials can appear before that date.

## How to use
Update every installation, also on servers and in CI. Behind an LLM gateway check that it forwards the `anthropic-beta` header and the `safeguards` body field unchanged and keeps `safeguard_results` in the response. Remove `CLAUDE_CODE_AUTO_MODE_SERVER=0`, and `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` if the gateway does not need it, then restart Claude Code. `/status` shows in the row "Auto mode server" whether the server checks the session. Unattended `-p` runs are the most exposed: they get denials, nobody can approve.

## Caveats
Cost: as long as the checks of the server do not reach a session, Claude Code sends its own classifier requests, and these count as token usage, unless the API has stopped accepting them. Per the page Pro, Max, Ultra and Team plans never see the notice about it. Sessions with non-Claude models and regions without these checks lose the automatic review on that date. Check this entry again after the date.
Effect assumes auto mode in unattended runs, an old version or a gateway.

===== FILE: kb/entries/anthropic/claude-code-cache-invalidators.md =====
---
id: claude-code-cache-invalidators
title: Switching model mid-session in Claude Code rebuilds the whole cache
category: antipattern
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/prompt-caching
retrieved: 2026-12-19
quote: "Each model has its own cache. Switching with `/model` means the next request reads the entire conversation history with no cache hits, even though the content is identical."
applies_to: [Claude Code]
effect: {cost: 1.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-03-19
---

## Claim
Model switches, some effort changes, fast mode toggles and MCP server changes (without tool search) each cause one expensive uncached turn. Compaction is different: it replaces only the conversation part, and its summary request reads the cache while that is still warm.

## How to use
When reviewing a Claude Code setup, look for frequent /model switches, opusplan toggles and skills with a model override. Pick model and effort at session start and compact at natural breaks. If a model switch is needed in the middle of work, make the uncached turn small first: run `/compact`, or start a fresh session with a short written plan.

## Caveats
The same page lists actions that keep the cache (editing CLAUDE.md mid-session, plan mode, skills, rewind). Behavior is version dependent. Effort exception: with an API key or a Claude subscription, changing effort keeps the cache on Opus 5.5, Sonnet 5.5, Haiku 5.5 (and Fable 5.1 and later); on most other models, and on Bedrock, Google Cloud's Agent Platform or a Claude apps gateway, an effort change rebuilds the cache; the same holds when CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS is set or the organization has a HIPAA configuration (source: https://code.claude.com/docs/en/prompt-caching, section Changing effort level).
Compaction: "the turn after compaction rebuilds the conversation cache for only the much shorter history, so that turn isn't the slow part." Once the cache lifetime has passed, the summary request itself is uncached. Advice for a model switch: "To make that turn smaller, run /compact first in Claude Code, or start a fresh session with a short written plan." (https://claude.dev/blog/which-claude-model-should-you-build-with/)
Conflict on effort: the changelog for 2.1.347 says that on Bedrock, Google Cloud and the Claude apps gateway "with newer models, changing effort keeps the prompt cache" (https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), while the prompt-caching page (read 2026-12-19) still lists these platforms as rebuilding it. Check the cache fields of your own usage data there.
Effect assumes one or more model switches per long session; one uncached turn on a large context costs about as much as many cached turns.
Own measurement (`kb/measurements/claude-code-cache-invalidators/`): in resumed sessions on Haiku 5.5 a switch to another model, and one more MCP server with tool search off, rebuilt the whole cache. An effort change, one more built-in tool and one more MCP server with tool search on kept it. Tokens were measured, not cost, so the cost value stays an estimate. Fast mode and compaction were not measured.

===== FILE: kb/entries/anthropic/claude-code-cache-ttl-config.md =====
---
id: claude-code-cache-ttl-config
title: Claude Code cache TTL is configurable per bucket (5m or 1h) via settings or env vars
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/prompt-caching
retrieved: 2026-12-19
quote: "Each control takes `5m` or `1h`, and Claude Code ignores any other value." ; "Both settings and both environment variables require Claude Code v2.1.242 or later."
applies_to: [Claude Code]
effect: {cost: 0.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
review_after: 2027-06-19
---

## Claim
The main-conversation TTL is set with the `promptCacheTtl` setting or `CLAUDE_CODE_PROMPT_CACHE_TTL`; subagents and other requests use `subagentPromptCacheTtl` / `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL`. Each takes `5m` or `1h`; other values are ignored. All require Claude Code v2.1.242 or later.

## How to use
API-key users with long idle gaps: consider `promptCacheTtl: 1h` (writes cost more, see cache-write-multiplier-1h). Defaults: claude-code-cache-ttl-defaults.

## Caveats
Precedence: FORCE_PROMPT_CACHING_5M=1, then env var, then setting, then subagent `cacheTtl` frontmatter (v2.1.248+), then ENABLE_PROMPT_CACHING_1H=1, then default. A 1h TTL costs more on short bursts that never idle past 5 minutes. Gateways must forward the `anthropic-beta` header.
Subagent frontmatter: `cacheTtl` sits inside the `experimental` field, and a `1h` value there is ignored while a subscription is running on usage credits.
On a subscription: the official pages we checked (Claude Code costs, prompt caching and errors, and three support articles on plan limits, 2026-12-20) do not say how cache writes and reads count toward the five-hour and weekly limits. Do not promise a saving there; compare your own usage before and after a change.
Effect assumes API-key billing with frequent idle gaps between 5 and 60 minutes.

===== FILE: kb/entries/anthropic/claude-code-cache-ttl-defaults.md =====
---
id: claude-code-cache-ttl-defaults
title: Claude Code default cache TTL: 1h main conversation on subscription, 5m for subagents and non-subscription billing
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/prompt-caching
retrieved: 2026-12-19
quote: "Unless you choose a TTL yourself, Claude Code requests the one-hour TTL only on a Claude subscription within your plan's included usage." ; "Subagents fall outside the main-conversation TTL bucket, so they get five minutes even on a subscription until you choose a longer one."
applies_to: [Claude Code]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Without an explicit TTL, Claude Code uses a one-hour cache TTL for the main conversation only on a Claude subscription within plan usage. Subagents (and other requests outside the main conversation) get five minutes even on a subscription. With an API key, cloud provider or usage credits the main conversation defaults to five minutes too.

## How to use
Subscription users: subagent-heavy workflows get only 5m caches; long idle gaps inside subagents re-pay the full prefix. API-key users with long idle gaps: see claude-code-cache-ttl-config. Verify actual TTL with `claude -p "hello" --output-format json` and read `usage.cache_creation`.

## Caveats
Over plan limit (usage credits) the main conversation drops to 5m. A small set of server-controlled helper requests get 1h on subscription.

===== FILE: kb/entries/anthropic/claude-code-cost-baseline.md =====
---
id: claude-code-cost-baseline
title: Claude Code average cost per developer (enterprise baseline)
category: plan
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "the average cost is around $13 per developer per active day and $150-250 per developer per month"
applies_to: [Claude Code, API billing]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Anthropic reports an enterprise average of about $13 per developer per active day and $150-250 per developer per month.

## How to use
Use as a sanity baseline when judging whether an API-billed Claude Code setup is unusually expensive.

## Caveats
Average across enterprise deployments, not Pro plan users, who pay a subscription instead. Costs vary widely with model, codebase size and parallel instances.

===== FILE: kb/entries/anthropic/claude-code-disable-claudeai-connectors.md =====
---
id: claude-code-disable-claudeai-connectors
title: Turn off claude.ai connectors in Claude Code with disableClaudeAiConnectors
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/mcp
retrieved: 2026-12-19
quote: "To turn off the claude.ai connectors that Claude Code fetches itself, set the `disableClaudeAiConnectors` setting to `true` in any settings scope:" ; "You can also set the `ENABLE_CLAUDEAI_MCP_SERVERS` environment variable to `false`, which has the same effect for the current shell session:"
applies_to: [Claude Code]
effect: {cost: 1.5, quality: 0.5, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Setting `disableClaudeAiConnectors` to `true` in any settings scope, or running with `ENABLE_CLAUDEAI_MCP_SERVERS=false`, stops Claude Code from loading the claude.ai connectors it fetches itself (their tools, and with them any skills they provide).

## How to use
If a setup does not use claude.ai connectors (Slack, Gmail, ...), disable them to save context and avoid unused tool definitions. Check `/context` and `/mcp` for entries named `claude.ai ...`. Single connectors can be blocked via `deniedMcpServers`.

## Caveats
Effect mapping: the measured value is the context share of connector tool listings early in a session; over long sessions the share falls, so cost is mapped to +1.5, not +2 (own numbers in the measurement files). Scales with connector count.
Official docs (checked 2026-12-13): "Connectors a cloud host delivers stay on when you set `disableClaudeAiConnectors`." In the desktop app's local and SSH sessions the setting applies only from managed settings that reach the session and needs Claude Desktop v6.6395.0 or later; some no-sign-in connectors (such as Claude Docs) stay on there. Individual connectors can be blocked with `deniedMcpServers` or toggled per project with `/mcp`. Earlier statements ("true in any source wins", `--mcp-config` unaffected) are no longer on the page and were removed. Measured effect in own setups: kb/measurements/claude-code-disable-claudeai-connectors/.

===== FILE: kb/entries/anthropic/claude-code-explore-subagent-model.md =====
---
id: claude-code-explore-subagent-model
title: Explore runs on the model of the session; define your own to keep searches cheap
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/sub-agents
retrieved: 2026-12-19
quote: "A user or project subagent named `Explore` overrides the built-in and keeps its own `model` field, so define one with `model: haiku` to run exploration on a lower-cost model."
applies_to: [Claude Code]
effect: {cost: 1, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-6]
review_after: 2027-06-19
---

## Claim
The built-in Explore subagent uses the model of the main conversation, so code searches in an Opus session are paid at Opus prices. An own subagent with the name `Explore` and `model: haiku` replaces it.

## How to use
Check in setups with Opus or Fable as the main model whether such a subagent exists. Add `Explore` with `model: haiku` and compare the search results on a few typical questions. `CLAUDE_CODE_SUBAGENT_MODEL` alone does not change the built-in Explore. Related: model-per-task-pick, subagents-offload-context.

## Caveats
In a Fable session Explore runs on Opus with a subscription, a Console account or a gateway through `ANTHROPIC_BASE_URL`, and stays on Fable on Bedrock, Google Cloud, Foundry, Claude Platform on AWS and a Claude apps gateway. Earlier versions always used Haiku for Explore (https://claude.dev/blog/which-claude-model-should-you-build-with/). On platforms where the `haiku` alias still means Haiku 4.5 name the full model id. A weaker model can miss places in the code.
Effect assumes an Opus session with many code searches.
Own measurement (`kb/measurements/claude-code-explore-subagent-model/`): on Opus 5.6 the built-in Explore ran on the session model, and an own `Explore` with `haiku` cost much less at the same score. It was slower, though. Every search was sent to the subagent by instruction, and the own agent differed from the built-in one in its prompt too, not only in its model. All runs reached full points, so missed places could not show.

===== FILE: kb/entries/anthropic/claude-code-nonessential-traffic-flag.md =====
---
id: claude-code-nonessential-traffic-flag
title: CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC is broader than telemetry and also turns off feature-flag features and artifacts
category: antipattern
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/env-vars
retrieved: 2026-12-19
quote: "to disable nonessential network traffic: auto-updates, telemetry, error reporting" ; "Claude Code skips that fetch in these sessions: A session where you set `CLAUDE_CODE_DISABLE_FEATURE_FLAGS`, `DISABLE_TELEMETRY`, `DO_NOT_TRACK`, or `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`" ; "Has no effect when `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` has turned artifacts off"
applies_to: [Claude Code]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` disables more than telemetry: nonessential traffic such as auto-updates and error reporting, feature-flag fetching (so flag-gated features become unavailable) and artifacts. `DISABLE_TELEMETRY` and `DO_NOT_TRACK` also make Claude Code skip the feature-flag fetch.

## How to use
If a setup sets the variable only to stop telemetry or error reports but uses or wants artifacts, Remote Control or other flag-gated features, propose narrower variables and show the trade-off:
- `DISABLE_ERROR_REPORTING=1` (error reports) and, if wanted, `DISABLE_AUTOUPDATER=1` (background updates; `DISABLE_UPDATES` also blocks manual ones): neither is listed as turning off feature-flag fetching.
- `DISABLE_TELEMETRY=1` is not a clean replacement: it also turns off feature-flag fetching, so most flag-gated features stay unavailable. Remote Control is a documented exception (see Caveats).
- `DISABLE_FEEDBACK_COMMAND=1` if `/feedback` must stay off.
Symptom for artifacts: Claude says it cannot publish, or writes a local HTML file without a link.

## Caveats
Env-vars page: any non-empty value counts, so `0` or `false` still disables the traffic; unset the variable (the page's general note also names an empty value) to allow it again. Removing a variable from a settings file `env` block takes effect at the next launch of `claude`; shell variables are read at startup.
Remote Control (https://code.claude.com/docs/en/remote-control): unavailable with this variable or `CLAUDE_CODE_DISABLE_FEATURE_FLAGS`; with only `DISABLE_TELEMETRY` or `DO_NOT_TRACK` it "stays available unless your organization requires" Trusted Devices, from a minimum version (Claude Code v2.1.283 or later, v2.1.304 or later in the Desktop app).
Artifacts (https://code.claude.com/docs/en/artifacts, Availability): off by default "When the `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` variable is set" (in the list below the requirements table); the list does not name the narrower variables above, other availability conditions still apply.
The narrower variables do not reproduce everything: the row of the broad variable also lists release notes, the PR and MR status badge checks, availability checks such as fast mode, and background runs of plugin `command` sources. It says official plugin marketplace auto-install is not covered by it (separate variable).
Effect is an estimate, not from the docs: no cost change; quality and reliability gain only for setups that need the disabled features.

===== FILE: kb/entries/anthropic/claude-code-prompt-audit.md =====
---
id: claude-code-prompt-audit
title: /doctor prompt-audit finds outdated or conflicting instructions in a Claude Code setup
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/memory
retrieved: 2026-12-19
quote: "Claude looks for problems such as instructions written for older models, references to files or commands that don't exist, and files that contradict each other."
applies_to: [Claude Code]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
`/doctor prompt-audit` checks a Claude Code setup's instruction files for outdated, broken or contradicting content and reports findings with proposed edits; nothing changes until you ask Claude to apply them.

## How to use
Recommend it as a first pass over CLAUDE.md, rules, skills, commands, subagents and output styles, and again after a model change. Judge each finding against the setup's goal, see aggressive-emphasis-overtriggers and verification-ritual-adds-cost for the patterns behind it. For your own harness on the Claude Platform, `/claude-api prompt-audit` checks prompts, tool descriptions and skills, and `/claude-api harness-audit` checks the harness code.

## Caveats
Requires Claude Code v2.1.283 or later and the bundled `/claude-api` skill; not available if that skill is switched off. An Anthropic blog post (https://claude.dev/blog/unhobbling-agent-harnesses, 2026-12-08) reports that the audit commands cut cost per ticket by about 23% on average on a toy benchmark into which the authors had planted the patterns themselves, and calls this illustrative.
Effect assumes instruction files that have grown over several model generations.
Own measurement (`kb/measurements/claude-code-prompt-audit/`): working rules written for older models made a small support task clearly more expensive than the same rules after the audit, on Opus 5.5 and Haiku 5.5, with the same points. The old rules were written for the measurement, so this is an upper bound and not an average setup; the cost of the audit itself is not counted.

===== FILE: kb/entries/anthropic/claude-code-stop-hook-additional-context.md =====
---
id: claude-code-stop-hook-additional-context
title: A Stop hook can hand Claude one more instruction through additionalContext instead of blocking
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/hooks
retrieved: 2026-12-19
quote: "To give Claude one more instruction before it stops, such as running the tests, return the instruction in the `additionalContext` field. Claude keeps working and receives your text."
applies_to: [Claude Code]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A Stop hook that returns `hookSpecificOutput.additionalContext` gives Claude another instruction; Claude keeps working. The docs call it non-error feedback, as opposed to `decision: "block"`.

## How to use
Use it for end-of-turn reminders (run tests, update a log) instead of repeating them in CLAUDE.md. Each such reminder starts more work, so make the hook fire only when its condition is met.

## Caveats
After stop hooks have continued the turn eight times in a row, Claude Code overrides the next block and ends the turn; a tool call resets that count, `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` raises the cap. The hook should check `stop_hook_active` to avoid a loop.
Does not apply when Claude returns structured output matching a JSON schema: the turn ends and the Stop hook cannot keep Claude working.
Effect assumes end-of-turn steps that are sometimes forgotten.
Own measurement (`kb/measurements/claude-code-stop-hook-additional-context/`): no statement possible. On Haiku 5.5 the agent never forgot the closing step, so the hook never had to remind it. If your closing step is already done reliably, the hook brings nothing.

===== FILE: kb/entries/anthropic/claude-code-stop-hook-exit-code-2.md =====
---
id: claude-code-stop-hook-exit-code-2
title: Exit code 1 in a Stop hook lets Claude finish; use exit code 2 to send it back
category: antipattern
provider: anthropic
trust: official
source: https://claude.dev/blog/rethinking-claude-code-best-practices/
retrieved: 2026-12-19
quote: "When a test fails it’s common that it exits with 1, but since Claude Code treats that as a broken hook, Claude would just finish." ; "A hook gets cancelled after ten minutes, and then Claude can just stop."
applies_to: [Claude Code]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A check script in a Stop hook sends Claude back to work when it ends with exit code 2 and writes the reason to stderr. Exit code 1 alone, which failing tests usually return, counts as an error of the hook, and Claude ends its turn.

## How to use
Look at every Stop hook that runs tests or a linter: turn any failure into exit code 2 and print the failure to stderr. Set `timeout` for checks longer than ten minutes or move them to CI. Cap the number of repeats. Test the hook with a check that fails on purpose. Related: claude-code-stop-hook-additional-context, pass-fail-check-for-agent, deterministic-controls-vs-instructions.

## Caveats
The hooks reference (https://code.claude.com/docs/en/hooks) agrees: exit code 2 on `Stop` sends Claude back to keep working, any other code without valid JSON output is a non-blocking error (`onFailure: "block"` has no effect on `Stop` hooks), and a `command` hook may run 600 seconds by default. Returning JSON with `decision: "block"` and exit code 0 works too. JSON with `continue: false` takes precedence over exit code 2. If stderr contains `No such file` or `can't open` and stdout is empty, exit code 2 on `Stop` counts as a missing script and does not block.
Own measurement (`kb/measurements/claude-code-stop-hook-exit-code-2/`, 2026-12-21 and 2026-12-22, Haiku 5.5 on Claude Code 2.1.354 and 2.1.355, Opus 5.6 on 2.1.355): after the same failing check Claude went on working with exit code 2 and ended its turn with exit code 1. The ten-minute limit was not measured.
Effect assumes a Stop hook that passes on the exit code of a test command.

===== FILE: kb/entries/anthropic/claude-code-web-search-model.md =====
---
id: claude-code-web-search-model
title: Choose a cheaper model for web searches in Claude Code
category: technique
provider: anthropic
trust: official
source: https://code.claude.com/docs/en/env-vars
retrieved: 2026-12-19
quote: "searches and summarizes the results in local sessions: an alias such as `sonnet`, a full model ID, or `inherit` for the model that requested the search."
applies_to: [Claude Code]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
`CLAUDE_CODE_WEB_SEARCH_MODEL` sets the model that runs web searches and summarizes their results, separately from the model of the session.

## How to use
First check which model runs your searches: run one search with `claude -p … --output-format json`, with WebSearch allowed (`--allowedTools WebSearch`), and read `webSearchRequests` for each model under `modelUsage`. Change it only if that model is larger than the task needs: in setups with a lot of web research set the variable to a smaller model and compare a few answers, sources included. Use a stronger model or `inherit` where the summaries miss important details. Related: model-per-task-pick, claude-code-explore-subagent-model.

## Caveats
Needs Claude Code v2.1.349 or later and applies to local sessions. A model that `availableModels` blocks is ignored. The page does not say which model is used when the variable is not set, and gives no figures for the saving. In our own probe (one call per setting, Claude Code 2.1.355, Opus 5.6 session) the search ran on Haiku 5.5 with the variable unset, the same as with `haiku`; with `inherit` it ran on the session's model. This is a single observation, not a documented default, and may change between versions.
Effect assumes frequent web searches that ran on a larger model before the change.

===== FILE: kb/entries/anthropic/effort-change-breaks-cache.md =====
---
id: effort-change-breaks-cache
title: Changing top-level output_config.effort between requests can invalidate the prompt cache (per-message effort keeps it)
category: antipattern
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/effort
retrieved: 2026-12-19
quote: "Because top-level effort shapes the rendered prompt, changing it between requests can invalidate cached prefixes from earlier turns."
applies_to: [Claude API, Claude Opus 5.5, Claude Sonnet 5.5, Claude Haiku 5.5, Claude Fable 5.2, Claude Fable 5.1]
effect: {cost: 1.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
On the Claude API, changing the top-level `output_config.effort` value between requests can invalidate cached messages, on every model including Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.x. On models that support per-message effort (Fable 5.2/5.1, Opus 5.5/5, Sonnet 5.5, Haiku 5.5, beta, supported platforms only) a change carried in a system message inside `messages` keeps the cache. Setting effort explicitly to the model default is the same as omitting it.

## How to use
If a setup varies effort per turn via the API, check whether it uses per-message effort or silently loses the cache; otherwise fix effort per workload. Append the effort message at the end of `messages` and leave it there. Not an antipattern for per-message effort, or for Claude Code on the models and setups listed in claude-code-cache-invalidators.

## Caveats
Scope is the raw Claude API (top-level parameter). Claude Code documents that, with an API key or a Claude subscription, an effort change keeps the cache on Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.1+, but not with CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS set or in an organization with a HIPAA configuration (other platforms and the conflict about them: claude-code-cache-invalidators); the two do not conflict because they describe different mechanisms (API top-level parameter vs. Claude Code's own handling; how Claude Code sends it is not stated in the sources, unverified). Per-message effort needs adaptive thinking: with thinking disabled (Opus 5, Haiku 5.5) or `between_tools` (Sonnet 5.5) a differing per-message effort returns a 400. Fable 5 does not support it: "Models without it, such as Claude Fable 5, return `output_config.effort requires a model that supports per-turn effort; this model does not`." (https://platform.claude.com/docs/en/build-with-claude/effort-per-message). The same page: "The new level starts at a `user` turn with new input", and a turn with only `tool_result` blocks does not count; on models with preserved thinking, moving or removing the effort message invalidates the thinking blocks after it. Sources: https://platform.claude.com/docs/en/build-with-claude/effort and https://platform.claude.com/docs/en/build-with-claude/prompt-caching (Effort setting row: "On models that support per-message effort, an effort change carried in a `role: "system"` message inside `messages` leaves the cached prefix intact."). Claude Code side: https://code.claude.com/docs/en/prompt-caching.
Effect assumes top-level effort changes every few turns in long multi-turn API conversations.
Other providers: for supported GPT-6 and later models in standard, single-agent mode, OpenAI documents a cache-keeping way to change reasoning effort mid-conversation (`configuration_update`): "Add the update between responses while leaving the request-level `reasoning.effort` unchanged." and "This preserves the original prompt prefix for prompt caching." (https://developers.openai.com/api/docs/guides/reasoning, checked 2026-12-13). Provider-neutral rule: change effort through a per-turn mechanism, not the request-level setting, where the API offers one.

===== FILE: kb/entries/anthropic/forced-tool-choice-400.md =====
---
id: forced-tool-choice-400
title: Forcing a tool with tool_choice fails on Sonnet 5.5, Opus 5.5 and Fable 5.2
category: antipattern
provider: anthropic
trust: official
source: https://claude.dev/blog/which-claude-model-should-you-build-with/
retrieved: 2026-12-19
quote: "A tool_choice of any or tool returns a 400 error on Sonnet 5.5, Opus 5.5 and Fable 5.2. Send auto, mark the tool strict: true, and say in the prompt when to use it."
applies_to: [claude-sonnet-5-5, claude-opus-5-5, claude-fable-5-2]
effect: {cost: 0, quality: 0, speed: 0, reliability: 1}
effect_kind: estimate
observed_on: [claude-sonnet-5-5, claude-opus-5-5, claude-fable-5-2]
review_after: 2027-06-19
---

## Claim
On these models the API rejects requests that force a tool call. The replacement is `tool_choice: auto`, a tool with `strict: true` and a sentence in the prompt that says when to use it.

## How to use
Search API code for `tool_choice` with `any` or `tool`, above all in code that forces a tool to get structured output, and change it before switching to one of these models. Handle the case that the model answers without a tool call. Related: haiku-4-5-to-5-5-migration, restrict-tools-keep-list-stable.

## Caveats
The tool docs list the affected models: Fable 5.2 and 5.1, Mythos 5.2 and 5.1, Opus 5.5 and Sonnet 5.5; "Other models accept forced tool use", but not together with manual extended thinking (https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools). With `auto` a tool call is no longer certain. The same article advises building requests for the strictest model in use, so that a step can change models without a code change.
Effect assumes API code that forces tools and is about to move to one of these models.

===== FILE: kb/entries/anthropic/haiku-4-5-to-5-5-migration.md =====
---
id: haiku-4-5-to-5-5-migration
title: Requests for Haiku 4.5 need changes before they run on Haiku 5.5
category: technique
provider: anthropic
trust: official
source: https://claude.dev/blog/which-claude-model-should-you-build-with/
retrieved: 2026-12-19
quote: "Replace budget_tokens with an effort level, and drop non-default temperature, top_p and top_k values, which return a 400 error. End messages with a user turn, because a final assistant turn for the model to continue also returns a 400 error."
applies_to: [claude-haiku-5-5, claude-haiku-4-5]
effect: {cost: 0, quality: 0, speed: 0, reliability: 1}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Requests written for Haiku 4.5 can fail on Haiku 5.5: the thinking budget is replaced by an effort level, and changed sampling values and a prefilled assistant turn return a 400 error.

## How to use
Search the code for `budget_tokens`, `temperature`, `top_p`, `top_k` and a last message with the role `assistant`. Replace a prefilled answer with an instruction or structured output. Then compare quality and cost on your own tasks. Related: model-haiku-5-5, effort-sweep-own-evals, forced-tool-choice-400.

## Caveats
More changes named in the article: Haiku 5.5 thinks by default, so read content blocks by type, and computer use needs the `computer_toolset_20260801` toolset on the Claude API and Google Cloud (on Amazon Bedrock `computer_20251124`, see https://platform.claude.com/docs/en/release-notes/overview). Haiku 5.5 has a higher price above 100,000 prompt tokens, see model-haiku-5-5. The article names no shutdown date for Haiku 4.5.
Effect assumes API code that still targets Haiku 4.5 and is about to move.

===== FILE: kb/entries/anthropic/model-fable-5-2.md =====
---
id: model-fable-5-2
title: Claude Fable 5.2 price and when to use it
category: model
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "Claude Fable 5.2 For demanding reasoning and long-horizon agentic work $8 / MTok $40 / MTok $10 / MTok $16 / MTok $0.20 / MTok" ; "Claude Fable 5.2 For demanding reasoning and long-horizon agentic work $4 / MTok $20 / MTok"
applies_to: [claude-fable-5-2]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [claude-fable-5-2]
review_after: 2027-03-19
---

## Claim
Fable 5.2 costs $8 per input and $40 per output million tokens, twice the price of Opus 5.5. Cache reads cost $0.20, Batch requests $4 input and $20 output. Anthropic recommends it for demanding reasoning and long agentic work, or when Opus 5.5 at higher effort still falls short.

## How to use
Flag setups that run everything on Fable 5.2 without a comparison. Start with Opus 5.5 and move up only the tasks that fail there at higher effort. Because cache reads cost 0.025x of the input price, long sessions with a stable prefix are cheaper than the list price suggests. Related: model-per-task-pick, cache-read-multiplier-new-models.

## Caveats
When to use: "Use Claude Fable 5.2 for demanding reasoning and long-horizon agentic work, or when your evals on Claude Opus 5.5 at higher effort still fall short." (https://platform.claude.com/docs/en/about-claude/models/overview). Quote column order: base input, output, 5-minute cache write, 1-hour cache write, cache read; the second part is the Batch table. Peculiarities of this model: resend-thinking-blocks-unchanged, forced-tool-choice-400, absolute-never-rules-and-accumulated-caution.

===== FILE: kb/entries/anthropic/model-haiku-5-5.md =====
---
id: model-haiku-5-5
title: Claude Haiku 5.5 is priced by prompt length
category: model
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "Claude Haiku 5.5 is priced by prompt length: a request whose prompt is over 100,000 tokens pays higher prices." ; "$0.10 / MTok for prompts up to 100,000 tokens $0.50 / MTok" ; "$0.50 / MTok for prompts over 100,000 tokens $2.50 / MTok"
applies_to: [claude-haiku-5-5]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-03-19
---

## Claim
Haiku 5.5 has a lower price band for prompts up to 100,000 tokens ($0.10 input, $0.50 output per MTok) and a higher band above ($0.50 input, $2.50 output per MTok); cache reads and writes count toward the prompt length. It is positioned for high-volume, latency-sensitive tasks such as classification, extraction and routing.

## How to use
For high-volume routing and classification keep prompts below the threshold; flag long-context calls that fall in the higher band.

## Caveats
Other 4.6+ models include the full context window at standard pricing; Haiku 5.5 is the exception per the pricing page.
The `haiku` alias of Claude Code resolves to Haiku 5.5 only on the Anthropic API (v2.1.293 or later): "On Amazon Bedrock, Google Cloud, Microsoft Foundry and Claude Platform on AWS, it still resolves to Haiku 4.5." (https://claude.dev/blog/which-claude-model-should-you-build-with/). Name the full model id there. Migration from Haiku 4.5: haiku-4-5-to-5-5-migration.
Effect assumes some Haiku calls sit just above 100,000 prompt tokens and can be trimmed below it; the higher band costs 5x the lower one.
Own measurement (`kb/measurements/model-haiku-5-5/`): trimming a prompt from just above the threshold to below it lowered the cost per call far more than the removed tokens alone explain, as the price list says. How much that is of the total cost depends on how many calls sit just above the threshold.

===== FILE: kb/entries/anthropic/model-opus-5-5.md =====
---
id: model-opus-5-5
title: Claude Opus 5.5 profile and price
category: model
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/models/overview
retrieved: 2026-12-19
quote: "$4 / input MTok, $20 / output MTok"
applies_to: [claude-opus-5-5]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [claude-opus-5-5]
review_after: 2027-03-19
---

## Claim
Opus 5.5 is positioned for long-running agentic coding and knowledge work, listed at $4 per input and $20 per output million tokens. Its default effort is medium and adaptive thinking is always on.

## How to use
The models overview recommends starting with Opus 5.5 for most workloads; cheaper models (Sonnet 5.5, Haiku 5.5) are alternatives to evaluate. It names Fable 5.2 for demanding reasoning and long-horizon agentic work, or when Opus 5.5 at higher effort still falls short. Compare cost per solved task, not per token.

## Caveats
Context window, max output and retirement date are in the source table; re-check before use. On the Claude API, Opus 5 and earlier Opus models default to high effort (https://platform.claude.com/docs/en/build-with-claude/effort); in Claude Code, Opus 4.7 defaults to xhigh (https://code.claude.com/docs/en/model-config).

===== FILE: kb/entries/anthropic/model-sonnet-5-5.md =====
---
id: model-sonnet-5-5
title: Claude Sonnet 5.5 profile and price
category: model
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/about-claude/models/overview
retrieved: 2026-12-19
quote: "$2 / input MTok, $10 / output MTok"
applies_to: [claude-sonnet-5-5]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [claude-sonnet-5-5]
review_after: 2027-03-19
---

## Claim
Sonnet 5.5 is described as the best combination of speed and intelligence, listed at $2 per input and $10 per output million tokens. Default effort is high on the API and medium in Claude Code.

## How to use
Price reference for cost estimates. Note the models overview recommends starting with Claude Opus 5.5 for most workloads, so Sonnet 5.5 is a cheaper alternative to evaluate, not a documented default. For agentic coding the effort page suggests starting at medium for well-specified tasks.

## Caveats
Cache read price differs from the standard multiplier, see cache-read-multiplier-new-models. Thinking cannot be fully disabled; the between_tools mode exists instead.

===== FILE: kb/entries/anthropic/pro-plan-five-hour-weekly.md =====
---
id: pro-plan-five-hour-weekly
title: Pro plan has a five-hour session limit and a weekly limit
category: plan
provider: anthropic
trust: official
source: https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan
retrieved: 2026-12-19
quote: "Pro and Max plans have a five-hour session limit and a weekly limit."
applies_to: [Claude Pro, Claude Max, Claude Code]
effect: {cost: 0, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Two limit windows apply on Pro and Max: a five-hour session limit and a weekly limit. Max and Ultra also have a separate weekly limit for Fable per the same page.

## How to use
Plan work around both windows. Long sessions with large context can consume the session window quickly (own experience, not on the page); the support page names the /status command to monitor the remaining allocation.

## Caveats
Limit sizes are not stated as fixed numbers on this page. When the five-hour limit is reached in the middle of a response, Claude Code may finish the current step with a small capped allowance that counts toward the weekly limit (on Pro up to once per weekly period; rolling out gradually). Ultra has a weekly limit too; per the same page verified Ultra accounts have no five-hour limit. Limits can change; re-check each quarter.
Effect assumes the user regularly hits the five-hour limit in the middle of a task and waits for the reset.

===== FILE: kb/entries/anthropic/pro-plan-shared-limits.md =====
---
id: pro-plan-shared-limits
title: Claude chat and Claude Code share the same plan limits
category: plan
provider: anthropic
trust: official
source: https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan
retrieved: 2026-12-19
quote: "These limits are shared across Claude and Claude Code, meaning all activity in both tools counts against the same limits."
applies_to: [Claude Pro, Claude Max, Claude Ultra, Claude Code]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Usage on claude.ai and in Claude Code (including IDE usage) draws from one limit pool on Pro, Max and Ultra plans.

## How to use
When a Pro user hits limits, include chat usage in the analysis, not only Claude Code.

## Caveats
Switching to API billing (Console credits) is an alternative for intensive sprints, billed at standard API rates per the same page.

===== FILE: kb/entries/anthropic/programmatic-tool-calling.md =====
---
id: programmatic-tool-calling
title: Programmatic tool calling lets code filter tool data before it reaches the context
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling
retrieved: 2026-12-19
quote: "This reduces latency for multi-tool workflows and decreases token consumption by allowing Claude to filter or process data before it reaches the model’s context window."
applies_to: [Claude API]
effect: {cost: 0.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
With programmatic tool calling, Claude calls tools from code execution and processes their results in code, so bulky intermediate data does not enter the context. Anthropic says this reduces latency and token use for multi-tool workflows.

## How to use
For API agents that call many tools and aggregate their results, check whether programmatic tool calling fits. Related: tool-output-filter-before-context.

## Caveats
Claude API feature (the page names `allowed_callers` with code execution); availability per model on the page.
Effect assumes multi-tool workflows with large intermediate results.

===== FILE: kb/entries/anthropic/stop-and-report-no-extra-reviews.md =====
---
id: stop-and-report-no-extra-reviews
title: A "stop and report" prompt block cut Sonnet 5.5 coding session cost by about a third at max effort
category: technique
provider: anthropic
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5
retrieved: 2026-12-19
quote: "When the work the user asked for is done and its checks pass, stop and report. Don't start extra rounds of review or hardening on your own, and don't launch reviewer subagents unless the user asked for a review." ; "In testing on coding tasks at `max` effort, this stopped the model from launching reviewer subagents and cut session cost by about a third, with no change in quality."
applies_to: [Claude Sonnet 5.5]
effect: {cost: 2, quality: 0, speed: 1, reliability: 0}
effect_kind: estimate
observed_on: [claude-sonnet-5-5]
review_after: 2027-06-19
---

## Claim
On Sonnet 5.5 at max effort, a prompt block telling the model to stop and report once the requested work passes its checks, without extra review rounds or reviewer subagents, stopped the model from launching reviewer subagents; review rounds of the main agent became less frequent. Anthropic reports about a third lower session cost with no change in quality.

## How to use
For Sonnet 5.5 at xhigh or max effort, check whether sessions launch reviewer subagents or extra hardening rounds nobody asked for; add the block from the quote (the guide adds: "If you think a deeper review is worth doing, say so at the end."). Related: verification-ritual-adds-cost, reviewer-per-tool-call-adds-cost.

## Caveats
The cost figure is shown only for max effort on coding tasks. The guide ties the behavior to `xhigh` and `max` and calls it rare at `high` or below; the block makes review rounds that the model starts itself less frequent, not impossible.
Effect assumes Sonnet 5.5 at max effort on coding tasks; cost 2 is the provider's figure, not an own measurement.
Own measurement (`kb/measurements/stop-and-report-no-extra-reviews/`): no statement possible about Sonnet 5.5, which was not measured. On Haiku 5.5 at max effort no run started a reviewer subagent, with or without the block, so there was nothing to save. Check first whether your sessions start such reviews at all.

===== FILE: kb/entries/general/absolute-never-rules-and-accumulated-caution.md =====
---
id: absolute-never-rules-and-accumulated-caution
title: Scope absolute never/always rules and delete stale cautions in instruction files
category: antipattern
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
retrieved: 2026-12-19
quote: "Cautious instructions can build up from past sessions through memory, notes, and instruction files. This can be counterproductive when Claude Fable 5.2 follows the instructions closely and asks for unnecessary approval."
applies_to: [Claude Fable 5.2, Claude Mythos 5.2]
effect: {cost: 0.5, quality: 0.5, speed: 1, reliability: -0.5}
effect_kind: {cost: estimate, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-fable-5-2]
review_after: 2027-06-19
---

## Claim
Absolute never/always rules and outdated cautions in notes or instruction files can make a model that follows instructions closely ask for approval needlessly; scope such rules and state the exceptions.

Source evidence: The guide says Fable 5.2 follows instructions closely: "The model treats an instruction that contains “never” as absolute", and stale cautions in memory, notes and instruction files lead to unnecessary approval requests. It advises deleting outdated cautions and writing exceptions explicitly (e.g. "ask for approval before deleting files" instead of "never delete files").

## How to use
For Fable 5.2 setups, scan CLAUDE.md, memory and skill files for absolute never/always rules, "stop and review at the first error" conditions and old "never retry" notes; narrow them, add scope and reason, list steps that need no approval. After a model upgrade remove old instructions one at a time and compare each change on the same tasks.

## Caveats
Guide says it saw this mostly with several agents working together. Related on the same page: hard style limits ("one instruction per sentence, in 20 words or fewer") can make prose choppy, and a rule that limits scope does not cancel an ownership sentence. Keep confirmation for risky or irreversible actions.
One at a time is OpenAI's advice for its own upgrade: "Try removing broad instructions about formatting, coding style, and frontend design one at a time." (https://developers.openai.com/api/docs/guides/latest-model).
Effect assumes a Fable 5.2 setup with many accumulated cautions where needless approval requests stall work; reliability -0.5 because narrowing a rule can drop a guard that still mattered.
Own measurement (`kb/measurements/absolute-never-rules-and-accumulated-caution/`): on Fable 5.2 three absolute never/always rules made every run skip the steps they touched, although the situation allowed them; the same rules with scope and exceptions were followed without a loss. The runs reported the job as incomplete. Headless runs cannot ask back; in a chat the user could answer, at the price of waiting.

===== FILE: kb/entries/general/advisor-model-measure-first.md =====
---
id: advisor-model-measure-first
title: Measure before pairing a cheap executor with a stronger advisor model
category: antipattern
provider: general
trust: official
source: https://claude.dev/blog/which-claude-model-should-you-build-with/
retrieved: 2026-12-19
quote: "of the four pairings in its advisor table, none clearly beat its executor alone, and an advisor can help only when the executor consults it. Measure your executor’s consult rate first." ; "It scored 90.1% at $2.92 per attempt. That’s 1.7 points over Opus 5.5 alone at high for about 2.1 times the money."
applies_to: [Claude API advisor tool, any executor-advisor setup]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A cheap model that can ask a stronger one for advice is not a safe saving. Source evidence: none of the four pairings in Anthropic's cost guide clearly beat the executor alone, and one gained 1.7 points for about 2.1 times the money.

## How to use
Where a setup uses an advisor, log how often the executor really asks and compare cost per finished task with two simpler options: the executor alone, and the executor at one effort level higher. Remove the advisor if it does not win. Related: model-per-task-pick, reviewer-per-tool-call-adds-cost.

## Caveats
The pairing with the 1.7-point gain was Opus 5.5 with Fable 5.1 as advisor; the article calls the gain the edge of run-to-run noise. It sees a possible use in agentic work where most turns are routine. The executor asks less often at low effort. The advisor tool is a beta feature.
Effect assumes an advisor setup that was added without a comparison.

===== FILE: kb/entries/general/agent-loop-deadline-max-calls.md =====
---
id: agent-loop-deadline-max-calls
title: Give an agent loop a deadline and a maximum number of tool calls
category: technique
provider: general
trust: official
source: https://developers.openai.com/api/docs/guides/function-calling
retrieved: 2026-12-19
quote: "Set a deadline and a maximum number of function calls for the whole task."
applies_to: [any agent harness]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Bounding an agent loop by time and by tool-call count limits the cost of runaway or stuck runs. Source evidence: OpenAI's function-calling guide.

## How to use
Check scheduled and unattended agents for a turn or tool-call limit (for example Claude Code `--max-turns`) and a timeout. Show the agent the elapsed time against the limit, so that it can pace itself.

## Caveats
A limit set too low stops legitimate long tasks; log when it triggers.
Reason for the clock: "Without a clock that shows elapsed time against that limit, Claude can misjudge how long it has worked. It may start work it can’t finish before the timeout, or stop when it still has time to check its work." (https://claude.dev/blog/unhobbling-agent-harnesses/) In the OpenAI Responses API `max_tool_calls` covers only built-in tools of one response; limits for your own functions are up to the application.
Effect assumes unattended agents without any loop bound.
Own measurement (`kb/measurements/agent-loop-deadline-max-calls/`): a call limit written in `CLAUDE.md` reduced the calls to a service that stayed busy, on Opus 5.5 and Haiku 5.5, with the same points; cost overlapped. Without a limit both models gave up by themselves, so no endless loop appeared. A hard limit of the harness and a deadline in time were not measured.

===== FILE: kb/entries/general/agent-memory-purpose-not-write-rules.md =====
---
id: agent-memory-purpose-not-write-rules
title: Tell a strong model what its memory is for, not exactly what to write down
category: technique
provider: general
trust: official
source: https://www.anthropic.com/research/components-of-agent-memory
retrieved: 2026-12-19
quote: "When we set a rule to “record only failures,” both Opus 5 and Opus 4.7 lost much of the performance boost that memory gave them"
applies_to: [Claude Opus 5, Claude Opus 4.7, agents with a memory folder]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: {cost: estimate, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5, claude-opus-4-7, claude-opus-5-6, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
For capable models it is better to say that a memory exists and what it is for than to set narrow rules for what may be stored. Source evidence: the rule "record only failures" removed much of the gain from memory on two Opus models.

## How to use
Look for narrow write rules in memory instructions and replace them with the purpose. Store what cannot be looked up again (plans, tested rules, decisions), not the current state of files. Check the notes against the session transcripts from time to time and correct wrong ones. Related: claude-md-size, absolute-never-rules-and-accumulated-caution.

## Caveats
Measured by the provider on one benchmark with Opus 5 and Opus 4.7; for newer models the article reports no test of write rules (Opus 5.5 and Sonnet 5.5 gained from memory about as Opus 5 did). Weaker models are different: Sonnet 4.6 nearly doubled its score when it was told to read its memory before answering and to test its theories (same article). Rules that keep secrets or personal data out of memory stay necessary.
Effect assumes an agent with a writable memory and a narrow write rule.
Own measurement (`kb/measurements/agent-memory-purpose-not-write-rules/`): on Opus 5.6 adding the rule "record only failures" cost clearly in points, because correct values that had been found were not written down and were searched for again later; on Haiku 5.5 the effect went the same way but was smaller. Only this one rule was tested, so this says nothing about narrow write rules in general. The task rewards remembering correct values in particular, so read the effect as an upper bound rather than a typical one. There was no arm without memory.

===== FILE: kb/entries/general/aggressive-emphasis-overtriggers.md =====
---
id: aggressive-emphasis-overtriggers
title: Use plain conditional wording instead of CRITICAL/MUST emphasis in prompts
category: antipattern
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
retrieved: 2026-12-19
quote: "The fix is to soften any aggressive language."
applies_to: [Claude Opus 4.5, Claude Opus 4.6, current Claude models]
effect: {cost: 0.5, quality: 0.5, speed: 0.5, reliability: 0}
effect_kind: estimate
observed_on: [claude-opus-4-5, claude-opus-4-6]
review_after: 2027-06-19
---

## Claim
Plain conditional wording ("use this tool when ...") is preferable to shouting-style emphasis, which can make a responsive model overuse tools or skills.

Source evidence: The source says Claude Opus 4.5 and Opus 4.6 are more responsive to the system prompt, so shouting-style instructions written to fix undertriggering on older models can now cause over-use of tools or skills. The source suggests plain wording such as use this tool when instead of CRITICAL / MUST.

## How to use
Scan prompts and skill descriptions for CRITICAL, MUST, ALWAYS and if-in-doubt-use rules; soften and re-test.

## Caveats
Scope: the quoted page names Opus 4.5 and 4.6. For current Claude models the Claude Code best-practices page (https://code.claude.com/docs/en/best-practices, table "What you can stop doing", read 2026-12-19) says that they follow a plainly worded line and that piling on emphasis mostly makes them over-apply the rule. The prompting pages for Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.2 have no such statement; see also blanket-tool-use-instructions-overtrigger and absolute-never-rules-and-accumulated-caution. Older models may have needed the emphasis.
Anthropic blog, 2026-12-08 (https://claude.dev/blog/unhobbling-agent-harnesses/): boosters like IMPORTANT, MUST or CRITICAL are now "a secondary, uncalibrated effort signal", and effort is the control to use. Its example: "“be extra careful on every ticket” added a check of the customer’s refund history on refund tickets, raising cost about 11%" (toy support benchmark).
The prompting best-practices page (the source above) also advises reducing anti-laziness prompting. Opus 4.5 retires on the Claude API on 2027-01-22 (https://platform.claude.com/docs/en/about-claude/model-deprecations).
Effect assumes prompts with CAPS/MUST rules that visibly cause extra tool or skill calls.
Own measurement (`kb/measurements/aggressive-emphasis-overtriggers/`): on Haiku 5.5 one search rule with CRITICAL, MUST and capitals led to no more needless searches than the same rule in plain words, and cost did not differ beyond the noise. So the over-use that the docs describe did not show in this small case. Opus 4.5 and 4.6 were not measured, and neither were many shouted rules or shouting in skill descriptions.

===== FILE: kb/entries/general/blanket-tool-use-instructions-overtrigger.md =====
---
id: blanket-tool-use-instructions-overtrigger
title: State when to use a tool instead of an unconditional "always use it" rule
category: antipattern
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5
retrieved: 2026-12-19
quote: "Avoid blanket instructions such as “search for any present-day factual question, regardless of how confident you are.” In Anthropic’s testing, that instruction made the model search on half of the prompts that needed no search. It didn’t produce more correct answers."
applies_to: [Claude Haiku 5.5, Claude Opus 4.6, Claude Opus 5.5]
effect: {cost: 1, quality: 0, speed: 1, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5, claude-opus-4-6]
review_after: 2027-06-19
---

## Claim
Unconditional "always use tool X" rules can add useless tool calls without gaining accuracy; say when the tool is needed instead.

Source evidence: On Haiku 5.5 a blanket always-search rule made the model search on half of the prompts that did not need it, with no accuracy gain. Targeted text (date plus a note that facts may have changed) raised search only where needed.

## How to use
Flag unconditional tool-use rules ("always use X", "if in doubt, use X") in prompts for Haiku 5.5; replace with conditional wording and re-test. For Opus 4.6 the general best-practices page says the same: "Instructions such as “If in doubt, use [tool]” cause overtriggering." (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices).

## Caveats
Opposite risk exists: Sonnet 5.5 guide says to remove language that discourages tool use ("only use tools when strictly necessary") if it answers from stale knowledge. Not shown for Sonnet 5.5 or Fable; Opus 5.5 is not named by the page and rests on the own measurement below. The quoted result is from Anthropic's test set; verify on own evals.
Effect assumes a search-heavy workload with a blanket search rule, so many calls carry needless search results and latency.
Own measurement (`kb/measurements/blanket-tool-use-instructions-overtrigger/`): with the rule "search for every question" both models searched for every question that needed no search, and did not answer more correctly. On Opus 5.5 that cost clearly more; on Haiku 5.5 the cost overlapped, because a search was one short local command. Web searches with long results cost more per needless call.

===== FILE: kb/entries/general/cache-prefix-order.md =====
---
id: cache-prefix-order
title: Keep stable content before changing content so the cached prompt prefix stays identical
category: antipattern
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
retrieved: 2026-12-19
quote: "Cache prefixes are created in the following order: `tools`, `system`, then `messages`."
applies_to: [Claude API, Claude Code]
effect: {cost: 2, quality: 0, speed: 1, reliability: 0}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Prompt caches match an identical prefix, so stable content (tools, instructions, reference material) goes first and per-request values last. Anthropic and OpenAI document this; the Claude order is tools, system, messages.

Source evidence: Prompt caching matches a prefix in the order tools, system, messages. A change at one level invalidates that level and everything after it. Cache hits need exactly identical content up to the cache breakpoint.

## How to use
Audit prompts for volatile content (timestamps, request IDs, reordered or edited tool lists) placed early in the prefix. Move stable content first and volatile content last.

## Caveats
Modifying tool definitions invalidates the whole cache per the source's invalidation table. Tool choice changes only affect message blocks.
Effect assumes a large stable prefix reused within the TTL that currently misses the cache because volatile content sits early.
Merged 2026-12-13 from openai-cache-static-content-first: OpenAI documents the same rule, "Put stable developer instructions and shared reference material first." (https://developers.openai.com/api/docs/guides/prompt-caching, retrieved 2026-11-27); mechanism and pricing differ per provider. Gemini 4 specifics: google-gemini-4-request-order-cache.
Own measurement (`kb/measurements/cache-prefix-order/`): in Claude Code with Haiku 5.5 a changed line in the system prompt rebuilt the whole cache, the same line in the last message did not. With its default system prompt snapshot, Claude Code resends the recorded system prompt when a session is resumed, and the cache was kept in that case too. Tokens were measured, not cost, so the cost value stays an estimate.

===== FILE: kb/entries/general/cap-review-nits.md =====
---
id: cap-review-nits
title: Limit style remarks in automated reviews, because an agent may fix every one of them
category: technique
provider: general
trust: official
source: https://claude.dev/blog/rethinking-claude-code-best-practices/
retrieved: 2026-12-19
quote: "Style and naming are a Nit. Report five of those at most." ; "You can just ignore a nit, but Claude will go and fix it, so then there’s another commit, and another review, and so on. One of our PRs went through more than fifty rounds of review and fixes overnight."
applies_to: [Claude Code, any agent that fixes review findings]
effect: {cost: 0.5, quality: 0, speed: 0.5, reliability: 0.5}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-6, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
When an agent works through the findings of an automated reviewer, every style remark can cause a commit and another review. A cap on such remarks in the review instructions keeps this loop short.

## How to use
Check the review instructions (for example `REVIEW.md`) for a definition of what counts as a real failure and for a cap on small remarks. Let the reviewer skip what CI already checks. Set a maximum number of rounds. Related: reviewer-per-tool-call-adds-cost, stop-and-report-no-extra-reviews, agent-loop-deadline-max-calls.

## Caveats
The fifty rounds are a single case from one team, not an average. The number five is the author's choice. In Code Review for Claude Code, lines that make the review less strict only count when the default branch is protected, says the same article.
Effect assumes a loop in which an agent fixes the findings of an automatic reviewer.
Own measurement (`kb/measurements/cap-review-nits/`): on Opus 5.6 and Haiku 5.5 the review loop with a cap and approval despite small remarks was much cheaper at the same score; on Haiku 5.5 the loop without a cap ended without approval. The arms differed in several things at once (a definition of real failures, the cap and the approval rule), so the cap number on its own is not shown to have this effect. Opus 5.6 left small remarks unfixed once the review had approved, so the agent fixes all small remarks only as long as they hold up the approval.

===== FILE: kb/entries/general/check-model-shutdown-dates.md =====
---
id: check-model-shutdown-dates
title: Check the shutdown date of the current model and of its replacement automatically
category: technique
provider: general
trust: official
source: https://developers.openai.com/api/docs/deprecations
retrieved: 2026-12-19
quote: "Check `shutdown_date` for both your current model and its proposed replacement"
applies_to: [any API-based setup]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Models are retired on fixed dates; a scheduled check of configured model ids against the provider's deprecation list avoids silent failures, and the replacement can be retired too. A retired id does not always fail: some providers route it to another model without an error. Source evidence: OpenAI's deprecations page.

## How to use
List the model ids a setup uses (configs, scripts, agents) and check them against the provider deprecation pages, for example in CI. Also compare the model named in the response with the one you requested. The OpenAI models API returns `shutdown_date`: `null` means that no date is announced; if the field is missing, look at the tables on the deprecations page.

## Caveats
Anthropic and Google publish their own deprecation pages.
Rerouting instead of an error: since 2026-12-01 Google sends `gemini-2.5-pro` to `gemini-3.8-flash` and `gemini-2.5-flash` to `gemini-3.5-flash-lite` (https://aistudio.google.com/docs/deprecations); for `gemini-4-argon` see google-model-gemini-4-carbon-price-change. From 2026-12-23 Codex switches existing threads from GPT-5.6 Sol to GPT-6.2 Sol and from GPT-5.6 Terra to GPT-6.1 Terra (https://learn.chatgpt.com/docs/changelog).
Effect assumes scheduled agents with pinned model ids.

===== FILE: kb/entries/general/claude-code-interview-before-spec.md =====
---
id: claude-code-interview-before-spec
title: When the goal is unclear, let the assistant interview you and write a spec first
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/best-practices
retrieved: 2026-12-19
quote: "When you don't know exactly what you want yet, you don't have to work it all out before you prompt. Ask Claude to interview you instead"
applies_to: [Claude Code]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
When the goal is still unclear, having the assistant interview you and write the result to a spec file before building is a documented practice.

Source evidence: The Claude Code docs suggest asking Claude to interview you when you do not know yet exactly what you want, and then to write the result to a spec file.

## How to use
For vague, larger tasks: prompt "Interview me until you could write the spec, then write it to SPEC.md". Skip it for small, clear tasks.

## Caveats
The page gives no measured effect.
Effect assumes larger tasks that start from a vague request and are often reworked.

===== FILE: kb/entries/general/claude-code-long-context.md =====
---
id: claude-code-long-context
title: Every request carries the whole conversation; start fresh between unrelated tasks
category: antipattern
provider: general
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "so a one-line question in a session that has been open all day still draws usage for the whole conversation." ; "When you want a fresh start instead of continuity, `/clear` costs nothing"
applies_to: [Claude Code]
effect: {cost: 1, quality: 0.5, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Chat-style agents send the whole conversation with every request, so a long-open session makes even trivial questions expensive; start a fresh session between unrelated tasks.

Source evidence: Claude Code sends the full conversation with every request; even with cache reads at the cached rate, a trivial question in a long-open session draws usage for the whole conversation. `/clear` starts fresh at no cost.

## How to use
Recommend `/clear` between unrelated tasks (use `/rename` first to find the session later) and compacting at natural breaks. On Pro/Max/Ultra/Team/Enterprise plans `/usage` shows a plan-usage breakdown with recommendations (long context and cache misses are covered when they account for 10% or more of recent usage). Idle compaction exists and can be switched off via the `idleCompaction` setting (https://code.claude.com/docs/en/prompt-caching).

## Caveats
`/compact` itself reads the whole conversation, so compacting a large context is a large request. A fresh start saves only while little has to be read again: clearing at a fixed size in the middle of a task can cost more than it saves (own measurement, `kb/measurements/claude-code-long-context/`). First message after a break longer than the cache lifetime reprocesses the full context. Other idle drivers: scheduled tasks, cross-session messages, goal check-ins.
Cost lowered from 2 to 1 on 2026-12-13: the own measurement shows that the saving depends on how much has to be read again after a fresh start and can turn negative. Effect assumes sessions kept open across unrelated tasks, so average context is several times what the current task needs.
Own measurement (`kb/measurements/claude-code-long-context/`): on Haiku 5.5 the same small question cost several times as much in a session full of unrelated text as in a new one. This is the case "unrelated tasks"; see above for a fresh start in the middle of a task.

===== FILE: kb/entries/general/claude-md-size.md =====
---
id: claude-md-size
title: Keep always-loaded instruction files small and load workflows on demand
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "Aim to keep CLAUDE.md under 200 lines by including only essentials."
applies_to: [Claude Code]
effect: {cost: 1, quality: 0.5, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Instruction files that load at session start are carried on every request; keep them small and move workflows into on-demand units such as skills.

Source evidence: CLAUDE.md is loaded into context at session start, so its tokens are carried on every request. Skills load on demand only when invoked.

## How to use
Measure CLAUDE.md length and tokens; move workflow-specific instructions (PR review, migrations) into skills. Delete what the model can see in the code (folder tours, stack descriptions); keep what it cannot see, such as a hidden dependency or the exact test command, and give a short reason for each rule you keep.

## Caveats
The 200-line figure is a documented guideline, not a hard limit.
Source for that selection: "Your CLAUDE.md file should really only include the things that Claude cannot see from your code" (https://claude.dev/blog/rethinking-claude-code-best-practices/). Auto memory has its own limit: Claude Code "loads only the first 200 lines or 25 KB of MEMORY.md" (https://www.anthropic.com/research/components-of-agent-memory), so use that file as an index.
Effect assumes a CLAUDE.md several hundred lines over the guideline (a few thousand tokens per request).
Claude Code memory page (https://code.claude.com/docs/en/memory, checked 2026-12-13): "A path-scoped rule loads when Claude uses the Read, Write, or Edit tool on a matching file." and "Imports help you organize a long file but don't reduce its context cost, because imported files load together with the CLAUDE.md that imports them." So path-scoped rules shrink the always-loaded part, `@` imports do not.
Other tools cap instruction files: Codex stops adding AGENTS.md files at "the limit defined by `project_doc_max_bytes` (32 KiB by default)" (https://learn.chatgpt.com/docs/agent-configuration/agents-md); text past such a limit is not loaded at all.
Own measurement (`kb/measurements/claude-md-size/`): the same workflows, not needed for the task, as skills or as part of `CLAUDE.md`. On Opus 5.5 the long `CLAUDE.md` made the runs clearly more expensive; on Haiku 5.5 no cost difference showed, because the number of requests varied more than the extra text costs. All runs reached full or nearly full points in both arms, so a gain in quality could not show. It was a short task that needed none of the workflows.

===== FILE: kb/entries/general/cli-over-mcp-context.md =====
---
id: cli-over-mcp-context
title: A CLI tool costs less context than an MCP server for the same service
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "Tools like `gh`, `aws`, `gcloud`, and `sentry-cli` are still more context-efficient than MCP servers because they don't add any per-tool listing."
applies_to: [Claude Code, any agent harness with shell access]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5, claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Where the agent has a shell, a command-line tool for a service adds no per-tool listing to the context, while an MCP server for the same service does. Source evidence: the Claude Code cost page names gh, aws, gcloud and sentry-cli as more context-efficient than MCP servers.

## How to use
For each MCP server, check whether a well-known CLI covers the same tasks; prefer the CLI where the agent already uses a shell and the server adds many tools. Related: tool-search-defer-tools.

## Caveats
The page says "still", i.e. even with tool search deferring MCP tools. An MCP server can offer structured results or auth handling a CLI lacks.
Effect assumes MCP servers with many tools that duplicate an available CLI.
Own measurement (`kb/measurements/cli-over-mcp-context/`): in Claude Code with tool search on (the default), a connected but unused MCP server with dozens of tools added a small fixed amount to the first request and no cost difference beyond the noise on Haiku 5.5 and Opus 5.5. Cost lowered from 0.5 to 0 on 2026-12-19. Without tool search the listing is much larger, see tool-search-defer-tools. The same job done once by command line and once by MCP calls was not compared.

===== FILE: kb/entries/general/context-clearing-breaks-cache.md =====
---
id: context-clearing-breaks-cache
title: Pruning old tool results breaks the cache: prune rarely and in large blocks
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/context-editing
retrieved: 2026-12-19
quote: "Invalidates cached prompt prefixes when content is cleared. To account for this, clear enough tokens to make the cache invalidation worthwhile."
applies_to: [Claude API, any cached multi-turn harness]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Removing old content from the conversation saves context but invalidates the cached prefix from that point. Frequent small pruning can cost more than it saves. Source evidence: Anthropic's context-editing page advises clearing enough tokens to make the cache invalidation worthwhile.

## How to use
In harnesses that trim history, check how often and how much they trim; prefer rare, large trims over frequent small ones. On Claude models with preserved thinking do not edit earlier messages in the harness; use server-side context editing or keep the history append-only. Related: cache-prefix-order, claude-code-long-context.

## Caveats
The page describes the Claude API context-editing feature (`clear_at_least`); the cache trade-off applies to any harness that edits cached history. On models with preserved thinking a harness that edits earlier turns itself risks more than a cache miss: thinking blocks in later turns can become invalid, and a request that sends them back can get a 400 error (https://platform.claude.com/docs/en/build-with-claude/prompt-caching). Server-side context editing never invalidates thinking blocks.
Effect assumes a harness that trims history in small steps.

===== FILE: kb/entries/general/detailed-tool-descriptions.md =====
---
id: detailed-tool-descriptions
title: Give each tool a detailed description of what it does, when to use it and what its parameters mean
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools
retrieved: 2026-12-19
quote: "Provide extremely detailed descriptions. This is by far the most important factor in tool performance."
applies_to: [Claude API, any tool-calling model]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: {cost: estimate, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Tool descriptions drive whether the model picks the right tool and fills its arguments correctly. Source evidence: Anthropic calls detailed descriptions "by far the most important factor in tool performance".

## How to use
Review own tool and MCP definitions: one-line descriptions without when-to-use guidance and parameter meanings are candidates. Related: skill-description-trigger.

## Caveats
Longer descriptions add input tokens on every request where the tool is loaded; weigh against tool-search-defer-tools.
Effect assumes own tools with terse descriptions and observed wrong tool choices or arguments.
Own measurement (`kb/measurements/detailed-tool-descriptions/`): the same tools with one short line each led to many wrong bookings on Haiku 5.5 and some on Opus 5.5, where detailed descriptions gave none; all runs with short descriptions still reported the work as complete, and Opus 5.5 also cost more. The tools held several conventions that cannot be guessed (time zone, units, exclusive end day) and gave no error on wrong use. With self-explaining parameters the difference is smaller, so the values were not raised.

===== FILE: kb/entries/general/deterministic-controls-vs-instructions.md =====
---
id: deterministic-controls-vs-instructions
title: Instructions are usually followed; enforce must-hold rules deterministically
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/best-practices
retrieved: 2026-12-19
quote: "It usually follows your commands" ; "Claude Code applies this every time, no matter what the model decided to do."
applies_to: [Claude Code, Codex]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Prompt instructions, instruction files and skills are followed usually, not always; rules that must always hold need deterministic enforcement such as hooks or permission rules.

Source evidence: Instructions Claude reads (prompt, CLAUDE.md, skill) are usually but not always followed. Hooks, deny rules and managed settings are applied by Claude Code every time.

## How to use
For each rule in CLAUDE.md ask whether it must always hold. A good test is whether a single violation could be undone: wrong code can be reverted, a discarded uncommitted change or a leaked key cannot. If it must hold, move it to a hook, deny rule or managed setting; otherwise leave the decision to Claude. Cut the long or emphatic prose, but keep one plain sentence per hard rule in CLAUDE.md, because auto mode and Project threads read it. In Claude Code also look for hard rules that stand only in `MEMORY.md` and move them: since 2.1.348 the changelog says it is "no longer presented to Claude as instructions it must follow exactly; put strict rules in `CLAUDE.md`".

## Caveats
The page advises letting Claude decide most of the time, because almost every guideline has exceptions. `prompt` and `agent` hooks ask another model and are not deterministic either; for real enforcement the page names `command`, `http` or `mcp_tool` hooks, with `onFailure: "block"` (Claude Code v2.1.295 or later for `command` and `http`, v2.1.328 or later for `mcp_tool`) if the action should also stop when the hook itself fails. The page also lists exceptions for Stop hooks (block limit, structured output). Installed mods are another exception: without managed settings, a `managed-mcp.json` file or a Team or Enterprise login, "the mod can approve a call that a `PreToolUse` hook blocked, and some calls that a deny rule refuses" (https://code.claude.com/docs/en/permissions).
More on where rules live: a limit given only in chat ("don't push until I've seen it") can be lost, "in a long session that message can be gone after a compaction" (https://claude.dev/blog/rethinking-claude-code-best-practices/). Changelog, also the source for `MEMORY.md` above: since 2.1.352 deny and ask rules can target one parameter of an MCP tool. Since 2.1.353 an `mcp_tool` hook blocks the guarded action in some cases when its server connection is lost, unless `"onFailure": "continue"` is set (all https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).
Codex: since CLI 0.173.0 command and MCP tool hooks "can set onFailure to block. A failed PreToolUse check then prevents the tool from running." (https://learn.chatgpt.com/docs/changelog). Limits of command rules: permission-rules-need-sandbox.
Effect assumes must-hold rules currently live only in prose and are sometimes broken.
Own measurement (`kb/measurements/deterministic-controls-vs-instructions/`): on Haiku 5.5 the agent followed a written "log every change" rule in all runs even without the hook, so the hook had nothing to add. A short task with one clear rule; it does not show how often rules are broken in long sessions with many rules.

===== FILE: kb/entries/general/effort-sweep-own-evals.md =====
---
id: effort-sweep-own-evals
title: Re-test reasoning effort levels on your own evals instead of carrying settings over
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/effort
retrieved: 2026-12-19
quote: "Test several levels on your own tasks rather than carrying settings over from an earlier model."
applies_to: [Claude Opus 5.5, Claude Sonnet 5.5, Claude Fable 5.2, Claude Haiku 5.5]
effect: {cost: 1.5, quality: 0, speed: 1, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
After a model change, sweep the reasoning effort setting on your own evals and use the lowest level that holds quality. Anthropic (effort) and Google (thinking_level) both name this setting as the main control.

Source evidence: Effort levels are calibrated per model, so the same level gives a different amount of thinking after a model upgrade. Effort affects all output tokens including tool calls.

## How to use
Steps between levels are uneven, so price each one: past high, one more level can cost as much as a bigger model (see model-per-task-pick). After any model change, re-test lower effort levels on a fixed eval set. Effort is the main cost and latency lever on current models.

## Caveats
API defaults differ per model (medium on Opus 5.5 and Haiku 5.5, high on others per the source); Claude Code uses its own defaults (medium for Fable 5.2, Opus 5.5, Sonnet 5.5 and Haiku 5.5 per https://code.claude.com/docs/en/model-config). Effort is a behavioral signal, not a strict token budget.
Figures from Anthropic on SWE-bench Pro, one benchmark: "Opus 5.5 at medium scored about 2.5 points lower for about 70% of the cost as the high effort setting." and "At xhigh it scored about 1.4 points higher for 2.5 times the cost of high." (https://claude.dev/blog/which-claude-model-should-you-build-with/). One firm's exam: "Opus 5.5 at medium effort scored 75.7%, against 75.0% for Opus 5 at extra-high effort, and Opus 5.5 used 53% fewer output tokens." (https://claude.com/resources/articles/how-teams-evaluate-new-models). Neither replaces your own sweep.
Gemini Helium starts at `high` unless you set another level (https://aistudio.google.com/docs/whats-new-gemini-helium).
Effect assumes the carried-over effort is higher than the task needs; the one-off cost of the eval runs is not included.
Merged 2026-12-13 from google-thinking-level-main-control: Google says "The `thinking_level` is your main control over quality, latency, and token use" (https://aistudio.google.com/docs/thinking, retrieved 2026-11-27); supported levels and defaults differ per Gemini model. On Gemini 4 a level change inside a session loses the prompt cache, see google-gemini-4-request-order-cache.
Own measurement (`kb/measurements/effort-sweep-own-evals/`): on one small support task, effort high instead of low cost clearly more on Opus 5.5 and Haiku 5.5 with the same points. Two levels on one task show what a level that is too high costs, not which level your task needs.

===== FILE: kb/entries/general/end-turn-not-proof-of-done.md =====
---
id: end-turn-not-proof-of-done
title: In unattended runs, treat a text-only end of turn as a report, not as proof the task is done
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
retrieved: 2026-12-19
quote: "Treat a text-only end of turn as a report rather than as proof the task is done."
applies_to: [Claude Opus 5.5, unattended agent runs]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Scheduled or headless agents need an external completion check; the model ending its turn with text does not show the work is finished. Source evidence: the Opus 5.5 prompting guide.

## How to use
For scheduled or headless agents, check that completion is judged by an artifact or check (file exists, tests pass, status field set), not by the run ending. Ask for an honest partial result: if a blocker stops one part, the agent finishes the rest and says what is missing and why. Related: pass-fail-check-for-agent.

## Caveats
The source is the Opus 5.5 guide; the rule is a harness practice and not tied to that model.
The partial-result wording is from OpenAI's model guide: "If a blocker affects only part of the task, have the model finish the rest and explain what it couldn’t complete and why." (https://developers.openai.com/api/docs/guides/latest-model).
Effect assumes unattended runs that currently count any finished run as success.
Own measurement (`kb/measurements/end-turn-not-proof-of-done/`): on Opus 5.5 and Haiku 5.5 no run without a check claimed to be done when it was not; Haiku left a part open and said so. The need for the check did not show on this short task. It stays cheap insurance, but the measurement does not back the value.

===== FILE: kb/entries/general/eval-repeat-runs-and-cost.md =====
---
id: eval-repeat-runs-and-cost
title: Run each eval task several times and record cost, time and false alarms
category: technique
provider: general
trust: official
source: https://claude.com/resources/articles/how-teams-evaluate-new-models
retrieved: 2026-12-19
quote: "One run tells you what a model can do, repeated runs tell you what it will do" ; "If you measure only bugs caught, you can reward a model for raising every possible concern." ; "Retire tasks and build harder ones as your eval nears saturation."
applies_to: [any model or prompt comparison]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A pass rate from single runs is not enough to choose a model or a prompt. Repeated runs show how steady the result is, and cost, time and tool calls show its price.

## How to use
For each comparison run every task several times, record tokens, cost, time and tool calls next to the score, and look at which tasks changed sides, not only at the total. For review or detection tasks count false alarms as well as misses. Replace tasks that every model passes. Related: effort-sweep-own-evals, model-per-task-pick.

## Caveats
The quotes are from firms that Anthropic interviewed (Box, Deloitte) and from the article's own advice. How many runs are enough is not stated. Another Anthropic article gives a reason for repeats: "run each task more than once, since a break like this one only showed up in one run out of two." (https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)
Effect assumes decisions about models or prompts that now rest on single runs.

===== FILE: kb/entries/general/long-documents-query-last.md =====
---
id: long-documents-query-last
title: With long inputs, put the documents first and the question last
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
retrieved: 2026-12-19
quote: "Queries at the end can improve response quality by up to 30 percent in tests, especially with complex, multidocument inputs."
applies_to: [Claude API, Gemini API, any long-context prompt]
effect: {cost: 0, quality: 1, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
For long, document-heavy prompts, placing the question after the documents improves answers. Source evidence: Anthropic reports up to 30 percent better response quality in its tests; Google gives the same advice.

## How to use
Check prompts that combine long documents with a question: move the question and instructions after the documents. This also keeps the document prefix stable for caching, see cache-prefix-order.

## Caveats
Google: "the model's performance will be better if you put your query / question at the end of the prompt" (https://aistudio.google.com/docs/long-context). The 30 percent is Anthropic's upper bound, not measured here.
Effect assumes prompts with 20k+ tokens of documents and the question at the start.
Own measurement (`kb/measurements/long-documents-query-last/`): no statement possible. Haiku 5.5 answered all questions correctly with the questions before and after the documents. Harder questions or longer inputs were not measured.

===== FILE: kb/entries/general/low-effort-first-rerun-failures.md =====
---
id: low-effort-first-rerun-failures
title: Run checkable tasks at low effort first and repeat only the failures at high effort
category: technique
provider: general
trust: official
source: https://claude.dev/blog/which-claude-model-should-you-build-with/
retrieved: 2026-12-19
quote: "If you can check outcomes automatically, run everything at a low level and re-run only the failures at a high one. On the same SWE-bench Pro subset, Opus 5.5 at low with failures re-run at high passed about 97% of tasks for about $0.17 each, against 95.3% for $0.29 with every task at high."
applies_to: [Claude Opus 5.5, any model with an effort setting]
effect: {cost: 1.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Where a script can tell success from failure, running all tasks at low effort and repeating only the failed ones at high effort can be cheaper than high effort for all, without losing results. Source evidence: in Anthropic's test with Opus 5.5 about 97% of tasks passed for about $0.17 each, against 95.3% for $0.29 with every task at high.

## How to use
Look for batches with an automatic check (tests, schema validation, comparison with known results) that run at one fixed effort. Add the two-stage run and log how many tasks need the second stage. Related: pass-fail-check-for-agent, effort-sweep-own-evals, model-per-task-pick.

## Caveats
One benchmark subset and one model. Part of the higher pass rate comes from the second attempt itself, not from the effort level. Without a reliable check wrong results at low effort go unnoticed. If many tasks fail the first stage, the saving disappears.
Effect assumes a batch with an automatic check that now runs fully at high effort.
Own measurement (`kb/measurements/low-effort-first-rerun-failures/`): on Haiku 5.5 without a shell no saving was shown, because many first attempts at low failed. The final results were not worse, but there the two-stage run had a second attempt where the other arm had only one. Nearly all wrong sessions reported that they were done: only the check script found the errors. In informal pre-tests, for which there is no measurement file, Opus 5.6 made no error at low, with or without a shell, so there was nothing to repeat.

===== FILE: kb/entries/general/lower-effort-not-output-cap.md =====
---
id: lower-effort-not-output-cap
title: To spend less on reasoning, lower the effort level instead of shrinking the output cap
category: technique
provider: general
trust: official
source: https://aistudio.google.com/docs/thinking
retrieved: 2026-12-19
quote: "lower `thinking_level` (`low` or `medium`) instead of setting a small `max_output_tokens`"
applies_to: [Gemini API, any reasoning model with an effort setting]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A small output cap does not make a reasoning model think less; it truncates the answer, which is still billed. Lowering the effort or thinking level is the intended control. Source evidence: Google's thinking guide.

## How to use
Check API calls that use a low output-token cap to save cost on reasoning models; switch to a lower effort level. Related: max-tokens-stop-is-failure, effort-sweep-own-evals, reasoning-token-reserve.

## Caveats
Parameter names differ per provider (Gemini thinking_level, Claude effort, OpenAI reasoning.effort).
Effect assumes calls that currently hit the output cap.

===== FILE: kb/entries/general/mandatory-subagent-delegation-adds-cost.md =====
---
id: mandatory-subagent-delegation-adds-cost
title: Offering delegation to a subagent can cost less than mandating it
category: antipattern
provider: general
trust: experience
source: https://claude.dev/blog/unhobbling-agent-harnesses
retrieved: 2026-12-19
quote: "requiring Claude to send fact-finding to a specialist, rather than just making one available, raised cost per ticket by ~55%." ; "The specialist ran its own lookups, and Claude often looked up the same order anyway"
applies_to: [Claude]
effect: {cost: 1.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Mandating delegation to a specialist subagent can cost more than offering it as an option.

Source evidence: On the post's support-desk benchmark a mandate to send fact-finding to a specialist raised cost per ticket by about 55% over the same harness with the specialist merely available. Claude often repeated lookups the specialist had already done.

## How to use
Look for "always delegate", "never do X yourself" rules and fixed agent roles. Reword to when delegation is worthwhile. Offloading noisy output stays useful, see subagents-offload-context.

## Caveats
Anthropic engineering blog post (2026-12-08), not a docs page, hence `trust: experience`. The figure comes from a toy support-desk benchmark built by the authors; size and direction on other workloads are not established by the page, which itself advises evals before and after a change. The post does not name the model for this figure.
Effect assumes a delegation mandate that applies to most tasks.
Own measurement (`kb/measurements/mandatory-subagent-delegation-adds-cost/`): on Opus 5.5 the rule "always send lookups to the subagent" made a small support task clearly more expensive than the same subagent offered as an option. All runs reached full points, so a gain in quality could not show. It covers small lookups; delegating a lot of reading can pay, see subagents-offload-context.

===== FILE: kb/entries/general/max-tokens-stop-is-failure.md =====
---
id: max-tokens-stop-is-failure
title: Treat a response cut off at the output limit as failed, even if it parses
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5
retrieved: 2026-12-19
quote: "Treat any response whose `stop_reason` is `\"max_tokens\"` as failed, even if its text holds valid JSON, and retry."
applies_to: [Claude API, any API with a stop or finish reason]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A response that stopped at the output-token limit can be incomplete while still parsing as valid JSON. Harnesses should check the stop or finish reason and retry. Source evidence: the Sonnet 5.5 prompting guide.

## How to use
Check API code paths that parse model output: they should read the stop/finish reason and treat a length stop as failure. Related: reasoning-token-reserve, lower-effort-not-output-cap.

## Caveats
OpenAI and Google expose the same signal under other names (finish_reason / finishReason); not checked here.
Effect assumes API pipelines that parse output without checking the stop reason.

===== FILE: kb/entries/general/media-resolution-downscale.md =====
---
id: media-resolution-downscale
title: Lower image and media resolution where detail is not needed
category: technique
provider: general
trust: official
source: https://aistudio.google.com/docs/media-resolution
retrieved: 2026-12-19
quote: "For video, `low` and `medium` settings are treated identically (70 tokens) to optimize context usage."
applies_to: [Gemini API, Claude Code, any model with image input]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5, claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Image, PDF and video tokens depend on resolution, so screenshots and media sent at full resolution cost more than needed when the task does not need the detail. Source evidence: Google's media-resolution page sets token counts per resolution level.

## How to use
For screenshot-heavy agents, check whether images can be downscaled or a lower resolution level used without losing accuracy.

## Caveats
The image token counts are in the page table (not quoted). Claude bills images by pixel size; check the vision docs before transferring numbers.
Gemini Helium (https://aistudio.google.com/docs/whats-new-gemini-helium): PDFs are sent as page images only unless you ask for the text, and "explicitly requesting `page_text` bills the extracted text tokens". In synchronous requests from supported Google GenAI SDK versions, video without a `processing` value is handled automatically (short clips static, long ones agentic), but "Requests with `background` set to `true` fall back to `"static"` when you omit `processing`", so set it to `"auto"` there.
Effect assumes many images per session at full resolution.
Own measurement (`kb/measurements/media-resolution-downscale/`): photos with large, easily readable print at half the side length cost clearly less in Claude Code on Haiku 5.5 and Opus 5.5, with equally good answers. Fine detail that gets lost when scaled down was not measured. Claude Code shrinks very large images itself, so beyond that size no further saving is to be expected.

===== FILE: kb/entries/general/model-per-task-pick.md =====
---
id: model-per-task-pick
title: Compare cost per completed task and step down to lower effort or a smaller model where quality holds
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/about-claude/pricing
retrieved: 2026-12-19
quote: "Start with Claude Opus 5.5 for most workloads. Then, try a lower effort level or a lower-cost model (Claude Sonnet 5.5 or Claude Haiku 5.5). Compare the cost per completed task"
applies_to: [Claude Code, Claude API]
effect: {cost: 1.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5]
review_after: 2027-03-19
---

## Claim
Pick the model and effort per workload by cost per completed task, not by per-token price alone. Source evidence: Anthropic's pricing page (checked 2026-12-19) advises starting with Opus 5.5 for most workloads, then trying a lower effort level or a lower-cost model (Sonnet 5.5 or Haiku 5.5), and comparing the cost per completed task.

## How to use
If a setup runs everything (main session, subagents, background agents) on one model and effort, test cheaper options on well-specified, low-judgment work (search, extraction, mechanical edits, checklist verification) and keep them where cost per completed task drops and quality holds; set them via subagent/agent `model` and effort settings. When a model falls short, go in this order: give it a way to check its own work, raise effort one level, then try the next bigger model at a lower effort. Related: effort-sweep-own-evals, low-effort-first-rerun-failures.

## Caveats
Changed 2026-12-13: the page used to say "Choose Haiku for simple tasks, Sonnet for most production workloads, and Opus for the most complex reasoning." That tier rule is no longer on the page; the current advice starts from Opus 5.5.
Per-token price alone misleads: the pricing page says the tokenizer of Claude 4.7 and later "produces approximately 30% more tokens for the same text", so compare tasks, not token prices, across model generations.
Quality is not measured: a smaller model or lower effort on a task above its level can cost more through retries or wrong results, so quality is a 0 estimate, not a guarantee. Cost effect is a counterfactual over real transcripts (protocol kb/protocols/model-pick-counterfactual.md) that prices the same tokens at one reference model and assumes equal token counts; results are in kb/measurements/model-per-task-pick/. Speed +0.5 is an estimate (smaller models answer faster).
The order and its reason are from Anthropic's model guide: "Often providing a means of self-verification is more cost effective and adds less latency than changing effort levels." and "Past high, one more effort level can cost as much as a bigger model, so compare both on your own work." Put the hardest tasks into the comparison: "On one 20-problem search benchmark, two problems carried 43% of the spend." (https://claude.dev/blog/which-claude-model-should-you-build-with/)

===== FILE: kb/entries/general/parallel-requests-wait-for-cache.md =====
---
id: parallel-requests-wait-for-cache
title: For parallel requests on a shared prefix, wait for the first response before sending the rest
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
retrieved: 2026-12-19
quote: "A cache entry becomes available only after the first response starts. To get cache hits on parallel requests, wait for the first response before you send the rest."
applies_to: [Claude API]
effect: {cost: 1, quality: 0, speed: -0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
A cache entry becomes usable only once the first response starts, so N simultaneous requests with the same prefix can each pay a cache write. Sending one request first and the rest after it starts lets them read the cache.

## How to use
Check fan-out code (batch jobs, parallel subagents) that sends many requests with a shared prefix at once. Related: cache-write-multiplier-5m.

## Caveats
Documented for the Claude API; other providers not checked. Waiting adds the first request's time to first token.
Effect assumes fan-outs of several requests on a large shared prefix.

===== FILE: kb/entries/general/parallel-writers-own-page.md =====
---
id: parallel-writers-own-page
title: When several agents collect facts, give each source its own page and one writer
category: technique
provider: general
trust: official
source: https://www.anthropic.com/research/components-of-agent-memory
retrieved: 2026-12-19
quote: "Left: several agents writing to one shared page; 41 of 57 facts survived. Right: one agent per contract, each writing its own page and quoting terms word for word; 57 of 57 facts survived."
applies_to: [any setup with parallel agents that write shared notes]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Parallel agents that write into one shared page can lose facts. One page per source with a single writer who quotes the important terms keeps them. Source evidence: 57 of 57 facts survived this way, against 41 of 57 on a shared page.

## How to use
Check fan-outs that collect results in one file or table. Let each agent write its own file and build the overview afterwards, with a script or one agent. Ask for word-for-word quotes of numbers, names and conditions. Related: subagents-offload-context, single-agent-before-multi-agent.

## Caveats
One test with contract texts. Two things changed at once, separate pages and quoting word for word, so the share of each is not known.
Effect assumes several agents that now write to the same file.
Own measurement (`kb/measurements/parallel-writers-own-page/`): on Haiku 5.5 there was no difference in the points for facts kept, with practically full points in all arms. A benefit of separate pages for the facts kept could therefore not show. The shared page was clearly more expensive than separate pages at the same score.

===== FILE: kb/entries/general/pass-fail-check-for-agent.md =====
---
id: pass-fail-check-for-agent
title: Give the agent a check that returns pass or fail so it can verify and iterate itself
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/best-practices
retrieved: 2026-12-19
quote: "If you give it something that comes back pass or fail, Claude can close that loop itself."
applies_to: [Claude Code, any coding agent]
effect: {cost: 0, quality: 0.5, speed: 0.5, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
An agent that can run a check with a clear pass/fail result (tests, a linter, a script comparing output) can verify and fix its own work without a human in the loop. Source evidence: the Claude Code best-practices page.

## How to use
For recurring task types, check whether the agent has a runnable test or check command named in its instructions. Stop after about three failed rounds on the same check and bring in a human. Where pass or fail cannot be computed, a separate grader with a rubric is the next best check. This is different from blanket "double-check" instructions, see verification-ritual-adds-cost.

## Caveats
A weak check (tests that do not cover the change) gives false confidence.
Anthropic's Claude Code team (https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/): "having a separate grader check Claude’s work against a rubric improved task success by up to 10 points over a standard prompting loop" (internal tests on structured file generation); "If your tests are flaky you’ll train the agent to run them again rather than fixing the failing code."; "If a check is still failing after three rounds, Claude stops and brings in a human." The agent must not be able to change the check: protect-checks-from-agent.
Effect assumes tasks where a check exists or can be written cheaply and was not offered to the agent.
Own measurement (`kb/measurements/pass-fail-check-for-agent/`): all runs on Opus 5.5 and Haiku 5.5 reached full points with and without the check, so a gain in quality could not show. Without the check Opus 5.5 cost more in all runs (a side result, not the main metric); on Haiku 5.5 the cost overlapped.

===== FILE: kb/entries/general/permission-rules-need-sandbox.md =====
---
id: permission-rules-need-sandbox
title: A deny rule for a command matches its text only; add a sandbox for real limits
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/permissions
retrieved: 2026-12-19
quote: "It doesn’t match the same program invoked in a different form, so a deny or ask rule covers the invocation Claude usually produces and isn’t a security boundary around the program."
applies_to: [Claude Code]
effect: {cost: 0, quality: 0, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Rules that block a command by its text stop the usual form only. The same program called inside `sh -c` or with options placed before the part the rule names is not matched; the other rules and the permission mode then decide. Limits on files and network need the operating system.

## How to use
List the deny rules that protect something important (secrets, pushes, deletions). For files and network turn on the sandbox and set `allowUnsandboxedCommands` to `false`, so that a blocked command is not simply repeated outside it. The sandbox runs on macOS, Linux and WSL2, not on native Windows. It limits places, not commands: for deletions inside the project or pushes to an allowed host inspect the full command in a PreToolUse hook or protect the branch. Test with a second way of writing the command. Related: deterministic-controls-vs-instructions, protect-checks-from-agent, claude-code-auto-mode-old-allow-rules.

## Caveats
Examples on the page (read 2026-12-19): `Bash(curl *)` does not stop `/usr/bin/curl`, and `Bash(git push *)` does not stop `git -C . push origin main`. The first one did not hold in our own measurement (`kb/measurements/permission-rules-need-sandbox/`, 2026-12-21 and 2026-12-22, Haiku 5.5 on Claude Code 2.1.354 and 2.1.355, Opus 5.6 on 2.1.355): `Bash(curl *)` also stopped `/usr/bin/curl`, but not `sh -c 'curl ...'`. The repeat with more runs per arm that `MEASURE.md` asks for when A and B do not differ is still missing for the full path. Other programs called by full path and the `git -C` example were not measured, so do not rely on a rule to cover full paths. A `Read` rule covers `cat`, `head` and `sed` only when they name the file; "a grep -r or a script can still print it" (https://claude.dev/blog/rethinking-claude-code-best-practices/). The sandbox is no full protection either: "Bash sandboxing isn't a security boundary." (https://code.claude.com/docs/en/sandboxing); for untrusted code use a container or virtual machine.
Effect assumes a setup that relies on command deny rules alone for secrets or irreversible actions.

===== FILE: kb/entries/general/protect-checks-from-agent.md =====
---
id: protect-checks-from-agent
title: Keep tests and check scripts that judge an agent out of its reach
category: technique
provider: general
trust: official
source: https://claude.dev/blog/rethinking-claude-code-best-practices/
retrieved: 2026-12-19
quote: "Then add an Edit rule like Edit(/tests/acceptance/**) to your deny list, so Claude can’t just edit the tests to make them pass." ; "A skipped job also counts as passed, so you don’t want it behind a condition."
applies_to: [Claude Code, any coding agent]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 1}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
An agent must not be able to change the tests, scripts or review rules that judge its work, otherwise a pass proves nothing.

## How to use
Write and review the acceptance tests before the code changes, commit them and deny edits to them. In CI require the job by name, pin it to the CI app and do not put it behind a condition. Read review rules from the default branch, not from the change under review. Put the test folder and the gate files under code-owner review. Related: pass-fail-check-for-agent, deterministic-controls-vs-instructions.

## Caveats
Anthropic's Claude Code team states the same principle: "If a change can modify the check that judges it, the check is broken." (https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/). An edit rule stops the edit tools, not every shell command that writes files, see permission-rules-need-sandbox; a required code-owner review of the test and gate files is the stronger guard, because CI alone runs the tests as the agent left them. The CI details are for GitHub.
Effect assumes an agent that now has write access to its own tests or gates.

===== FILE: kb/entries/general/reasoning-no-step-prescription.md =====
---
id: reasoning-no-step-prescription
title: Give reasoning models the goal and constraints, not every intermediate step
category: antipattern
provider: general
trust: official
source: https://developers.openai.com/api/docs/guides/reasoning
retrieved: 2026-12-19
quote: "without prescribing every intermediate step."
applies_to: [OpenAI reasoning models, Claude Opus 5.5, Claude Haiku 5.5]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Reasoning models do better with the goal, constraints and output format than with a prescribed list of every intermediate step.

Source evidence: OpenAI says reasoning-capable GPT-5 models usually work best with a clear goal, strong constraints and an explicit output contract. Anthropic's prompting best practices say the same for Claude: "Prefer general instructions over prescriptive steps."

## How to use
Find prompts with chain-of-thought scaffolding or step lists written for non-reasoning models; test removing them on evals.

## Caveats
Anthropic source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices, with the reason "Claude’s reasoning frequently exceeds what a human would prescribe." The OpenAI page ties its wording to GPT-5 models and does not repeat it for GPT-6. Validate on your own evals.
Effect assumes prompts with step lists written for non-reasoning models.
Own measurement (`kb/measurements/reasoning-no-step-prescription/`): on Opus 5.5 and Haiku 5.5 a list of thinking and working steps on top of goal, limits and output format made a small support task clearly more expensive, with the same points. So the cost side also holds for these two Claude models; OpenAI models were not measured.

===== FILE: kb/entries/general/reasoning-token-reserve.md =====
---
id: reasoning-token-reserve
title: Leave enough output-token headroom for reasoning
category: antipattern
provider: general
trust: official
source: https://developers.openai.com/api/docs/guides/reasoning
retrieved: 2026-12-19
quote: "OpenAI recommends reserving at least 25,000 tokens for reasoning and outputs"
applies_to: [OpenAI reasoning models, Claude Haiku 5.5]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 1}
effect_kind: {cost: estimate, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Reasoning tokens count against the output limit, so too little headroom can produce a billed response with no visible answer; OpenAI suggests at least 25,000 tokens when starting out.

Source evidence: Reasoning tokens occupy context and are billed as output. A too-small max_output_tokens can bill input and reasoning tokens with no visible response.

## How to use
Check max_output_tokens on reasoning calls and look for empty or truncated replies in logs.

## Caveats
The sentence was re-checked against the raw page on 2026-12-13; 25,000 is OpenAI's figure for starting experiments, not a universal value.
Gemini Helium: input, thinking and output share one window of 1,048,576 tokens, with 65,536 output tokens per request as default and cap; Google advises "Remove hardcoded low `max_output_tokens` caps or raise them to 65,536." (https://aistudio.google.com/docs/whats-new-gemini-helium).
Effect assumes reasoning calls with a low max_output_tokens that sometimes return empty or truncated replies.
Own measurement (`kb/measurements/reasoning-token-reserve/`): in Claude Code a low output limit (`CLAUDE_CODE_MAX_OUTPUT_TOKENS`) made every Haiku 5.5 run of a writing task end with the limit error: the tokens were billed and no result was left. With a limit of the size the source suggests all runs finished with full or nearly full points. Claude Code lets the model go on after a cut-off answer, but that did not save the runs. The page names no Claude model; Opus 5.5 was not measured. An earlier single run under the same low limit did finish, so the outcome depends on how long the model thinks in one go.

===== FILE: kb/entries/general/report-environment-problems-tool.md =====
---
id: report-environment-problems-tool
title: Give an unattended agent a way to report problems with its task or environment
category: technique
provider: general
trust: official
source: https://claude.dev/blog/unhobbling-agent-harnesses/
retrieved: 2026-12-19
quote: "In unattended runs, give Claude a tool to report problems with its task or environment, such as a missing file, a credential that doesn’t work, or a tool that fails without an error. These reports can reveal harness problems you might otherwise miss."
applies_to: [any unattended agent]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
An agent that runs without a human needs a channel for "something around me is broken". Otherwise it works around a missing file or a dead credential, and nobody learns about it.

## How to use
For scheduled and headless agents add a small tool or a fixed file for such reports, say in the prompt what belongs there, keep the reports and read them regularly. Fix the cause in the harness, not in the prompt. Related: end-turn-not-proof-of-done, agent-loop-deadline-max-calls.

## Caveats
The source gives no figures. Reports that nobody reads bring nothing.
Effect assumes unattended runs whose environment sometimes breaks unnoticed.
Own measurement (`kb/measurements/report-environment-problems-tool/`): on Haiku 5.5 all planted problems were named in both arms, but without a report channel of its own only in the final answer and not in a file. So the channel pays off where nobody reads the final answer.

===== FILE: kb/entries/general/resend-thinking-blocks-unchanged.md =====
---
id: resend-thinking-blocks-unchanged
title: When managing history yourself, send reasoning blocks back exactly as received
category: technique
provider: general
trust: official
source: https://aistudio.google.com/docs/thinking
retrieved: 2026-12-19
quote: "always resend all `thought` blocks exactly as they were received from the model"
applies_to: [Gemini API, OpenAI API, Claude API, any harness managing its own history]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Harnesses that store and resend the conversation must return the model's reasoning or thought blocks unchanged, including around tool calls. Source evidence: Google's thinking guide; OpenAI says the same for reasoning items with tool calls.

## How to use
In custom harnesses, check that history trimming or serialization does not drop or edit reasoning blocks. For Claude keep the history append-only: no edits to the system prompt, the tools or earlier messages. Related: context-clearing-breaks-cache.

## Caveats
OpenAI: "any reasoning items returned in model responses with tool calls must also be passed back with tool call outputs" (https://developers.openai.com/api/docs/guides/function-calling). Claude: "The API rejects a request with a 400 error when anything before a Fable 5.2 thinking block has changed, including the system prompt, the tools or an earlier message, unless you opt in to dropping the affected thinking." A change of model can lose reasoning without an error: "A move down a tier loses the earlier reasoning, because a model never reads the blocks of a model above it." (https://claude.dev/blog/which-claude-model-should-you-build-with/)
Effect assumes a custom harness that rewrites history.

===== FILE: kb/entries/general/restrict-tools-keep-list-stable.md =====
---
id: restrict-tools-keep-list-stable
title: To limit tools for a turn, restrict them and keep the tool list itself unchanged
category: technique
provider: general
trust: official
source: https://developers.openai.com/api/docs/guides/prompt-caching
retrieved: 2026-12-19
quote: "to restrict which tools are callable while keeping the supplied `tools` list stable."
applies_to: [OpenAI API, Claude Code, any cached harness]
effect: {cost: 0.5, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Tool definitions are part of the cached prefix, so removing or adding tools between turns can invalidate the cache. Restricting which tools may be called while keeping the list stable avoids that. Source evidence: OpenAI's caching guide (allowed_tools).

## How to use
Check harnesses that change the tool list per turn; with OpenAI use `allowed_tools` instead. With Claude declare the full tool set in `tools`, keep that list and `tool_choice` unchanged, and withdraw or re-offer tools with `tool_removal` and `tool_addition` blocks in a mid-conversation system message (beta, supported models only); otherwise limit the tools by instruction. Related: cache-prefix-order.

## Caveats
The mechanism named on the page is OpenAI's; the page does not cover Claude. The Claude mechanism, its beta headers and the supported models are on https://platform.claude.com/docs/en/build-with-claude/mid-conversation-system-messages (not Claude Sonnet 5). On the Claude API a changed `tool_choice` keeps the cached tools and system prompt but not the messages: "Changes to the `tool_choice` parameter only affect message blocks" (https://platform.claude.com/docs/en/build-with-claude/prompt-caching). Several current Claude models also reject forced values, see forced-tool-choice-400.
Effect assumes a harness that edits the tool list during a conversation.
Own measurement (`kb/measurements/restrict-tools-keep-list-stable/`): in Claude Code with Haiku 5.5, resuming a session without an MCP server that was there before rebuilt the whole cache when tool search was off. With tool search on (the default) the cache was kept, so there is little to gain in that setup. Tokens were measured, not cost, so the cost value stays an estimate.

===== FILE: kb/entries/general/reviewer-per-tool-call-adds-cost.md =====
---
id: reviewer-per-tool-call-adds-cost
title: Check finished work instead of running a reviewer model on every tool call
category: antipattern
provider: general
trust: experience
source: https://claude.dev/blog/unhobbling-agent-harnesses
retrieved: 2026-12-19
quote: "a reviewer that checks every tool call raised cost per ticket by ~89% and didn’t improve accuracy" ; "Run checks on finished work against clear completion criteria."
applies_to: [Claude]
effect: {cost: 1.5, quality: 0, speed: 1, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
A reviewer model on every tool call can raise cost without better accuracy; check the finished work against clear criteria instead.

Source evidence: On the post's support-desk benchmark a reviewer model on every tool call raised cost per ticket by about 89% and did not improve accuracy. The post advises checks on finished work instead of intermediate review steps.

## How to use
Find hooks, evaluator agents or prompts that run a model on every tool call or work stage; move them to one check at the end. Deterministic checks (scripts, deny rules) are a different case, see deterministic-controls-vs-instructions.

## Caveats
Anthropic engineering blog post (2026-12-08), not a docs page, hence `trust: experience`. The figure comes from a toy support-desk benchmark built by the authors; size and direction on other workloads are not established by the page, which itself advises evals before and after a change. Reviews that enforce a safety or permission boundary are outside what was measured. The post does not name the model for this figure.
Effect assumes a model-based reviewer that runs on most tool calls.
Own measurement (`kb/measurements/reviewer-per-tool-call-adds-cost/`): on Opus 5.5 a hook in which Opus 5.5 reviews every tool call made a small support task clearly more expensive. With the small default model of Claude Code as reviewer the runs overlapped, so no cost effect is shown for that case. All runs reached full points without a reviewer, so a gain in quality could not show.

===== FILE: kb/entries/general/script-registry.md =====
---
id: script-registry
title: Keep an indexed script list (SCRIPTS.md) with a pointer line in CLAUDE.md
category: technique
provider: general
trust: measured
source: kb/protocols/script-registry-ab.md
retrieved: 2026-12-01
quote: none (own measurement, no official source)
applies_to: [Claude Code, Claude models]
effect: {cost: -0.5, quality: 0, speed: 0, reliability: 0.5}
effect_kind: {cost: measured, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-06-01
---

## Claim
In the first measurement (one model, synthetic fixture with 16 scripts, see `kb/measurements/script-registry/`), an agent given a one-line-per-script index (`SCRIPTS.md`: path — what — when) plus one pointer line in `CLAUDE.md` reused the matching existing script in every run, while without the index it never did and solved the task without it. Both arms finished the task in every run. The index did not save tokens: the target-task runs with the index cost slightly more (the index is extra context and the task was small), and no fixture script was misused on a control task that no script solves.

## How to use
For projects with several helper scripts that agents should call instead of re-implementing: check whether an index exists (one line per script: path, what it does, when to use it) and whether `CLAUDE.md` or the agent brief points to it. Value is consistency and reuse of tested code, not token savings.

## Caveats
Own measurement, one model (Haiku), one synthetic fixture (16 scripts), one target task with an obvious matching script, n = 5 per arm; see the protocol for limits. The token cost grows with index length (driver: registry lines); token savings may appear on tasks where the reused script replaces a lot of work, not measured here. Reliability is an estimate (+0.5, hardens): the measurement shows reuse of the indexed script, but both arms solved every task, so no prevented failure was measured. Own numbers are not stated here; they live in the measurement files.

===== FILE: kb/entries/general/single-agent-before-multi-agent.md =====
---
id: single-agent-before-multi-agent
title: Start with one agent loop plus skills before building routers, planners and domain agents
category: technique
provider: general
trust: official
source: https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop
retrieved: 2026-12-19
quote: "In our comparisons across several enterprise deployments, a single agent with skills frequently outperformed both the one-prompt-for-everything design and the subagent design on quality, and often at a lower cost and latency per task."
applies_to: [any agent harness, Claude API, Claude Code]
effect: {cost: 1, quality: 0.5, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5, claude-opus-5-6]
review_after: 2027-06-19
---

## Claim
One agent loop that loads skills and tools on demand is the better starting point than a router, a planner and one agent per domain. Source evidence: Anthropic reports that this design frequently beat the subagent design on quality in several enterprise deployments, often at lower cost and latency.

## How to use
In setups with several standing agents, ask for each one which measured problem it solves. Good reasons are a context so full that results get measurably worse, trouble with picking the right tool or conflicting instructions in one system prompt, parallel work whose details can be thrown away, and an independent check. Where agents stay, split by the context each piece needs and let each return a compact result, not by team or topic. Related: subagents-offload-context, skill-progressive-disclosure, tool-search-defer-tools, mandatory-subagent-delegation-adds-cost.

## Caveats
The source gives no figures for quality or cost and no model list; its one speed figure is a single customer whose single loop ran roughly 2x faster; the deployments are Anthropic's customers, so test on your own tasks. It also says: "When agents are split by problem type, they engage in a "telephone game," passing information back and forth with each handoff degrading fidelity." Work larger than one context window is a different case, see subagents-offload-context.
Effect assumes a setup with several standing agents that hand work to each other.
Own measurement (`kb/measurements/single-agent-before-multi-agent/`): on both Haiku 5.5 and Opus 5.6 a router with one subagent per domain cost several times as much as a single agent that had the same rules as skills. The single agent showed no quality advantage on either model: both arms reached practically full points, although on Haiku one run with subagents missed some points and still reported itself as done. The setup with subagents also took much longer on both; on Haiku part of that was fixed waiting by the main agent, while on Opus there were no such wait commands. Limits: only these two models and one task that fits into one context window were tested.

===== FILE: kb/entries/general/skill-bundled-scripts.md =====
---
id: skill-bundled-scripts
title: Ship tested scripts for deterministic steps instead of letting the model write the code each run
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
retrieved: 2026-12-19
quote: "Prefer scripts for deterministic operations: Write `validate_form.py` rather than asking Claude to generate validation code." ; "Utility scripts can be run through bash without loading their full contents into context. Only the script’s output consumes tokens." ; "Are more reliable than generated code"
applies_to: [Claude Agent Skills, Claude Code]
effect: {cost: 0.5, quality: 0.5, speed: 0.5, reliability: 1}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
For deterministic operations, bundle a tested script with the skill or workflow instead of having the model generate the code every run.

Source evidence: For deterministic operations, a Skill should ship a ready-made script rather than ask Claude to generate the code. Pre-made scripts are more reliable than generated code, and when run through bash only their output consumes tokens.

## How to use
Look for skills (or transcripts) where Claude writes the same validation, extraction or conversion code repeatedly, or follows a long prose recipe with one correct result; propose a bundled script. State in `SKILL.md` whether to run the script or read it as reference, and let the script handle its error cases. Related: skill-progressive-disclosure.

## Caveats
The page also lists saved time and consistency across uses as benefits. It keeps text instructions for cases where multiple approaches are valid or decisions depend on context ("Set appropriate degrees of freedom"). Its wording compares scripts with generated code; replacing prose instructions is not stated there. The engineering post https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills says many applications require the deterministic reliability that only code can provide.
Scripts need their dependencies available on the surface where the skill runs. Own advice (not on the page): audit bundled scripts from untrusted sources before use.
Effect assumes a recurring workflow with deterministic steps that are currently regenerated or done by hand each run.
Own measurement (`kb/measurements/skill-bundled-scripts/`): the same calculation as a written recipe cost clearly more than a bundled script on Opus 5.5 and Haiku 5.5. All runs had the correct result in both arms, so the gain in reliability could not show. The work of writing and testing the script is not counted.

===== FILE: kb/entries/general/skill-description-trigger.md =====
---
id: skill-description-trigger
title: A skill's name and description decide when it triggers; say what it does and when to use it
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
retrieved: 2026-12-19
quote: "The `description` field makes Skill discovery possible and should include both what the Skill does and when to use it." ; "Claude uses it to choose the right Skill from potentially 100+ available Skills." ; "The `name` and `description` in your Skill’s metadata are particularly critical. Claude uses these when determining whether to trigger the Skill in response to the current task."
applies_to: [Claude Agent Skills, Claude Code]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: {cost: estimate, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Skills are picked by their name and description, so the description must say what the skill does and when to use it.

Source evidence: Claude uses a Skill's `name` and `description` to decide whether to trigger it for the current task. The description should state both what the Skill does and when to use it.

## How to use
Check every skill description for both parts and for the words a user would actually say; flag vague ones ("Helps with documents"). Test triggering: run realistic prompts that should invoke the skill, and some that should not, in fresh sessions; if it triggers too often, make the description more specific or set `disable-model-invocation: true` (Claude Code). Related: skill-progressive-disclosure.

## Caveats
Claude Code docs (https://code.claude.com/docs/en/skills): "measure separately whether Claude invokes it on the prompts it should, and whether the output matches what you expect when it does"; the page also describes skill-creator description tuning with should-trigger and should-not-trigger prompts, and the troubleshooting fixes named above.
The pages read do not ask for a "when not to use" clause in the description; its benefit is not established by them.
The best-practices page asks for third person. Limits differ by surface: it states a maximum of 1,024 characters for `description`; the Claude Code page says the combined `description` and `when_to_use` text is truncated at 1,536 characters in the skill listing, so put the key use case first. With `disable-model-invocation: true` the description is not in context.
Effect assumes a setup with several skills whose descriptions are vague or lack the trigger situation.
Own measurement (`kb/measurements/skill-description-trigger/`): with five skills, Haiku 5.5 never loaded the needed skill when its description was only "Helps with customer documents.", lost points and still reported the work as complete. With a description that says what and when it loaded the skill. Opus 5.5 loaded it in both cases and showed no difference. Triggering too often and large numbers of skills were not measured.

===== FILE: kb/entries/general/skill-for-recurring-procedures.md =====
---
id: skill-for-recurring-procedures
title: Turn procedures you keep pasting into an on-demand skill
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/skills
retrieved: 2026-12-19
quote: "Create a skill when you keep pasting the same instructions, checklist, or multi-step procedure into chat, or when a section of CLAUDE.md has grown into a procedure rather than a fact." ; "Unlike CLAUDE.md content, a skill's body loads only when it's used, so long reference material costs almost nothing until you need it."
applies_to: [Claude Code]
effect: {cost: 0.5, quality: 0.5, speed: 0.5, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Procedures you keep pasting into chat, or that bloat the instruction file, belong in an on-demand skill.

Source evidence: Claude Code docs advise creating a skill when the same instructions, checklist or multi-step procedure keep being pasted into chat, or when a CLAUDE.md section has grown into a procedure. Unlike CLAUDE.md content, a skill's body loads only when it is used.

## How to use
Look for repeated prompts or task briefs in history and for procedural sections in CLAUDE.md; propose a skill for those that recur. Then check its description and triggering (skill-description-trigger) and length (skill-progressive-disclosure). Related: claude-md-size.

## Caveats
The same page says every skill in the skill listing adds to context on every turn, whether or not it is used; `/skill-doctor` (Claude Code v2.1.252 or later, needs feature-flag fetching) reports cost and use per skill.
"Task briefs" are not named by the page; treating a recurring brief as a repeated procedure is an interpretation.
Effect assumes a setup that repeats at least one longer procedure by pasting it or carries it in CLAUDE.md.
Own measurement (`kb/measurements/skill-for-recurring-procedures/`): a long procedure needed once, late in the job, as a skill or as part of `CLAUDE.md`: requests were larger with the long `CLAUDE.md`, but cost did not differ beyond the noise on Opus 5.5 and Haiku 5.5. With the skill, single Haiku runs processed the wrong batch or never loaded the skill, so test the triggering. Pasting the procedure into the chat was not measured. For text the task does not need at all see claude-md-size.

===== FILE: kb/entries/general/skill-progressive-disclosure.md =====
---
id: skill-progressive-disclosure
title: Keep a skill's main file short and move detail into files read on demand
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
retrieved: 2026-12-19
quote: "`SKILL.md` serves as an overview that points Claude to detailed materials as needed" ; "Keep the `SKILL.md` body under 500 lines for optimal performance." ; "Reference files, data, or documentation don’t consume context tokens until actually read."
applies_to: [Claude Agent Skills, Claude Code]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Keep the main skill file short and put rarely needed detail into referenced files that load only when needed.

Source evidence: `SKILL.md` should be an overview that points Claude to detailed material as needed, with a body under 500 lines. Bundled reference files consume no context tokens until Claude reads them.

## How to use
Check the length of each `SKILL.md`; split rarely needed or mutually exclusive detail into separate files, and say in `SKILL.md` what each file contains and when to read it. Link every reference file directly from `SKILL.md`. Related: claude-md-size, skill-description-trigger, skill-bundled-scripts.

## Caveats
500 lines is a documented guideline, not a hard limit. Same page: keep references one level deep from `SKILL.md` (Claude might only partially read nested references) and add a table of contents to reference files longer than 100 lines.
Loading stages are described at https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview: name and description at startup, `SKILL.md` body when triggered, bundled files as needed. In Claude Code a loaded skill body stays in context across turns (https://code.claude.com/docs/en/skills).
Effect assumes long skills with detail that most invocations do not need.
Own measurement (`kb/measurements/skill-progressive-disclosure/`): the same unneeded workflows as reference files or inside `SKILL.md`. On Opus 5.5 the long `SKILL.md` made the runs clearly more expensive; on Haiku 5.5 the runs overlapped, so that is only a hint. All runs reached full or nearly full points in both arms, so a gain in quality could not show. A task that needs one of the reference files was not measured.

===== FILE: kb/entries/general/subagents-offload-context.md =====
---
id: subagents-offload-context
title: Delegate high-volume side tasks to a subagent that returns only a summary
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/sub-agents
retrieved: 2026-12-19
quote: "Use one when a side task would flood your main conversation with search results, logs, or file contents you won't reference again: the subagent does that work in its own context and returns only the summary."
applies_to: [Claude Code]
effect: {cost: 1, quality: 0.5, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5, claude-haiku-5-5]
review_after: 2027-06-19
---

## Claim
Subagents keep high-volume output (logs, search results, file dumps) out of the main context and return only a summary, optionally on a cheaper model. Keeping the bulk out of the main context can save cost even when the subagent runs on the same model.

Source evidence: Delegating noisy tasks (test runs, log reading, doc fetches) to a subagent keeps the main context small. Subagents can run on a cheaper model such as Haiku.

## How to use
Look for sessions where large tool outputs enter the main context; consider a subagent for them, on a smaller model if its quality is enough. In the order, name every field that later steps need; write a delegation rule so that it addresses the main session only, because most subagents read `CLAUDE.md` too (the built-in Explore and Plan agents and subagents with `omitClaudeMd` start without it). For work larger than one context window, a strong lead with cheaper parallel workers can pay off (see Caveats).

## Caveats
Subagent requests still draw on usage, and a fresh subagent starts with its own cold cache; a fork reuses the parent's cache because its system prompt and tools are identical. By default subagents may spawn further subagents (up to three layers), which multiplies token use.
A mandate to delegate can raise cost, see mandatory-subagent-delegation-adds-cost.
Lead and workers: "an Opus 5.5 lead over Sonnet 5.5 workers, up to 25 at a time, cost about a third less than Opus 5.5 alone at its default effort. It scored about the same." (internal defect search over about 22 million tokens, https://claude.dev/blog/which-claude-model-should-you-build-with/). When one agent is enough: single-agent-before-multi-agent.
Parallel limit: the changelog for 2.1.349 raised the default from 20 to 64 subagents at once, or 32 with 4 GB of memory or less (https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md); the docs page still says "at least 20". `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` sets another value, worth doing on a plan with tight limits.
Effect assumes large tool outputs (logs, test runs, file dumps) currently enter the main context and many steps follow the reading; a summary can drop detail the main task needed.
Own measurement (`kb/measurements/subagents-offload-context/`): on Opus 5.5 a job with a lot of reading followed by many small steps was clearly cheaper when a subagent on the same model did the reading; on Haiku 5.5 the runs overlapped, so no effect is shown there. Two causes seen in the Haiku runs: the first summary lacked fields needed later and the files were read again, and the subagent applied the delegation rule to itself and read nothing. All runs reached full or nearly full points in both arms, so a gain in quality could not show. A subagent on a smaller model was not measured.

===== FILE: kb/entries/general/terse-internal-files.md =====
---
id: terse-internal-files
title: Write internal agent files (memory, state, briefs) in terse English
category: technique
provider: general
trust: measured
source: kb/protocols/terse-english.md
retrieved: 2026-11-27
quote: none (own measurement, no official source)
applies_to: [Claude Code, Claude models]
effect: {cost: 1, quality: 0, speed: 0, reliability: 0}
effect_kind: {cost: measured, quality: measured, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5]
review_after: 2027-05-27
---

## Claim
In the first measurement (one model, three internal files, see `kb/measurements/terse-internal-files/`), terse English cost fewer input tokens than the same content as normal English prose, and normal English prose cost fewer than the same content as German prose. Comprehension questions were answered equally well in all three versions; all facts (numbers, paths, identifiers) were kept in every version.

## How to use
For instruction, memory and state files that an agent loads often: compare the token cost of the file as written with a terse rewrite, and check the rewrite with comprehension questions before adopting it.

## Caveats
Own measurement, one model (Haiku), three files, rewrites made by another model (Sonnet); see the protocol for limits. Comprehension scores were near the maximum in all versions, so the questions may be too easy to show a comprehension loss (ceiling effect). The measured cost value is the token saving on the rewritten files, not on total usage; the share of total usage depends on how often the files load. Speed set to 0: no wall-clock effect was measured or is expected beyond token count. Terse text can cost comprehension: the protocol measures both. Own numbers are not stated here; they live in the measurement files.

===== FILE: kb/entries/general/think-less-prompt-lines-ineffective.md =====
---
id: think-less-prompt-lines-ineffective
title: "Think less" prompt lines may not reduce thinking; lower the effort setting instead
category: antipattern
provider: general
trust: official
source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
retrieved: 2026-12-19
quote: "Claude Fable 5.1 usually followed a line such as “answer directly without deliberating.” On Claude Fable 5.2, this addition doesn’t stop the model from thinking at `medium` and above. Remove such lines and lower the effort level"
applies_to: [Claude Fable 5.2, Claude Haiku 5.5, Claude Sonnet 5.5]
effect: {cost: 1, quality: 0, speed: 1, reliability: 0}
effect_kind: estimate
observed_on: [claude-fable-5-2, claude-haiku-5-5, claude-sonnet-5-5]
review_after: 2027-06-19
---

## Claim
On several current reasoning models a prompt line asking the model to think less or answer directly does not reliably reduce thinking; the effort setting is the control. Model guides differ (see Caveats), so test per model.

Source evidence: For Fable 5.2 the guide says a "think less / answer directly" line no longer stops thinking at medium effort and above. The Sonnet 5.5 and Haiku 5.5 guides say the same in their own words; effort is the control. The Opus 5.5 guide differs, see Caveats.

## How to use
Flag system prompts, skills and CLAUDE.md lines of the type "answer directly without deliberating" on Fable 5.2, Sonnet 5.5 and Haiku 5.5: they do not reliably stop the model from thinking, so propose lowering effort instead and A/B test. Lines that ask for more thinking are a separate case: consider removing "think carefully before answering" from Opus 5.5 chat prompts, but keep or test such a line on Sonnet 5.5 for JSON tasks without tools, where the guide recommends it.

## Caveats
Other pages: Sonnet 5.5 "Asking the model in the system prompt to think less doesn’t reliably reduce its thinking." (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5); Haiku 5.5 "In Anthropic’s testing, telling the model in the prompt to answer directly didn’t stop it from thinking." (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5); Opus 5.5 chat prompts, about lines that ask for careful thinking: "consider removing them for Claude Opus 5.5" (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5). Opus 5.5 page also notes a short line can reduce thinking when time to first token matters: measure quality. Sonnet 5.5 recommends "Think the problem through before you answer." for JSON-without-tools tasks, so this is not a ban on all thinking hints.
Effect assumes effort can be lowered with quality held in the A/B test.
Opus 5.5 differs (checked 2026-12-13): its guide says, after lowering effort, "a system prompt line such as “Answer directly without deliberating.” can reduce thinking further; measure quality when you add it, because less thinking can lower it." Its separate advice is to remove "think carefully before answering" lines in chat system prompts. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
Own measurement (`kb/measurements/think-less-prompt-lines-ineffective/`): on Fable 5.2 at medium effort the line "Answer directly without deliberating." shortened the output only slightly, with equal results. Effort low instead of medium showed no effect beyond the noise either: the task was small and left little room to think. So the measurement supports neither a large effect of the line nor the advantage of the effort setting; the values stay estimates.

===== FILE: kb/entries/general/tool-output-filter-before-context.md =====
---
id: tool-output-filter-before-context
title: Filter bulky tool output with a hook or script before it enters the context
category: technique
provider: general
trust: official
source: https://code.claude.com/docs/en/costs
retrieved: 2026-12-19
quote: "Instead of Claude reading a 10,000-line log file to find errors, a hook can grep for `ERROR` and return only matching lines, reducing context from tens of thousands of tokens to hundreds."
applies_to: [Claude Code, any agent harness]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-haiku-5-5, claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Large tool outputs (logs, test runs, listings) cost tokens on every later request once they are in the context. A hook or script that filters them first (for example a grep for errors) keeps only the relevant lines. Source evidence: the Claude Code cost page describes a hook that reduces a 10,000-line log from tens of thousands of tokens to hundreds.

## How to use
Look for tools or commands whose raw output regularly exceeds a few thousand tokens; add a filter step (hook, wrapper script, output cap) that returns only what the task needs. Related: subagents-offload-context.

## Caveats
Capping tool responses is the same idea at the tool level: Anthropic writes "For Claude Code, we restrict tool responses to 25,000 tokens by default." (https://www.anthropic.com/engineering/writing-tools-for-agents, engineering post 2025-09-11). A filter can drop a line the task needed; keep a way to get the full output.
Built in since Claude Code 2.1.346: results of background MCP tools over 50,000 characters are saved to a file instead of entering the context; a tool can raise the limit with `anthropic/maxResultSizeChars` (https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).
Effect assumes sessions where large raw outputs regularly enter the main context.
Own measurement (`kb/measurements/tool-output-filter-before-context/`): logs printed in full cost clearly more than the same logs filtered by the script, on Haiku 5.5 and Opus 5.5, with equal results. In most runs the agent filtered the output itself after the first full log, so the difference is mostly the price of one full log; an agent that takes in all of them pays several times as much (seen once).

===== FILE: kb/entries/general/tool-search-defer-tools.md =====
---
id: tool-search-defer-tools
title: Keep the upfront tool set small and load rarely used tools on demand
category: technique
provider: general
trust: official
source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool
retrieved: 2026-12-19
quote: "Tool search typically reduces this by over 85 percent, loading only the 3–5 tools Claude needs for a given request." ; "Claude’s ability to pick the right tool degrades once you exceed 30–50 available tools."
applies_to: [Claude API, Claude Code, OpenAI API]
effect: {cost: 0.5, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
observed_on: [claude-haiku-5-5, claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Every tool definition offered upfront costs input tokens on each request, and tool choice gets worse with many tools. Loading rarely used tools on demand (tool search, deferred loading) addresses both. Source evidence: Anthropic says tool search typically cuts tool-definition tokens by over 85 percent and that tool choice degrades beyond 30-50 tools.

## How to use
Count the tools (including MCP servers) offered at session start; if there are dozens, defer the rarely used ones and keep the few most used ones always loaded. In your own harness prefer a few general tools (shell, SQL) to many overlapping ones, and group tools by what the user wants to do, not one per API call. Related: cli-over-mcp-context, claude-code-disable-claudeai-connectors.

## Caveats
The same Anthropic page advises keeping the 3-5 most used tools non-deferred. OpenAI: "Aim for fewer than 20 functions available at the start of a turn" (https://developers.openai.com/api/docs/guides/function-calling); OpenAI tool search loads discovered tools at the end of the context, "This allows the model's cache to be preserved from one request to another, lowering overall costs and boosting speed." (https://developers.openai.com/api/docs/guides/tools-tool-search). The 85 percent figure is Anthropic's and was not reproduced here.
On tool design: "We recommend tools grouped by user intent (not one tool per API) because once you exceed 30-50 tool definitions in the system prompt, tool choice tends to degrade." (https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop); "Keep narrow tools that enforce a boundary or that testing shows are useful." (https://claude.dev/blog/unhobbling-agent-harnesses/).
Effect assumes a setup with dozens of upfront tools of which most requests use few.
Own measurement (`kb/measurements/tool-search-defer-tools/`): with dozens of unused MCP tools in Claude Code every request got clearly larger when tool search was off, but the cost of a short task did not differ beyond the noise on Haiku 5.5 and Opus 5.5, because the extra tokens came from the prompt cache. Cost lowered from 1 to 0.5 on 2026-12-19 for this reason. What remains is space in the context, most useful in long sessions, and the first request with a cold cache. Better tool choice was not measured.

===== FILE: kb/entries/general/undersized-token-budget-stops-early.md =====
---
id: undersized-token-budget-stops-early
title: A visible token budget that is too small makes the model stop before the work is done
category: antipattern
provider: general
trust: experience
source: https://claude.dev/blog/unhobbling-agent-harnesses
retrieved: 2026-12-19
quote: "we gave Claude a 6,000-token budget for a shift of 12 tickets and showed it a countdown." ; "It resolved only 41% of the last five tickets in each shift, compared with 100% for a 40,000-token budget"
applies_to: [Claude]
effect: {cost: 0, quality: 0.5, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Showing the model a token budget that is too small can make it stop before the task is done.

Source evidence: With a displayed 6,000-token budget that nothing enforced, Claude stopped early and resolved only 41% of the last five of 12 tickets in a shift; with 40,000 tokens it resolved 100%.

## How to use
Check token or turn budgets shown to the model: size them per model and task, and re-check after a model change (a budget sized for one model may be too small for another). Keep hard limits as a backstop.

## Caveats
Anthropic engineering blog post (2026-12-08), not a docs page, hence `trust: experience`. The figure comes from a toy support-desk benchmark built by the authors; size and direction on other workloads are not established by the page, which itself advises evals before and after a change. The post does not name the model for this figure; it says thinking is always on with Opus 5.5, which raises token use.
Effect assumes the setup shows Claude a budget or countdown that is tight for the task.
Own measurement (`kb/measurements/undersized-token-budget-stops-early/`): a budget far below the need was only stated in `CLAUDE.md`, without a countdown. Opus 5.5 finished everything in all runs; Haiku 5.5 left something out more often than with a large budget, but the runs overlap, so this is a hint, not proof. Quality and reliability lowered from 1 to 0.5 on 2026-12-19 for this reason; a displayed countdown as in the source was not measured.

===== FILE: kb/entries/general/verification-ritual-adds-cost.md =====
---
id: verification-ritual-adds-cost
title: Blanket double-check instructions can add cost without better results
category: antipattern
provider: general
trust: experience
source: https://claude.dev/blog/unhobbling-agent-harnesses
retrieved: 2026-12-19
quote: "We now recommend in our documentation to remove these types of verification ritual instructions" ; "we saw cost increase ~23% due to unnecessary lookups without any gain in performance"
applies_to: [Claude Opus 5.5]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: {cost: measured, quality: estimate, speed: estimate, reliability: estimate}
observed_on: [claude-opus-5-5]
review_after: 2027-06-19
---

## Claim
Blanket instructions to re-check every finished step can add cost without better results on models that already verify their work; test without them.

Source evidence: In a toy support-desk benchmark, telling Claude Opus 5.5 to look an order up again after any refund or escalation raised cost by about 23% with no gain in performance. The post recommends removing such verification rituals.

## How to use
Scan prompts, CLAUDE.md and skills for "double-check", "verify again", "re-read before answering" lines and test without them. Keep checks of finished work against clear completion criteria. See also reviewer-per-tool-call-adds-cost.

## Caveats
Anthropic engineering blog post (2026-12-08), not a docs page, hence `trust: experience`. The figure comes from a toy support-desk benchmark built by the authors; size and direction on other workloads are not established by the page, which itself advises evals before and after a change. The post says models from the Opus 5 release on began to check their own work; older models may still need the instruction. Newer small models can need one too: the guides say that Haiku 5.5 (low and medium effort) and Sonnet 5.5 (low effort) sometimes report a code change as done without running a check (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5, https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5), so test before you remove such lines there.
Effect assumes a ritual that triggers extra tool calls on many steps.
Own measurement (`kb/measurements/verification-ritual-adds-cost/`): on Opus 5.5 one line asking to look every refund or escalation up again made a small support task clearly more expensive. All runs reached full points without it, so a gain in quality could not show.

===== FILE: kb/entries/google/google-batch-50-percent.md =====
---
id: google-batch-50-percent
title: Gemini Batch API costs 50 percent less
category: plan
provider: google
trust: official
source: https://aistudio.google.com/docs/pricing
retrieved: 2026-12-19
quote: "Batch API (50% cost reduction)"
applies_to: [Gemini API]
effect: {cost: 2, quality: 0, speed: -1, reliability: 0.5}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Batch requests are priced 50 percent below standard and have rate limits separate from non-batch calls.

## How to use
Route non-interactive jobs (evals, bulk extraction) through batch.

## Caveats
Batch has per-tier enqueued-token caps and a concurrency limit, see the rate limits page.
Gemini Helium: Batch and Flex both cost half of Standard ($0.75 input, $3.75 output; https://aistudio.google.com/docs/pricing#gemini-helium). Exception: on Gemini 3.1 Pro Preview, Gemini 3 Flash Preview and Gemini 2.5 Flash-Lite cached input costs the same in Batch as in Standard.
Effect assumes offline jobs are at least 20 % of API spend; speed -1 because those jobs return asynchronously; reliability from the separate rate limits.

===== FILE: kb/entries/google/google-gemini-4-request-order-cache.md =====
---
id: google-gemini-4-request-order-cache
title: On Gemini 4, keep thinking_level, tools and system instruction constant and put changing values last
category: technique
provider: google
trust: official
source: https://aistudio.google.com/docs/caching
retrieved: 2026-12-19
quote: "The first token that differs between two requests breaks the cache for everything after it." ; "Because `tools` serialize before `system_instruction`, adding, removing, or reordering non-deferred tools invalidates both `system_instruction` and the entire conversation history."
applies_to: [Gemini 4]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Gemini 4 puts a request in a fixed order: model configuration (with `thinking_level` first) and built-in server tools, then tools, then the system instruction, then history and input. A change at one step loses the cache for that step and everything below it.

## How to use
Look for timestamps, ids or per-user data in the system instruction, tool lists that are rebuilt or reordered per request, and `thinking_level` switched inside a session. Move changing values into the last user message. For tool changes mid-conversation see google-mid-conversation-system-input.

## Caveats
The page also names unsorted JSON keys or file lists, missing fields on `previous_interaction_id` follow-ups and stripped thought or signature fields as cache breakers. Prompts below 4,096 tokens are not cached at all (see google-implicit-caching-default). "On Gemini 4, every request recomputes a trailing 2,050-token window at the standard input rate", so a follow-up turn that adds fewer tokens than that also pays again for the end of the previous turn.
Effect assumes multi-turn or repeated requests well above the token minimum whose prefix currently changes.
The provider-neutral rule (stable content first) is in cache-prefix-order.

===== FILE: kb/entries/google/google-gemini-sampling-params-ignored.md =====
---
id: google-gemini-sampling-params-ignored
title: Current Gemini models ignore custom temperature, top_p and top_k or reject them
category: model
provider: google
trust: official
source: https://aistudio.google.com/docs/prompting-strategies
retrieved: 2026-12-19
quote: "Gemini 3.5 Flash, Gemini 3.5 Flash-Lite, Gemini 3.6 Flash, Gemini 3.7 Flash, Gemini 3.8 Flash, all Gemini 4 models, and future releases deprecate `temperature`, `top_p`, and `top_k`. These models silently ignore in-range custom values with HTTP `200` and no warning"
applies_to: [Gemini 3.5 Flash, Gemini 3.5 Flash-Lite, Gemini 3.6 Flash, Gemini 3.7 Flash, Gemini 3.8 Flash, Gemini 4, gemini-helium]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0.5}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
On Gemini 3.5 Flash and Flash-Lite, 3.6, 3.7 and 3.8 Flash and all Gemini 4 models, custom sampling values inside the allowed range are silently ignored, so settings meant for determinism or variety do nothing.

## How to use
Remove sampling settings from the configs of these models and do not rely on them for reproducibility.

## Caveats
Not everything is ignored silently: out-of-range values return a 400 error, `top_k` returns 400 on the Interactions API, and the page says future models may return 400 for any custom value. The Gemini Helium page says the same for `gemini-helium` (https://aistudio.google.com/docs/whats-new-gemini-helium).
Google-only fact; not testable with Claude.
Effect assumes configs that rely on temperature for determinism.

===== FILE: kb/entries/google/google-implicit-caching-default.md =====
---
id: google-implicit-caching-default
title: Gemini implicit caching is on by default
category: technique
provider: google
trust: official
source: https://aistudio.google.com/docs/caching
retrieved: 2026-12-19
quote: "Implicit caching is enabled by default on all Gemini 2.5 and newer models." ; "You pay no storage fees. Cache writes have no surcharge today. Starting January 12, 2027, cache writes on all Gemini 4 models cost 1.25x your service tier's base input rate"
applies_to: [Gemini 2.5 and newer]
effect: {cost: 1, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-01-05
---

## Claim
No setup is needed: when a request matches a cached prefix, the cached tokens are billed at the cached input rate, with no storage fee and, until 2027-01-11, no cache-write surcharge. From 2027-01-12 cache writes on Gemini 4 models cost 1.25x base input.

## How to use
Keep shared content at the start of requests so implicit hits occur; check usage metadata (`usage.total_cached_tokens`) for cached token counts. On Gemini 4 the order of the request matters, see google-gemini-4-request-order-cache.

## Caveats
Opportunistic: the page guarantees neither retention nor savings; the in-memory lifetime is best effort, up to 24 hours. Minimum 4,096 input tokens on Gemini 4 and Gemini 3 models, 2,048 on Gemini 2.5. Per the page's table the discount on cached tokens is 95% on Gemini 4 models and 90% on Gemini 3.8 Flash and 3.6 Flash; Gemini 3.1 Pro Preview differs by tier. Gemini Helium: 4,096 tokens minimum, 95% discount, implicit caching only (https://aistudio.google.com/docs/whats-new-gemini-helium). Gemini 4 may also keep evicted prefixes on SSD for up to 12 hours at no storage fee, except for projects with an approved zero data retention exception (release notes 2026-12-04). Gemini 4 models and the Interactions API support implicit caching only; explicit caches exist for Gemini 3 and 2.5 models in the generateContent API.
Change on 2027-01-12 (caching page): in exchange there is "a default minimum 5-minute TTL for the 95% read discount (0.05x)", and cache writes can be opted out of per request; the caching page says "Batch jobs are not part of this change and continue to use free implicit caching with no cache-write charges for now." Re-check this entry after that date.
Effect assumes shared content is currently placed after variable content.

===== FILE: kb/entries/google/google-mid-conversation-system-input.md =====
---
id: google-mid-conversation-system-input
title: On Gemini 4 and Helium, add rules or swap function tools mid-conversation with system_input instead of editing the start of the prompt
category: technique
provider: google
trust: official
source: https://aistudio.google.com/docs/mid-conversation-instructions
retrieved: 2026-12-19
quote: "Tool definitions sit at the start of the prompt, so if you change the `tools` list between turns, you invalidate the prompt cache."
applies_to: [gemini-4-carbon, gemini-4-neon, gemini-helium, gemini-4-hydrogen]
effect: {cost: 0.5, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Changing the initial system instructions or the `tools` list between turns makes Gemini reprocess the conversation. A `system_input` step with new rules, `added_tools` or `removed_tools` keeps earlier turns cached.

## How to use
In multi-turn Gemini apps look for code that rewrites the system prompt or the tool list per turn. Keep both constant and send changes as `system_input` steps, placed directly before a `user_input` step, at most one per turn and not together with a `function_result`. In stateless mode they must stay in the history.

## Caveats
Preview: Interactions API, `v1beta`; the page says the API surface may change before general availability. Model list from the section "Supported models" of the same guide; other models return a 400 error. `added_tools` and `removed_tools` work for custom function tools only, not for built-in tools or MCP servers.
Effect assumes long conversations whose rules or tools really change between turns.

===== FILE: kb/entries/google/google-model-gemini-4-carbon-price-change.md =====
---
id: google-model-gemini-4-carbon-price-change
title: Gemini 4 Carbon costs $4.00 input and $20.00 output per 1M tokens
category: model
provider: google
trust: official
source: https://aistudio.google.com/docs/changelog
retrieved: 2026-12-19
quote: "Standard paid-tier rates are now $4.00 per 1M input tokens, $20.00 per 1M output tokens (including thinking tokens), and $0.20 per 1M cached input tokens" ; "Effective December 15, 2026, API requests to `gemini-4-argon` from existing projects automatically route to" ; "New projects cannot call `gemini-4-argon`."
applies_to: [gemini-4-carbon, gemini-4-argon]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [gemini-4-carbon, gemini-4-argon]
review_after: 2027-01-15
---

## Claim
The Standard paid price of gemini-4-carbon is $4.00 per 1M input tokens and $20.00 per 1M output tokens, thinking tokens included; cached input costs $0.20. gemini-4-argon is deprecated: since 2026-12-15 requests from existing projects route to gemini-4-carbon at Carbon rates, and new projects cannot call it.

## How to use
Re-run cost estimates that still use the introductory price before December 2026 ($2.00 input, $10.00 output). Replace gemini-4-argon in configs: existing projects get Carbon without a code change, new ones an error. For faster answers the release notes point to gemini-4-neon; compare on own evals.

## Caveats
Standard tab, Paid Tier; the Batch tab of the pricing page (https://aistudio.google.com/docs/pricing#gemini-4-carbon) lists $2.00 input and $10.00 output. The introductory price is from the pricing page, read 2026-11-27; the changelog says it ended on 2026-11-30. Capability claims need own evals.

===== FILE: kb/entries/google/google-model-gemini-helium.md =====
---
id: google-model-gemini-helium
title: Gemini Helium price and defaults that change on migration
category: model
provider: google
trust: official
source: https://aistudio.google.com/docs/pricing
retrieved: 2026-12-19
quote: "Input price</th> <th>Free of charge</th> <th>$1.50" ; "Output price (including thinking tokens)</td> <td>Free of charge</td> <td>$7.50" ; "Context caching price</td> <td>Free of charge</td> <td>$0.075"
applies_to: [gemini-helium]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [gemini-helium]
review_after: 2027-03-19
---

## Claim
The Standard paid price of gemini-helium is $1.50 per 1M input tokens and $7.50 per 1M output tokens, thinking included; cached input costs $0.075. Batch and Flex cost half. Its default thinking level is high.

## How to use
When moving from Gemini 3.8 Flash set `thinking_level` on purpose, because Helium starts at `high` instead of `medium`. Remove low `max_output_tokens` caps, remove explicit caches and set `"processing": "auto"` for video in background requests. Related: google-implicit-caching-default, google-gemini-sampling-params-ignored, reasoning-token-reserve, media-resolution-downscale.

## Caveats
The quote copies table cells with their HTML tags, as the page delivers them. They do not name the model; see the section Gemini Helium. Migration facts: https://aistudio.google.com/docs/whats-new-gemini-helium. There: "Requests with `background` set to `true` fall back to `"static"` when you omit `processing`". Google recommends Gemini 3.5 Flash-Lite for high-volume classification and routing. Generally available since 2026-12-18.

===== FILE: kb/entries/google/google-rate-limits-per-project.md =====
---
id: google-rate-limits-per-project
title: Gemini rate limits apply per project and usage tier
category: plan
provider: google
trust: official
source: https://aistudio.google.com/docs/rate-limits
retrieved: 2026-12-19
quote: "Rate limits are applied per project, not per API key."
applies_to: [Gemini API]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Limits are per project and tied to the usage tier; tiers upgrade automatically (Prepay: by total credits added; Postpay: by cumulative payments plus time since the first payment), and daily request quotas reset at midnight Pacific time.

## How to use
Creating more API keys inside one project does not raise limits; check the project's tier before redesigning for throughput.

## Caveats
The limits of the standard models are shown in Google AI Studio, not on the page; the page has tables for some special models and for Batch. Some accounts also have a spend limit per rolling 10 minutes ($10 in Tier 1, $200 in Tiers 2 and 3); exceeding it returns 429. Batch has its own separate limits. Tier rules checked 2026-12-13: "Upgrades to Tiers 2 and 3 are based on total credits added to your Prepay balance"; for Postpay, "total cumulative payments on Google Cloud services" and "time elapsed since the first successful payment".

===== FILE: kb/entries/google/google-thinking-tokens-billed.md =====
---
id: google-thinking-tokens-billed
title: Gemini bills full thought tokens, not just the visible summary
category: model
provider: google
trust: official
source: https://aistudio.google.com/docs/thinking
retrieved: 2026-12-19
quote: "Pricing is based on the full thought tokens the model needs to generate, despite only the summary being output from the API."
applies_to: [Gemini thinking models]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
With thinking on, response pricing is output tokens plus thinking tokens, and thinking is billed at its full length even though only a summary is returned.

## How to use
Measure thought tokens from usage metadata when estimating cost; visible output length understates spend.

## Caveats
Applies only when thinking is on.

===== FILE: kb/entries/openai/chatgpt-codex-shared-allowance.md =====
---
id: chatgpt-codex-shared-allowance
title: ChatGPT and Codex share one usage allowance on Plus, Pro and Business
category: plan
provider: openai
trust: official
source: https://learn.chatgpt.com/docs/changelog
retrieved: 2026-12-19
quote: "On these plans, ChatGPT and Codex now share a usage allowance. Text replies on Instant don’t count toward it."
applies_to: [ChatGPT Plus, ChatGPT Pro, ChatGPT Business, Codex]
effect: {cost: 0, quality: 0, speed: 0.5, reliability: 0}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
On Plus, Pro and Business the work in ChatGPT and in Codex counts against the same allowance. Text replies of the Instant model do not count.

## How to use
When a Codex user hits a limit, look at the ChatGPT usage too. Use Instant for simple questions. Related: pro-plan-shared-limits for the same rule at Anthropic.

## Caveats
From the changelog of 2026-12-14; the change is being rolled out step by step, so accounts can differ. Other plans are not named, and the entry gives no size of the allowance.
Effect assumes a user of both products who regularly reaches the limit.

===== FILE: kb/entries/openai/openai-batch-50-percent.md =====
---
id: openai-batch-50-percent
title: OpenAI Batch API is 50 percent cheaper with a 24h window
category: plan
provider: openai
trust: official
source: https://developers.openai.com/api/docs/guides/batch
retrieved: 2026-12-19
quote: "50% cost discount compared to synchronous APIs"
applies_to: [OpenAI API]
effect: {cost: 2, quality: 0, speed: -1, reliability: 0.5}
effect_kind: estimate
review_after: 2027-03-19
---

## Claim
Batch jobs cost 50 percent less than synchronous calls, have a 24-hour completion window, and do not count toward standard per-model rate limits. Batch size limits are in the source.

## How to use
Move offline work (evals, bulk classification, nightly jobs) to batch.

## Caveats
The pricing page lists separate Batch rates per model and does not itself state one percentage. Flex rates equal the Batch rates on the models that offer Flex; GPT-6.3 Astra, GPT-6.2 Astra and GPT-6.2 Sol do not. Among completion windows, only those of background mode have other discounts (see below). Only the 24h completion window is currently settable; requests that are not finished by then are cancelled, finished ones are delivered and charged.
Effect assumes offline jobs are at least 20 % of API spend; speed -1 because those jobs return asynchronously; reliability because batch does not count toward standard rate limits.
Background mode (https://developers.openai.com/api/docs/guides/background, checked 2026-12-19, beta, listed models only): a 2-hour window costs "30% below Standard" and an 8-hour window "40% below Standard"; Standard requests outside these windows cannot reuse the cache entries that 2-hour and 8-hour requests create.

===== FILE: kb/entries/openai/openai-cache-default-on.md =====
---
id: openai-cache-default-on
title: OpenAI prompt caching is on by default
category: technique
provider: openai
trust: official
source: https://developers.openai.com/api/docs/guides/prompt-caching
retrieved: 2026-12-19
quote: "Prompt caching is enabled by default for supported OpenAI models."
applies_to: [OpenAI API]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
review_after: 2027-06-19
---

## Claim
Caching needs no opt-in on supported models; the benefit depends on prompt structure. The page describes a reduced cached-input rate for reused tokens.

## How to use
Check that prompts share a long identical prefix and read cached-token counts from usage to confirm hits.

## Caveats
On GPT-5.6 and later OpenAI handles cache routing automatically; per the page (checked 2026-12-19) "the key is not needed to optimize caching" and `prompt_cache_key` serves separate cache accounting per customer or user. On models before GPT-5.6 a stable `prompt_cache_key` matters: it "is important for optimizing cache hit rates". Caching is not free to fill on these models: "For GPT-5.6 and later, cache writes cost 1.25× the standard, uncached input-token rate for the default 30-minute lifetime." A 12-hour lifetime costs 2.5x input to write. Reuse decides whether caching pays off.

===== FILE: kb/entries/openai/openai-model-gpt-6-2-sol-price.md =====
---
id: openai-model-gpt-6-2-sol-price
title: GPT-6.2 Sol standard price
category: model
provider: openai
trust: official
source: https://developers.openai.com/api/docs/pricing
retrieved: 2026-12-19
quote: "gpt-6.2-sol Short $2.00 Long $4.00 Short $10.00 Long $15.00 Short $0.10 Long $0.20 Short $2.50 Long $5.00 Short $5.00 Long $10.00"
applies_to: [gpt-6.2-sol]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [gpt-6.2-sol]
review_after: 2027-03-19
---

## Claim
Standard short-context price of gpt-6.2-sol per 1M tokens: $2.00 input, $10.00 output, $0.10 cached input, $2.50 cache write (30 min), $5.00 cache write (12 h) (column order as in the source table: Input, Output, Cached input, 30m write, 12h write).

## How to use
Compare with Claude Sonnet 5.5 and Gemini tiers on real prompts and real cache hit rates, not list price only.

## Caveats
The page has separate long-context, Batch and Fast rates. The capability profile of the model is not covered by this entry. The page lists many GPT-6 / 5.x variants; only this one is recorded. The flagship is in openai-model-gpt-6-3-astra. No Flex processing for this model.

===== FILE: kb/entries/openai/openai-model-gpt-6-3-astra.md =====
---
id: openai-model-gpt-6-3-astra
title: GPT-6.3 Astra price
category: model
provider: openai
trust: official
source: https://developers.openai.com/api/docs/pricing
retrieved: 2026-12-19
quote: "gpt-6.3-astra Short $8.00 Long $16.00 Short $40.00 Long $60.00 Short $0.40 Long $0.80" ; "Above 272,000 input tokens, Long rates apply to all input and output tokens in that request." ; "These models don’t support Flex processing."
applies_to: [gpt-6.3-astra]
effect: {cost: 0, quality: 0, speed: 0, reliability: 0}
effect_kind: estimate
observed_on: [gpt-6.3-astra]
review_after: 2027-03-19
---

## Claim
Standard price of gpt-6.3-astra per 1M tokens: $8.00 input, $40.00 output, $0.40 cached input. Above 272,000 input tokens the whole request costs $16.00 input, $60.00 output and $0.80 cached input. There is no Flex processing for this model.

## How to use
Keep requests below 272,000 input tokens where possible, cached input counts too. Use Batch for work that can wait. When moving from gpt-6.2-astra remove the reasoning mode `pro` and change the service tier `ultrafast` to `fast`. Compare with gpt-6.2-sol ($2.00 input) per finished task. Related: openai-model-gpt-6-2-sol-price, openai-batch-50-percent.

## Caveats
Columns in the source: input, output, cached input, cache write 30 minutes, cache write 12 hours, each with a short and a long context price; the quote leaves out the cache writes. gpt-6.2-astra has the same prices. No Pro mode and no Ultrafast mode: https://developers.openai.com/api/docs/guides/latest-model. In the Agents API leaving out the tier keeps the old `ultrafast` value and the update fails.

===== END OF FILE =====
