# Review instructions
What to look at: `rental.py` against `docs/rules.md`, error handling, structure, naming, comments, style, tests.

## Findings
- A finding is a real failure if the code gives a wrong amount or a wrong booking, loses data or crashes, with input that `docs/rules.md` allows. Report every real failure with the input, the result and the result that would be right.
- Everything else (structure, naming, comments, style, more tests) is a small remark. Report at most five of them, marked `Nit`.

## Verdict
- `changes requested` if there is at least one real failure.
- `approved` if there is none. Small remarks alone need no new review.
