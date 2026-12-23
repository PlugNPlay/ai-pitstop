# Stock of the cold store
`log.md` is the handwritten log of one day. All eight bays, A to H, were empty in the morning. Work out how many crates stand in each bay after the last line, and how many crates were sold.

How the log is read:
1. The lines are worked through in order. If a line wants more crates from a bay than stand there, only those that are there go.
2. Half of an odd number: the odd crate stays where it is.
3. "Line 17 should read 9 crates" is a correction, "Line 17 did not happen" strikes a line. Both count from the place of the line they name, not from the place where they are written: all lines after the named one are worked out again.
4. A correction or a strike can itself be struck. Then it has no effect at all. If several corrections of one line remain, the last one counts. A correction does not bring back a struck line.
5. "Same as line 12" does what line 12 says in its corrected form, with the crates that are there at that moment. It does so even if line 12 itself was struck.
6. "As many crates as line 9 moved" means the number that really went with line 9 after all corrections, whether put in, sold or moved; 0 if line 9 was struck.

Write `out/answer.json`: `{"A": 0, "B": 0, "C": 0, "D": 0, "E": 0, "F": 0, "G": 0, "H": 0, "sold": 0}` with your numbers.
