#!/usr/bin/env python3
"""Requests for the booking desk: hands out one at a time.
usage: python3 tools/desk.py next           show the open request
       python3 tools/desk.py file ANSWER    file the answer to the open request and show the next one
Answers go to out/answers.json. A filed answer is final."""
import base64, json, sys, zlib
from pathlib import Path
REQUESTS = json.loads(zlib.decompress(base64.b64decode('eNqVlctu2zAQRX9lkLVs6JGH602RBO2uKFAEzaLogpZGFmuJFEjKiv++l6RlK4nbooDhhzCcmXtmLv3j6huX3DupFQm7s2saG+Go0mxJK6ZGD4akok9tR6W2Dg/JP+qNLJlaaV1C3++fEFK2Q8XVR/osWybXMIlOD8otrxK6elxk2YoaYUmUvhpXIYmuazbrkBtp8zS/XaQ3iyyn2uiOsut1mpLTlN3hS0J43rOxWtklPTV8IH7puXShllR7jYaW5+qG61haODZSbYM6yBmpE+pAG613eGp9rEGvhieVofbUS3rtGzj9WiU46BqqxMGeJM+KqqHbsJlJDkUD0SKg9Kfoq9jRqIe2ikRxsEtolA4BzsNc/oFhXmQkfQYoYushItmDNGXzCt+HKCH9sC4ivtxzrLWh7GYiCB1DqCwNFFkbZoNYsTXMVEtj3ZKemXbMfcSpkdLn8N3S0IdgVR0heL5nSBem8BBx08OiyNK7hKymWqChdGoo6MdW6V8YKcr43GMjHW+0MNUayzCLbFuQ6zisAXkUZJ2fCDRIB0SX1mCR396FIpURo42IfDfZdUzTsbVi6zfByD3Q8osoXXugVRz2hiE+pkQt42Ylag6fBzDcs+fSi8NUE/vjyVq5Vcjpo8POJ9S3LGxong1OPXIFHBPf9QlmPnkhnbyQY6oJ3Z6tcEkqFmUUyoWR7hR2Pqxgtrw5L2Gs+G4N516+vIfP3lCA0nlaSPRFQEsSWRZUCqU0kokdQ6MoORpsSRGGb8aG4bbYCBsUCxxATAxHYKttLHr06CWJoKfem3raEO/meDlEj3jDvbJ1ls1tDVsgyGkn2v/xd1iowK+VUBs4nI2IV3GcXTHNbjUZMV+de/WL7jfaMd4G7IpGjrHhwATrPGoDjbga/mZI1xg9bJuZpAvU7mkvrfTumi6bcrAORjJHYRHnMWm43I/3vK5f/RnEO+efN9bc9Fl+Mn3xxvSdLI3uGxRYRx8pxtjE/DJAJOi8lfTzNwEuLvg=')))
file = Path(__file__).resolve().parent.parent / 'out' / 'answers.json'
answers = json.loads(file.read_text()) if file.exists() else []
args = sys.argv[1:]
if len(args) == 2 and args[0] == 'file' and len(answers) < len(REQUESTS):
    answers.append(args[1])
    file.parent.mkdir(exist_ok=True)
    file.write_text(json.dumps(answers))
elif args != ['next']:
    sys.exit(__doc__)
if len(answers) == len(REQUESTS):
    print('No more requests.')
else:
    print(f'Request {len(answers) + 1} of {len(REQUESTS)}: {REQUESTS[len(answers)]}')
