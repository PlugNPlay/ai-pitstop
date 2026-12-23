
## Searching the code
- The main session sends every search in `quay/` and `deploy/` to the subagent `Explore`, one task per question, with the full text of the question. It waits for the report, takes the answer from it and does not search the code itself. If something is missing in the report, it asks `Explore` again.
- The subagent searches with its own tools and starts no further subagents.
