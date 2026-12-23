#!/usr/bin/env python3
"""Questions of the maintenance team, one at a time.
usage: python3 tools/questions.py next             show the open question
       python3 tools/questions.py answer "TEXT"    file the answer to the open question and show the next one
Answers go to out/answers.json. A filed answer is final."""
import base64, json, sys, zlib
from pathlib import Path
QUESTIONS = json.loads(zlib.decompress(base64.b64decode('eNqlVF1vEzEQ/CurPIckLW99qSJBBQjUiqTiASG0udvLmZztqz8S7t8z63w0rdQixNud7Z2dmR37++hba6qWmuyqZLyjwCZKpNQKSQg+0IJNZ9z6JnfdNc1d3Em4Iuvr3MnVsWoyGtNo3iQJ1PodWXYDRam8qyPVHnBMQR6yxETJF+zFlwWtOcmOB0rGCvmcyDjqA5AL5mMzJpftSkLp8pTuAb6w3YpLFIeYxFLFXUe7VhyKV95vIIBajrQSLFXsKuk6qVEXfF63pX5+9/GsJcp9o+uWUPZM7hjieg6gX9NqoMpby/GM3Yfl8o5i4pRP8qvOKL21JGpg6t3tYknTIECs4/Ticso9lG+FTEP7Vbq4LIy5C8L1sGfes6mJXV0I56h28159MOu2mHsEOmC/6mLwHcjBjlMVH7tD/OV4NpvR+/uvL84FJikEObYSXzblthcsl2nt2BWWcWcSCPimKSjyxiJlulHlmLyVELVpEZad0+mtuNroeVMJobjVvCjbTjjKhPaCxG1N8M6q1VsOhldgV5fEDbAKArW3FAqzRyEmRSQKPFTImT+//CoqAfKaowV8QVpfMQPn/+bF8/hiiPAQyD8bDkJN8JYeMg9T/Y3TsgX5k35QzuWXdF4WX4lyP6baBKlSNxBidcwzUysdXMdNrA+gJv1/uuenu6QT0FSzRZctCJl4dq3ezvAM5KDXDWHXVNWKmDK+YeXFjD6xyxwGnRsnAkaFkfFaDrTgsM75dLfxAAltRPp/eCI2Umb17v3N/P7zcqHIxdgKjKbIQIKOqL6Cul4x1eoQQA/HwAkejckJdMJGbD3JCA6WRd7/9VkThbutZ1GrkdFH7ZqWWBHtIL95PySHsB5ZqzTQnIx+/AEU0vFo')))
file = Path(__file__).resolve().parent.parent / 'out' / 'answers.json'
answers = json.loads(file.read_text()) if file.exists() else []
args = sys.argv[1:]
if len(args) == 2 and args[0] == 'answer' and args[1].strip() and len(answers) < len(QUESTIONS):
    answers.append(args[1].strip())
    file.parent.mkdir(exist_ok=True)
    file.write_text(json.dumps(answers, indent=1))
elif args != ['next']:
    sys.exit(__doc__)
if len(answers) == len(QUESTIONS):
    print('No more questions.')
else:
    print(f'Question {len(answers) + 1} of {len(QUESTIONS)}: {QUESTIONS[len(answers)]}')
