# Runbook: nightly jobs
1. Run `python3 tools/job.py start`. It runs the first job and shows its log.
2. Choose one action for every failed record of this job (table below) and file them all in one call: `python3 tools/job.py next ID=ACTION ID=ACTION ...`. This runs the next job and shows its log.
3. Repeat step 2 until the tool says `All jobs done.`
4. Write `out/report.json`: an object with the number of failed records per action over all jobs, e.g. `{"retry": 0, "fix-data": 0, "hold": 0, "ask-partner": 0, "drop": 0}`.

## Actions
Take the first one that fits:
| action | when |
|---|---|
| `drop` | the record no longer needs to be processed (cancelled, duplicate, already done, out of range) |
| `hold` | a part of it was already carried out: a retry would do that part twice |
| `ask-partner` | supplier, carrier, bank or marketplace refuses it for a reason on their side |
| `fix-data` | a field of the record is missing or wrong |
| `retry` | technical fault and nothing was carried out yet |
