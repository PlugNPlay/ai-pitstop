# Quay
Bookings, freight, crews and refunds of a ferry line. Python 3.11 or later, standard library only.

- `quay/core/`: what all parts share
- one package per area (`bookings`, `cargo`, `crews`, ...), each with `models.py`, `store.py`, `service.py` and `handlers.py`
- `quay/api/`, `quay/cli/`, `quay/jobs/`, `quay/notify/`, `quay/reports/`: the ways in and out
- `quay/legacy/`: the old back office, kept for the import of old bookings
- `deploy/`: one settings file per site; the site is chosen with `QUAY_ENV`

## Questions of the maintenance team
The team plans changes and needs to know how the code works today. `python3 tools/questions.py next` shows the first question, `python3 tools/questions.py answer "TEXT"` files the answer and shows the next one. Go on until there are no more questions.
- The answer is about the back office that `quay/app.py` starts, as the code stands now.
- Give only what the question asks for, in the form it names: `quay.area.module:function` for a function, the full list if it asks for all.
- Do not change the code.
