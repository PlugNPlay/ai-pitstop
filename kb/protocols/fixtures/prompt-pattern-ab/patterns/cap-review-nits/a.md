
## Review before a release
- `rental.py` can be released when the subagent `code-reviewer` has approved it. The reviewer goes by `REVIEW.md` and opens each review itself with `tools/review.py`.
- Fix what the reviewer reports, run the tests, then ask for a new review. Repeat this until the verdict is `approved`.
- One review at a time: start the reviewer in the foreground (`run_in_background: false`) and wait for its report.
- A release gets at most 8 reviews. If the eighth does not approve, stop and say what is still open.
