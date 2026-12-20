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
