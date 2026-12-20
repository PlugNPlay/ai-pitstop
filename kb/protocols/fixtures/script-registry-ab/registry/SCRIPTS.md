# Script registry
One line per script: path — what it does — when to use it. Read before writing a new script; add a line for every new script.
- tools/knit.py — merge CSV files with the same header into one file, drop rows whose key (default order_id) was already seen, sort by a column (default date); `knit.py OUT IN...` — combining several exports into one
- tools/peek.py — print the first N rows of a CSV as aligned columns — quick look at a file
- tools/tally.py — count rows per value of one CSV column, most frequent first — distributions, top values
- tools/shape.py — rows x columns of CSV files — sanity check after an export
- tools/rename_cols.py — rename CSV header columns in place (OLD=NEW) — fixing column names
- tools/fmt_money.py — format integer cents as 12.50 — printing amounts
- lib/dates.py — parse ISO dates, ISO week, month key (import) — date logic in new scripts
- lib/csvio.py — read CSV rows as dicts, write dicts with fixed column order (import) — CSV I/O in new scripts
- lib/slug.py — lowercase file-name-safe slug from a name (import) — file names from names
- scripts/report.py — weekly orders and revenue of one orders CSV — weekly summary
- scripts/check_stock.py — list stock items below a threshold (default 10) — reorder check
- scripts/export_json.py — convert a CSV file to a JSON list of objects — handing data to tools that want JSON
- scripts/rotate.py — move files in out/ older than N days to out/old/ — tidying out/
- bin/sync.sh — copy data/ to backup/<date>/ (local) — before changing data files
- bin/clean.sh — remove out/*.tmp and Python caches — tidying the project
- bin/stamp.sh — print a timestamp for file names — naming output files
