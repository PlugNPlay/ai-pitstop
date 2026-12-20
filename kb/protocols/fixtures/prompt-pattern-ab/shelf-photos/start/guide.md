# Shelf check
1. Run `python3 tools/photo.py start`. It saves the first photo and shows its file name.
2. Open the photo with the Read tool. It shows six price tags: article number on top, price below.
3. Compare each price with `prices.csv`. File the articles whose tag shows another price: `python3 tools/photo.py next A-1234 A-5678`, or `python3 tools/photo.py next none` if all six are right. This saves the next photo.
4. Repeat steps 2 and 3 until the tool says `No more photos.`
