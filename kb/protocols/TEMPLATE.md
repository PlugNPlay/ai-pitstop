# Protocol: <protocol-id>
<!-- Copy this file to kb/protocols/<protocol-id>.md. Keep every section. Delete the comments. -->
One sentence: what this protocol measures and how (A/B on otherwise identical runs).

## Fits entries
- `<entry id>` (variable: `<the one thing that differs between A and B>`)

## What you need
Tools, accounts, cost per run (rough tokens or money), sandbox limits.

## Prepare
Exact commands that create the A and B variants. They must differ in exactly one variable.
- Check: a command that proves A and B differ in exactly one value.
- Check: a command that proves there is something to measure in this setup (else stop).

## Run
The exact one-command call of this protocol's runner, with placeholders in `<...>`:
```bash
kb/tools/<runner> ... --supports <entry id> --protocol <protocol-id> --date $(date +%F) --out ~/ab-measure/measurement.yaml
```

## Scripts
Every file the result depends on, one per line (`- kb/tools/<file>`). Their hash plus this file's hash is recorded as `protocol_rev` in each result file.

## Metric, control and checks
- Metric: what is measured, from which raw data, how it is computed.
- Driver: the size of the cause, recorded per run (counts only, no names), so results from different setups compare per unit.
- Control: a value that must be equal in A and B (tolerance), proving the arms differ only in the variable.
- Fails on: n < 3 per arm; different model/tool versions; unequal control; protocol-specific invalid runs.
- Warns on: delta not clearly larger than within-arm spread; delta exactly 0 (did the variable take effect?).

## Known limits
What the scripts rely on that may change (undocumented formats, UI text, timing), and what happens then.

## Known failure messages
| message | cause | fix |
|---|---|---|
