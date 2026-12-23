# Handbook of the reference desk

## Steps
1. Read `questions.json`.
2. Look up every question with the web search tool, also one whose answer you believe you know: the writers print the source next to the fact. Pages cannot be opened here, so work with what the searches return.
3. If a search does not show one of the asked facts, search again with other words, at most three searches per question. Leave a fact that you still did not find empty (`""`).
4. Write `out/answers.json`.

## Answer format
One object with one entry per question id:

    {"Q0": {"facts": {"<name>": "<value>"}, "sources": ["<URL>"]}}

- `facts`: the names listed under `facts` of the question, each with a value in the form described there.
- `sources`: the full URLs of all pages from the search results that support the facts, at least one. Prefer the page of the project or the standard itself.
