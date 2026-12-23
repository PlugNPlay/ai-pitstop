#!/usr/bin/env python3
"""Shows the records of a customer.
usage: python3 tools/records.py K-0000 AREA [AREA ...]     areas: technical, delivery, contract, billing"""
import base64, json, sys, zlib
AREAS = ('technical', 'delivery', 'contract', 'billing')
RECORDS, STOCK = json.loads(zlib.decompress(base64.b64decode('eNqtV02P2zgM/StETi1gz+rDTuy5bbvtFii6WLSHHoo5KLY8NqqxAkmZIi32vy/lj8RxnNYOCgRIZJOU+Mj3qHz5sXofMhLR1T18We2UqOGVsFUWwDdhy6p+hCeR4beEzyFbk1WAVtt9pRwwwjguV/i9DgnFIGDkThsHbxgJwGr1LHPYHmBX6lquHrznd/wFryt3CIDVORRKaxOAqgrnI9XaNTtutf4q89bDOmGavaKQEtymffqka1eqA25Y48v0juCGOW5uKwcbgksfTigFVf2sq0xa2IkKI6Jzk+5mc0r3X7W3s7KN2jN2WdpBRp/03pUBPBq977OakQ/xsHm7TD9Lg1g9V3h+ew+1x2vw3BlR22bP7t0lBjy6SwcYpD0GbXEYflq7t3Jr9sIceocGlqFdNMeOH+N9ECYrx0a5Ofi0jci+AmVtcfYSjr40AL2TtTdtgvy5M5U6pnC0jE6WfeEo4Rd9irtJA3+FnIzqRa7W6x9cY72odX0LotmsLuQNSJNduDnrwuTXXUhpMod00Sgt1tUhDin19Wq6Bt5EuLnSiDimq0TWn3zAuMiVixgXh2RzJdf1UsZRzsaMyytb+nSxeH+HlC8l20A/5hYvbrvvN1EuYmcgUNKjUGorwUp8lIx6n4VeGSd6PxqzZKr34/U8jQ5A5HnlKl0LdWIHmw3wu0qpSzFrEb3HfFWFGB1AFyDawKDrI7lpegl6Ot1FMT0HMJrRRhtyg3DzI2PwKJT0jOFxAKUUDvHJpc2EmuAMN0unVKsPEy12OsBSbU/OcEpnwJSk12WSTaHzM5lcNNZ4o0qTopFMC2SLS3N/UFgMKKSEzV3czRN4IbIM93eIjoMOtZdnI4ujlBiZOQy9xcCFNqMZVogKa3uKlClk6HkQSkY+3WnH85FOHnLEZpb8ms145booUWGq/FGGhZHyO9bq49uQJ+fFQnb9nLU3jDREMJ6uGF9fUbjrnYcqdYPOt9MM0Y17bnqd3O2fdlPTrBsAg1TnXiDZb1R/uhwbftMl+zTv8cJIN0OECjRBWEu9t82Fq8fq6JBgzr2DHwyd3F0Y0oZGA0MjlThMgd9pwtLbe3y9yfi0LAxvhnwGn6Lk1skwSadW/qd6TH7z89VIi80xYN7y/zNNGkvb8Yglm8IynT8p/vPen5y/Mb7wDg7+gAyDGLw0WKeNfHnvXRvQgOPLNOimPcHFOmjJDAwXOEc/+rs5UFxEgReuiLR20erh4X/3IUHc')))
customer, areas = (sys.argv[1:] or [''])[0], sys.argv[2:]
if customer not in RECORDS or not areas or not set(areas) <= set(AREAS):
    sys.exit(__doc__)
head, *records = RECORDS[customer]
print(f'{customer}: {head}')
for area in areas:
    print(f'[{area}]')
    print('\n'.join(records[AREAS.index(area)] + (STOCK if area == 'delivery' else [])))
