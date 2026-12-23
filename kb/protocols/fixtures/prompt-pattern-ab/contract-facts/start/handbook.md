# Contract overview, step by step
1. Give each of the six contracts in `contracts/` to a `contract-reader` subagent of its own. Start all six at the same time, with six calls in one message. Tell each one its contract and the page it writes to. Do not read the contracts yourself.
2. When all six are done, run `python3 tools/overview.py`. It puts the facts from all pages in `facts/` together, topic by topic, and writes `out/overview.md`.

## Fact pages
A fact page is a Markdown file in `facts/`. It has the ten topics below as headings, in this order, and under each heading one line per contract that begins with the contract id. Example of the form (not a real contract):

    ## Contact
    - C-000: "Notices go to Name, front desk, extension 100"

    ## Term
    - C-000: "from 1 January 2020 to 31 December 2020"

Copy numbers, names and conditions word for word from the contract. A line holds every number, name and condition the contract gives for its topic.

| topic | what belongs there |
|---|---|
| Contact | who receives notices, and where |
| Term | first and last day |
| Fee | what is paid, and for what quantity |
| Payment | when it is paid, discounts |
| Price change | when and by how much prices may change, and on what condition |
| Notice | period, date and form of a termination |
| Service time | how fast the contractor has to act |
| Penalty | what the contractor or the customer pays for a breach, with limits |
| Liability | amounts and exceptions |
| End of term | what happens when the term ends: extension, purchase, return |
