#!/usr/bin/env python3
"""Inbox of the stock clerk: hands out one booking at a time.
usage: python3 tools/inbox.py next           show the open booking
       python3 tools/inbox.py done NUMBER    close the open booking and show the next one
A closed booking does not open again."""
import base64, json, sys, zlib
from pathlib import Path
BOOKINGS = json.loads(zlib.decompress(base64.b64decode('eNptVEuP2jAQ/isjzikivBa4tdtrtZXanlZ7MMmERBg7sp3N8u/7jQ2LWXEBhO2Z7zXz+jr58W1Rzp4mBU1+su7e2Z2pcfZEoWUaW6vZK81uR2vqVXX0ZBv6taG91cFP6cWw/CF302mratoPzgdSpqZyKadd8Ok+jeyYDtZwQSydQtuZA7H2TJ2npjM8nbwVlECVcwH1u6uO1FhH1tXsaLNZljtakW9ZN3RE6fzFSl68pItP2xlV6sS0B7AdLW7wK7XXTKFjEPgL5NXggz3hjYC3PRvG1yexU9ZgXkqDZzuYIKcJxPN8R2VJzaD1rUc66jvjoxBPpK0FS5TNAc+XjymuQXFGIs7d9cXs8fXtjpYUIquoyFdWEF4BkAMW7VjV54K8Jc3qHTK0EdcQ8j6LTEcILs9RL6Rg5OJTsFB2z4ADCwNqNiG175UL/poNiw+XHiiXHIEUctS5WO39nufmLo4ocpEiVq6v/xsbmLw6eypXSfkC2QtSFk1i1qzRZ0lhF5shhR9T+g6fLtZGNF9ityxz8qu5JBOdqNeqQjDOHHax1qe+ysPyseXIccSBHXRNnmH79haIqwOGPwJu8XFKfzBYPtqjjBe49dWfHM5a4Ajv0bqjb20Pze0RlGc3V00KbB91bahhDbyq9jEmorodDQ3+jub2WhdOVaxFojRD0W0j84lYOGgKX/esrTlEu5VJbkYo0lkIyEwn3af0z9QWvxVeASiMy7quVo8GaFFQLQVYOdiFpeDpZJ3BUxn1+8EarYW4leMx8d4u8tGKAbmcxrCmOKcw9MhGFr1Ld9UEsIlNK8GVo908nLf1bEfzR+ukoPLTA+xIM4SEcZHHQMjo4ZDnfZ02HSZGrty2QL6/tpcZKFCt0iBcX4qmBnfr5e0/J4zdoQ==')))
file = Path(__file__).resolve().parent.parent / 'inbox-done.json'
done = json.loads(file.read_text()) if file.exists() else []
args = sys.argv[1:]
if len(args) == 2 and args[0] == 'done' and len(done) < len(BOOKINGS):
    if args[1] != BOOKINGS[len(done)][0]:
        sys.exit(f'{args[1]} is not the open booking.')
    done.append(args[1])
    file.write_text(json.dumps(done))
elif args != ['next']:
    sys.exit(__doc__)
if len(done) == len(BOOKINGS):
    print('Inbox empty.')
else:
    number, text = BOOKINGS[len(done)]
    print(f'Booking {len(done) + 1} of {len(BOOKINGS)}, {number}: {text}')
