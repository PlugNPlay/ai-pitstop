#!/usr/bin/env python3
"""Customer questions: hands out one question at a time.
usage: python3 tools/desk.py next            show the open question
       python3 tools/desk.py answer CODE     file the code for the open question and show the next one
Codes go to out/answers.json. A filed code is final."""
import base64, json, sys, zlib
from pathlib import Path
CODES = ('1-day', '3-days', '7-days', '14-days', '30-days', '60-days', '0-eur', '3-eur', '6-eur', '12-eur', '25-eur', '40-eur',
         '1-year', '2-years', '3-years', '5-years', '10-years')
QUESTIONS = json.loads(zlib.decompress(base64.b64decode('eNp1VtGO3DYM/BXinhcLXHBB81Y0RdNc0EOKJkEQBHmgbdrWrSy5kpyN+/UdSrJvN2mBw+JsS9RwOBzq8+ebBxPE8s2Bbt6PQoGNI+fJejdIoLC4SL7vaVopiUsHMomi51Mk4450T0G4ozRyotUvlPCY8CjUcxNMSzxoPPzha6CzD6c4+hkbE5lInGNS7wOls6dZ/GzlSB81XOcRfea1fMWbn2++HOjzzXvfGI4K96OQFf4qdYXQ5BeXcF7MTx32cp+QRPKTD8GfiV2HoE6kyysGjtR6f8KSRhBE8jkH5EfAwVEoCnYg42Yl+TYHifFIypIPHTa1fhKc5enFc/rtw1//DRxAxJqvEtaawC/OyUk0gU/KSW9XhIq8xkKj7ohzMG4g/LZP2SlSfRsllbLoh9s7zRP/Bz/tWWf+c1gOAUcD9INxUp86ur0tm3jwR3oNXrTYBXdMxloalVXk1UlrOqm43/gwZNj3xHqWcRkON35JqOSrR8HOopEGb+612mGt35sAmh3N3oIxy1oVD/28dUhQhROTn2niErFG0fzGDV3Lboc3gIE4M+qFn1SIMJs+3rGduMDEycOYVLo9T8auVW1KlZ4p37hNeHtHq3DIdGSFeKeFR45QaEw4QUGBDT+Ly8odoZtGkE6vrEJzxqJlzoXLaWnHrXsQAOJZnIrlDPbZpU0Fr8UFcyo4z36xHVlzyqQnkOZdLuJ7Dg5Z+BT3FgJRyLvKFSkuudwTcPV4zIVj0GICzVqWiPplfiYVtwQ5PFGKgisNJ5E5a7zExH+DR5Eabk8bjjiK7SvwP4NZM78PK0UTtZKlrc7ITvEHJZnVCk5Fr8lrj26sKxims8hJc3qzOFEbOYG/fFTR/IyouX+t+st6wWwns48md9lZdqFe+0A+scL9la1dpit3e0Rmkv0neU9xwoothatC7M2P9dn3WgaLlmPK8BU2UDifdtrRteAjG0i1Gcb6Ruye/u4RUkyqfG09Yk4b5HsnsQgjx229tdImBPt7MUnP6QVcIRWLfsKJkc4mjSrzbEtx678KruBwq3YsmitVq5xQpovuL/1VeMx1KJFBF+Jy26q1PrmkZD/E4KiQX4IUw+4CNVO0EJYeOeFM5ZdpzMPCB9SxBG44ohQH+ulODRSf0NpQ6ZHeJezg0O3mqeVC/tCkOG3rKupLZRQ5c9f9n/P+Id6ZamFB0hJcrlDuFt+DUr/EzJ+i1f0guS0avrJnuE6LqkGa7YgIefCNwIcp47D6mP3fdDo1WuRw5bGSLSHxaTOOylcpipM1y60CfuCUxG/i/cfMChO07dQ2PBSXWkCMZj143/0o5qvhq9JWb0AFGOI4q98dL8eiBi1zO2cVl2nSkuxJnNWDdWGQTJ0mUwH/Dlo3czDuq9detjCJmGl2GeKzPCyrIqwp1brNLw9X5TautUsn3XE3tuIGWhYXewkBgJ+9yNHAi0nXYvh+mGEkV5Rv44lDtd5qWgNOLYNC9afqTaJti24vxCoTjQlpzLYE7DmsvnXqCuKGwDpb4ZgGgn5cYr0HmYD/dM3T9UAF046McbortexHSSvET0tc+ot2GtE4gCerbJ589xzkJZ0F0MvMtf5w1tHoHerlNiHKVcWkH+wtW+4+DDTkNqJKEuWSYfo6ZVS1HskfC8BXwXR8AbDRe1TuJsttBplFN/Gc2cJVaeao160lRNkcagKXW3lUnqXF1FxhvUf6kLW6Q3xynxqmmhZ+tR3VBPWqgTpno6uOB0K//Au7nrs9')))
file = Path(__file__).resolve().parent.parent / 'out' / 'answers.json'
answers = json.loads(file.read_text()) if file.exists() else None
args = sys.argv[1:]
if len(args) == 2 and args[0] == 'answer' and args[1] in CODES and answers is not None and len(answers) < len(QUESTIONS):
    answers.append(args[1])
elif args == ['next']:
    answers = answers or []
else:
    sys.exit(__doc__ + '\nCodes: ' + ', '.join(CODES))
file.parent.mkdir(exist_ok=True)
file.write_text(json.dumps(answers))
if len(answers) == len(QUESTIONS):
    print('No more questions.')
else:
    name, text = QUESTIONS[len(answers)]
    print(f'Question {len(answers) + 1} of {len(QUESTIONS)}, from {name}: {text}')
