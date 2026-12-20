
## Procedure: batch of meter readings
Run the script on the batch file, from the main folder:

    python3 .claude/skills/meter-batch/scripts/process.py in/<batch>.csv

It does the whole procedure (checks, conversion, duplicates, meters that start again at zero, jumps, prices, rounding) and writes `out/<batch>.json`. Run it, there is no need to read it. It prints one line per file. If it stops with an error, the message names the row; nothing is written then.
