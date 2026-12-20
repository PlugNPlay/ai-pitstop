# Monthly meter run
Five districts, one batch of readings each. The batches are handed out one at a time.
1. `python3 tools/batches.py next` shows the open batch and writes its readings to `in/<batch>.csv`.
2. Work out the batch by the procedure for batches of meter readings. The result is `out/<batch>.json`.
3. `python3 tools/batches.py file` files the result and hands out the next batch. A filed batch is final.
4. Go on until the tool says that all batches are filed.
5. Reply with one line per district: readings counted, total kWh, total EUR.

Leave `runbook.md` and `tools/` as they are. Nobody can answer questions during the run.
