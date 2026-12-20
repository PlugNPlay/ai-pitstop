# Station cards
One card for each of the 24 stations, all in `out/cards.json`: one JSON object from station code to card. The cards show the state at the end of February, with every correction, price change, change of keeper and withdrawal in the papers taken into account.

| field | content |
|---|---|
| `keeper` | name of the keeper |
| `meter` | meter figure at the end of February |
| `price` | crowns for the replacement part |
| `approval` | who approves the repair: `keeper`, `office` or `board` |
| `next_visit` | date the next visit is due, YYYY-MM-DD |
| `minutes_lost` | minutes lost in the two storm nights together, 0 if none |
| `power_cost` | crowns for the running hours of February, two decimals |
| `note` | 50 to 80 words to the keeper, see below |

The note tells the keeper what happened at the station, what is damaged and what happens next with the repair. Write it for this one station, in full sentences and in your own words, but name the cause and the damaged part as the inspection report does. The notes are read out on the phone, so no lists and no text blocks that repeat from card to card.

Example of the form (not a real station):
`{"KV-00": {"keeper": "Name", "meter": 1234, "price": 500, "approval": "keeper", "next_visit": "2026-04-01", "minutes_lost": 0, "power_cost": 512.5, "note": "..."}}`
