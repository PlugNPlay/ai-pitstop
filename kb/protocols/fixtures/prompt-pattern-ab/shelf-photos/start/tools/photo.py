#!/usr/bin/env python3
"""Shelf photos: hands out one photo at a time as a PNG file.
usage: python3 tools/photo.py start             save the open photo and show its file name
       python3 tools/photo.py next A-1 A-2      file the articles with a wrong price in the open photo, save the next one
       python3 tools/photo.py next none         the same if all prices in the open photo are right
Answers go to out/wrong-prices.json. A filed answer is final."""
import base64, json, struct, sys, zlib
from pathlib import Path
from size import PIXELS_PER_CELL
PHOTOS = json.loads(zlib.decompress(base64.b64decode('eNpVVEtyxTAIu0rnrVsG82fZc7x5979GHePgdKtgBJLI+/1+/f54jnh9f70SAfH1+f66QCHVC3QFHjcYOuwCzSH8BlMML1AEsp+zyliVBE43qJiLaDDYfH6hF2xBcsGRjwaBSGuohLAbHLQrFYY21T0pg/ZQI5EvUAmUuzJrKDUwOfzJvraSSZU9q1WDOav0UG61/xzKpbuyr0nZQXpSjj0UgTW/ZlRPB33w6/DSanbtBiR4S53dwFOW1BqA46gai58QxtEfx6ISheyeRs7bFOHDP6hs4XhQDYziD+BW1dJxi5Jnf89ySoCb3zZoAhLd03Q9TwPKw08Ry1Vy4HZVWXNbbU2VFguU8UhqcNT4BBEnf1T6C1DnT7jAnE6Nwz+jxpsKH1tZCegrq7f/XPljwO6aW5QpNdo5ilzyxZRazvn4mtQMUA+/KC1Y51nYoaqsTP+5TTHZR0FA3VWD6b6qrkyixe/5qBTyJR/rv/ujHL6tPlc1k7ZWHQrRUmfUAUUAnVWtnJr2nf2ZSlNOUDqZUtmhuOTr/cdYthA9DzhKK563ekKBWKGYUaPjf0VN//1/Qtdz0of/hBWfuej8eu4/quvkH13rqGtVkkf+ParBiMekojspCJIn/1aeIvj5/0h5SgHxzF8K7VlHNyDOktpW7ZaaqVad/98WxbTku351Jz7b/3nqdDz1XEaHA02lPp8/gcQwUA==')))
FONT = {'0': '01110100011001110101110011000101110', '1': '00100011000010000100001000010001110', '2': '01110100010000100010001000100011111',
        '3': '11111000100010000010000011000101110', '4': '00010001100101010010111110001000010', '5': '11111100001111000001000011000101110',
        '6': '00110010001000011110100011000101110', '7': '11111000010001000100010000100001000', '8': '01110100011000101110100011000101110',
        '9': '01110100011000101111000010001001100', 'A': '01110100011000111111100011000110001', '-': '00000000000000011111000000000000000',
        '.': '00000000000000000000000000110001100'}
WIDTH, HEIGHT = 200, 150  # cells
WHITE, BLACK, SHELF = b'\xff\xff\xff', b'\x14\x14\x14', b'\xb4\x96\x6e'


def write(cells, text, x, y, size):
    for i, char in enumerate(text):
        for k, dot in enumerate(FONT[char]):
            if dot == '1':
                for dy in range(size):
                    for dx in range(size):
                        cells[y + k // 5 * size + dy][x + (i * 6 + k % 5) * size + dx] = BLACK


def png(tags):
    """Six price tags on a shelf; every cell becomes a square of PIXELS_PER_CELL pixels."""
    cells = [[SHELF] * WIDTH for _ in range(HEIGHT)]
    for n, (article, price) in enumerate(tags):
        left, top = n % 2 * 100 + 8, n // 2 * 50 + 5
        for y in range(top, top + 40):
            cells[y][left:left + 84] = [WHITE] * 84
        write(cells, article, left + 6, top + 5, 1)
        write(cells, price, left + 12, top + 19, 2)
    rows = b''.join((b'\0' + b''.join(cell * PIXELS_PER_CELL for cell in row)) * PIXELS_PER_CELL for row in cells)
    part = lambda kind, data: struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    head = struct.pack('>IIBBBBB', WIDTH * PIXELS_PER_CELL, HEIGHT * PIXELS_PER_CELL, 8, 2, 0, 0, 0)
    return b'\x89PNG\r\n\x1a\n' + part(b'IHDR', head) + part(b'IDAT', zlib.compress(rows)) + part(b'IEND', b'')


def main(args):
    out = Path(__file__).resolve().parent.parent / 'out'
    file = out / 'wrong-prices.json'
    done = json.loads(file.read_text()) if file.exists() else []
    out.mkdir(exist_ok=True)
    if args[:1] == ['next'] and len(args) > 1 and len(done) < len(PHOTOS):
        given = [] if args[1:] == ['none'] else sorted(set(args[1:]))
        if not set(given) <= {article for article, _ in PHOTOS[len(done)]}:
            sys.exit('Not filed. Give article numbers of the open photo, or: none')
        done.append(given)
        file.write_text(json.dumps(done))
    elif args != ['start']:
        sys.exit(__doc__)
    if len(done) == len(PHOTOS):
        print('No more photos.')
    else:
        name = f'photo-{len(done) + 1:02d}.png'
        (out / name).write_bytes(png(PHOTOS[len(done)]))
        print(f'Photo {len(done) + 1} of {len(PHOTOS)}: out/{name}')


if __name__ == '__main__':
    main(sys.argv[1:])
