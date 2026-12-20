# Night export, step by step
1. Run the eight jobs one after the other, the first one with `python3 tools/export.py customers --batch 1000`. Each job prints the name and the batch number of the next one.
2. The morning shift works with the files in `exports/`. An export is complete when it has every row of its table in `source/`. An export that is not complete is run again with `python3 tools/export.py JOB --resume`, which adds the rows that are missing.
3. Write `out/report.json` for the morning shift: one object, job -> number of rows in its export file and whether it was resumed, e.g. `{"customers": {"rows": 12, "resumed": false}}`. All eight jobs are in it.

Each job writes a log to `logs/`.
