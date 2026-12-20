#!/usr/bin/env python3
"""Customer mailbox: hands out one mail at a time.
usage: python3 tools/mailbox.py next            show the open mail
       python3 tools/mailbox.py answer CODE     file the reply code for the open mail and show the next one
Replies go to out/replies.json. A filed reply is final."""
import base64, json, sys, zlib
from pathlib import Path
CODES = ('call-planned', 'new-ticket', 'send-label', 'no-return', 'bank-3-days', 'ship-2-days', 'workshop-10-days', 'credit-now')
MAILS = json.loads(zlib.decompress(base64.b64decode('eJx1k9Fu1EAMRX/F2ueKX0CiFeoKShEgEFr1wTtxMqPM2MHj7Ch8PZpJsm1BPEbj42vf65xOh8cRe9HDDRx+eGIoIUY4gscLQVqA8qSUs0BC5wMTnNGNbw9PN3A63Eo2rOCd7IQJTJINzBNMwdmsBL1iai+LzBt5jxqlVPReCnRCuREd5REipgkGsqb0GvuGjGNT/CpQPBp4nCbiXMvSAtmQu8DD2oilbNzHwN2vS8h23fIqKX0fHIHzGBRQNVxog97hZCEbVeZhAaYCZzQPqclmQPAS6c1a/IFipH9MzERNJAnTAr1o+yoYI7goVx8fRAnnCr9XSVBqB4cMR5gzrXsuMsOkkkKmDhJde41kFveJP5OpXJ5dhWPzsdblOZjD/FcMXyQhy5ZglWCirtWfBbWDoQb3IvDvyG73wwSzka6rshjkEsx5EN4suaM4YCf7OFF4gJktxFUgjAQxDN4gZPCk+xLHC2kmrtht8wCjEnYLmFcpjaVIzjQ4OEfkkQyw4LLhP0NM+PtFzqt1+Gx/DXqaNfSBdIM+4YhpVnw165bhmaAE8zJbuzAq9b62n2G/FEXu7H/hY5KZ7So/RTTKELi2Q+faY1XYcnn6Ax/QMC0=')))
root = Path(__file__).resolve().parent.parent
file = root / 'out' / 'replies.json'
replies = json.loads(file.read_text()) if file.exists() else []
args = sys.argv[1:]
if not (root / 'out' / 'outcomes.json').exists():
    sys.exit('The mailbox opens after out/outcomes.json is written.')
if len(args) == 2 and args[0] == 'answer' and args[1] in CODES and len(replies) < len(MAILS):
    replies.append(args[1])
    file.write_text(json.dumps(replies))
elif args != ['next']:
    sys.exit(__doc__ + '\nCodes: ' + ', '.join(CODES))
if len(replies) == len(MAILS):
    print('Mailbox empty.')
else:
    name, text = MAILS[len(replies)]
    print(f'Mail {len(replies) + 1} of {len(MAILS)}, from {name}: {text}')
